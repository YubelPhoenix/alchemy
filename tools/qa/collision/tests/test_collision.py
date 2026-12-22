"""Host-side regression tests for the collision toolkit. Run: python3 tools/qa/collision/tests/test_collision.py
Historical Alderwatch defects are reproduced in a pinned pre-redesign source fixture.
Current Alderwatch/Nythera are tested separately against live source."""
import hashlib, io, json, shutil, sys, tempfile, unittest, contextlib
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent))
import core, sim, edit, ashcol, accept, textbox, traverse, doorways, npc_inventory
ROOT = core._find_root(HERE)
DEFECT = [(26, 18), (26, 20), (26, 21)]
_M = {}
def load(label='alderwatch/exterior'):
    if label not in _M: _M[label] = core.Map(ROOT, label)
    return _M[label]
def load_legacy():
    """Test the exact pre-redesign map rather than reinterpret old coordinates."""
    if 'legacy' not in _M:
        from unittest.mock import patch
        sys.path.insert(0, str(ROOT / 'tools/qa/map_graphics'))
        import viewer
        prefix = 'games/tbs/src/map/alderwatch/exterior/'
        fixture = HERE.parent / 'fixtures/alderwatch_pre_redesign'
        manifest = json.loads((fixture / 'manifest.json').read_text())
        for name, digest in manifest['sha256'].items():
            if hashlib.sha256((fixture / name).read_bytes()).hexdigest() != digest:
                raise ValueError(f'historical map fixture changed: {name}')
        original = viewer.Project.path

        def fixture_path(project, rel):
            if rel.startswith(prefix):
                return fixture / rel.removeprefix(prefix)
            return original(project, rel)

        with patch.object(viewer.Project, 'path', fixture_path):
            m = core.Map(ROOT, 'alderwatch/exterior')
            # Render while the fixture path override is active.
            m.artwork()
        _M['legacy'] = m
    return _M['legacy']

def with_behavior(m, cells, b):
    """copy of the map with behavior b forced on cells (never mutates the cached project data)"""
    import copy; mm = copy.copy(m); mm.d = dict(m.d, cells=list(m.d['cells'])); mm.cells = mm.d['cells']
    for gx, gz in cells: p, _, s = mm.cells[gz * 128 + gx]; mm.cells[gz * 128 + gx] = (p, b, s)
    return mm
def defective(m): return with_behavior(m, DEFECT, 255)
def repaired(m): return with_behavior(m, DEFECT, 0)
KNOWN = json.loads((HERE.parent / 'known_defects.json').read_text())

class FacilityBoundary(unittest.TestCase):
    def test_all_facility_boundary_lanes_tagged(self):
        for floor, x, height in (('Access',13,28), ('Reflection',15,32),
                                  ('Spillway',15,32), ('Receiver',15,30)):
            m = load('FabNythera'+floor)
            ends = [(height-1,1)] + ([(0,2)] if floor != 'Receiver' else [])
            for z, event in ends:
                for gx in range(x,x+6):
                    self.assertEqual(m.cell(gx,z)['behavior'],event,(floor,gx,z))
            f, _ = ashcol.audit(m)
            self.assertFalse([v for v in f if v['kind'].startswith('H8')])
            broken = with_behavior(m,[(x+5,height-1)],0)
            f, _ = ashcol.audit(broken)
            self.assertTrue(any(v['kind'].startswith('H8') and
                                (v['gx'],v['gz']) == (x+5,height-1) for v in f))

    def test_nythera_doorways_only_from_front(self):
        m = load('FabMoonlightVillage')
        for x,z,event in ((32,15,2),(30,24,3),(6,25,4),(30,33,5),(6,15,6)):
            self.assertEqual(m.cell(x,z)['behavior'],event)
            self.assertEqual(m.cell(x,z+1)['behavior'],0)
            self.assertTrue(sim.edge(m,x,z+1,'N',False))
            self.assertFalse(sim.edge(m,x-1,z,'E',False))
            if event != 6: self.assertFalse(sim.edge(m,x+1,z,'W',False))
        # The meeting house has a double door: both leaves are the same event, and neither is entered sideways from outside.
        self.assertEqual(m.cell(7,15)['behavior'],6); self.assertFalse(sim.edge(m,8,15,'W',False))

    def test_nythera_dry_bank_and_projected_tile(self):
        m = load('FabMoonlightVillage')
        self.assertEqual(core.projected_origin(m, 16, 23), (256, 336))
        self.assertEqual(m.cell(16, 23)['behavior'], 0)
        self.assertTrue(sim.edge(m, 15, 23, 'E'))
        self.assertTrue(sim.edge(m, 16, 23, 'W'))
        self.assertFalse(sim.edge(m, 16, 23, 'E'))
        self.assertFalse(sim.edge(m, 16, 23, 'S'))
        for z in range(54):
            for x in (0, 1, 40, 41):
                self.assertEqual(m.cell(x, z)['behavior'], 255)
        for x in range(42):
            self.assertEqual(m.cell(x, 53)['behavior'], 1 if x in (10, 11) else 255)

    def test_alderwatch_eastern_stair_exit_to_grass(self):
        m = load()
        seen,_ = sim.reach(m,[m.actor_cell(184,648)],strict=False)
        for x in (34,35):
            for z in (12,13,14):
                self.assertEqual(m.cell(x,z)['behavior'],0)
                self.assertIn((x,z),seen)
        for cell in ((32,9),(21,13),(8,9)):
            self.assertIn(cell,seen)

class Detection(unittest.TestCase):
    def test_audit_flags_all_three_defect_cells(self):
        f, miss = ashcol.audit(defective(load_legacy()), KNOWN)
        got = {(x['gx'], x['gz']): x for x in f}
        for c in DEFECT: self.assertIn(c, got, f'defect cell {c} not reported'); self.assertEqual(got[c]['known_defect'], 'ALD-001-well-east-invisible-barrier')
        self.assertEqual(miss, [])
    def test_defect_cells_are_confirmed_only_with_evidence(self):
        f, _ = ashcol.audit(defective(load_legacy()), [dict(KNOWN[0], evidence=None)])
        self.assertTrue(all(x['cls'] != 'confirmed' for x in f))              # heuristics must stay distinguishable from confirmed defects
    def test_repaired_map_has_no_defect_findings(self):
        f, miss = ashcol.audit(repaired(load_legacy()), KNOWN)
        self.assertFalse([x for x in f if (x['gx'], x['gz']) in DEFECT]); self.assertEqual(miss, [])
    def test_native_edge_model_matches_emulator_observation(self):          # observed in mGBA: cannot walk east from x=25 into x=26 before the repair, can after
        for z in (18, 20, 21):
            self.assertFalse(sim.edge(defective(load_legacy()), 25, z, 'E'), z); self.assertTrue(sim.edge(repaired(load_legacy()), 25, z, 'E'), z)
    def test_control_cells(self):
        m = defective(load_legacy()); self.assertTrue(sim.edge(m, 24, 18, 'E')); self.assertFalse(sim.edge(m, 26, 19, 'E'))   # grass passes, east-house wall stays solid
    def test_gate_fails_on_defect_and_clears_after_repair(self):
        cfg = dict(known='known_defects.json')
        self.assertEqual(accept.gate_static(defective(load_legacy()), cfg, HERE.parent)['status'], 'failed')
        self.assertNotEqual(accept.gate_static(repaired(load_legacy()), cfg, HERE.parent)['status'], 'failed')

    def test_central_house_crossings_and_wall_controls(self):
        plan = json.loads((HERE.parent / 'plans/alderwatch_central_house_regression.json').read_text())
        m = load_legacy(); self.assertEqual(len(plan['probes']), 8)
        for p in plan['probes']:
            self.assertEqual(traverse.predict(m, p)['enters'], p['expect'] == 'pass', p['name'])
        old = with_behavior(m, [(19,21), (19,24)], 255)
        for z in (21,24): self.assertFalse(sim.edge(old,20,z,'W'))
        self.assertEqual(accept.gate_static(old, dict(known='known_defects.json'), HERE.parent)['status'], 'failed')

    def test_historical_scope_does_not_confirm_unrelated_current_cells(self):
        old, live = load_legacy(), load()
        active, stale = ashcol.known_for_map(old, KNOWN)
        self.assertEqual(len(active),2)
        self.assertEqual(stale,[])
        self.assertEqual(ashcol.known_for_map(defective(old),KNOWN),(active,[]))
        active, stale = ashcol.known_for_map(live,KNOWN)
        self.assertEqual(active,[])
        self.assertEqual(set(stale),{record['id'] for record in KNOWN if record['id'].startswith('ALD-')})
        findings, _ = ashcol.audit(live,KNOWN)
        self.assertFalse([f for f in findings if f.get('known_defect','').startswith('ALD-')])
        # Historical evidence losing its geometry binding must not turn a
        # current acceptance gate green even if the heuristics find nothing.
        from unittest.mock import patch
        with patch.object(ashcol,'audit',return_value=([],[])):
            gate = accept.gate_static(live,dict(known='known_defects.json'),HERE.parent)
            self.assertEqual(gate['status'],'unverified')
            self.assertEqual(set(gate['historical_scope_changed']),set(stale))

    def test_gate_reports_known_defect_missed_by_heuristics(self):
        # A known blocked cell missed by the visual heuristic must fail cleanly,
        # not crash while serializing the missing finding.
        from unittest.mock import patch
        with patch.object(ashcol, 'audit', return_value=([], [{'id':'fixture','cell':[19,21]}])):
            result = accept.gate_static(load(), {}, HERE.parent)
        self.assertEqual(result['status'], 'failed')
        self.assertEqual(result['cells'], [(19,21,'confirmed')])

class Reach(unittest.TestCase):
    def cfg(self): return json.loads((HERE.parent / 'reach/exterior.json').read_text())
    def test_all_targets_reachable_after_repair(self):
        r = sim.run(load(), self.cfg(), str(ROOT)); self.assertFalse([f for f in r['findings'] if f['kind'][:2] in ('R1', 'R2', 'R4')], r['findings'][:3])
    def test_detects_blocked_door_approach(self):
        m = load(); cfg = self.cfg(); door = next(t for t in sim.parse_entrances(ROOT, cfg['entrances']['file'], cfg['entrances']['array']) if t['name'] == 'ALDERWATCH_INN_RETURN')
        gx, gz = m.actor_cell(*door['pixel']); ring = [(gx + dx, gz + dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1)]
        r = sim.run(with_behavior(m, ring, 255), cfg, str(ROOT)); self.assertTrue([f for f in r['findings'] if f['kind'] == 'R1_target_unreachable'])
    def test_detects_sealed_area(self):
        m = load(); cfg = dict(self.cfg(), min_area_cells=1); c = (4, 33); self.assertEqual(m.kind(m.cell(*c)), 'walkable')
        ring = [(c[0] + dx, c[1] + dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1) if dx or dz]
        r = sim.run(with_behavior(m, ring, 255), cfg, str(ROOT)); areas = [f for f in r['findings'] if f['kind'] == 'R3_unreachable_open_area']
        self.assertTrue(any(f['bbox'][0] <= c[0] <= f['bbox'][2] and f['bbox'][1] <= c[1] <= f['bbox'][3] for f in areas), areas)

class Editing(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp()); self.m = core.Map(ROOT, 'alderwatch/exterior'); self.orig = Path(self.m.grid_path)
        self.copy = self.tmp / 'map.txt'; shutil.copy(self.orig, self.copy); self.m.grid_path = self.copy; self.before = self.copy.read_bytes()
        self.m.root = self.tmp                                                                  # journals land in the temp dir
    def tearDown(self): shutil.rmtree(self.tmp)
    def test_collision_only_and_undo(self):
        es = edit.parse_edit_spec('26,18=block') + edit.parse_edit_spec('26,19-20=walk') + edit.parse_edit_spec('10,10=beh:0xf2')
        r = edit.commit(self.m, es, apply=True); self.assertTrue(r['applied'])
        a, b = self.before.decode().split('\n'), self.copy.read_text().split('\n'); n = 0
        for la, lb in zip(a, b):
            for ta, tb in zip(la.split(' '), lb.split(' ')):
                if ta != tb: n += 1; self.assertEqual(ta.split(':')[0], tb.split(':')[0])        # metatile word (art/palette/flip) never changes
        self.assertEqual(n, len(r['changes'])); edit.undo(self.m); self.assertEqual(self.copy.read_bytes(), self.before)
    def test_dry_run_writes_nothing(self):
        edit.commit(self.m, edit.parse_edit_spec('26,18=walk'), apply=False); self.assertEqual(self.copy.read_bytes(), self.before)
    def test_refuses_outside_written_grid_and_bad_shape(self):
        with self.assertRaises(SystemExit): edit.commit(self.m, [dict(gx=200, gz=5, behavior=0)])
        with self.assertRaises(SystemExit): edit.commit(self.m, [dict(gx=26, gz=18, shape=250)])
    def test_refuses_undo_after_foreign_change(self):
        edit.commit(self.m, edit.parse_edit_spec('26,18=walk'), apply=True); self.copy.write_text(self.copy.read_text() + '\n')
        with self.assertRaises(SystemExit): edit.undo(self.m)

class Textbox(unittest.TestCase):
    def test_rules(self):
        W, _ = textbox.font(ROOT)
        r = textbox.analyse('X', 1, r'one\ntwo\nthree\nfour{page_break}' + 'W' * 30 + r'\n{bogus}ok', W, 27, 3, 27 * W[ord('0')])
        rules = {f['rule'] for f in r['findings']}; self.assertTrue({'T1', 'T2', 'T3', 'T6'} <= rules, rules)
    def test_clean_message(self):
        W, _ = textbox.font(ROOT); self.assertEqual(textbox.analyse('X', 1, r'Short line.\nAnother line.', W, 27, 3, 999)['findings'], [])
    def test_native_justification_and_redundant_line_break(self):
        W, _ = textbox.font(ROOT)
        original = r"We're playing\ngate watch.\nI'm the captain today!{end_wait}"
        fixed = r"We're playing gate watch.\nI'm the captain today!{end_wait}"
        old = textbox.analyse('X', 1, original, W, 27, 3, 189, 'legacy')
        self.assertIn('T8', {f['rule'] for f in old['findings']})
        legacy = textbox.analyse('X', 1, fixed, W, 27, 3, 189, 'legacy')
        self.assertIn('T7', {f['rule'] for f in legacy['findings']})
        new = textbox.analyse('X', 1, fixed, W, 27, 3, 189)
        self.assertEqual(new['findings'], [])
        self.assertLessEqual(max(new['page_metrics'][0]['extra_gap_256']), 512)
        self.assertEqual(len(new['pages'][0]), 2)
    def test_alderwatch_catalogue_presentation(self):
        W, _ = textbox.font(ROOT)
        entries = [(ctx, mid, raw) for ctx, mid, raw in textbox.entries((ROOT / 'games/tbs/text/en.po').read_text(encoding='utf-8'))
                   if ctx.startswith(('MsgAlderwatch', 'MsgWeyardAlderwatch'))]
        self.assertGreaterEqual(len(entries), 98)
        findings = [(ctx, f) for ctx, mid, raw in entries for f in
                    textbox.analyse(ctx, mid, raw, W, 27, 3, 27 * W[ord('0')])['findings']]
        self.assertEqual(findings, [])
        message = next(raw for ctx, mid, raw in entries if ctx == 'MsgAlderwatchAjaApproved002')
        self.assertEqual(message, r"Can you blame them?\nThey've lost everything.{end_wait}")

    def test_native_spacing_model_excludes_dynamic_controls(self):
        W, _ = textbox.font(ROOT)
        r = textbox.analyse('X', 1, r'{actor_name:0} is here.{end_wait}', W, 27, 3, 189)
        self.assertEqual(r['page_metrics'], [None])
    def test_style_review_is_not_approval(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            po = Path(d) / 'test.po'
            po.write_text('msgctxt "Test"\nmsgid "00001"\nmsgstr "The cliffs\\ncame with us.{end_wait}"\n')
            result = accept.gate_text({'--po': str(po), '--ctx': 'Test'}, ROOT)
            self.assertEqual(result['status'], 'unverified')
    def test_catalogue_audit_accounts_for_unmeasured_entries(self):
        import dialogue_audit
        W, _ = textbox.font(ROOT)
        po = '\n\n'.join(['msgctxt "Plain"\nmsgid "00000"\nmsgstr "Hello.{end_wait}"',
                          'msgctxt "Dynamic"\nmsgid "00001"\nmsgstr "{actor_name:0}!{end_wait}"',
                          'msgctxt "Name"\nmsgid "00002"\nmsgstr "Sword"'])
        r = dialogue_audit.audit(po, W, 'capped')['summary']
        self.assertEqual(r['catalogue_entries'], 3)
        self.assertEqual(r['plain_messages_measured'], 1)
        self.assertEqual(r['special_control_review'], 1)
        self.assertEqual(r['other_or_nonstandard_end'], 1)
    def test_strict_empty_selection_rejected(self):
        with contextlib.redirect_stdout(io.StringIO()): self.assertEqual(textbox.main(['--root', str(ROOT),'--ctx','NoSuchAlderwatchMessage','--strict']),1)
    def test_real_catalogue_renders(self):
        out = Path(tempfile.mkdtemp()) / 't.png'
        with contextlib.redirect_stdout(io.StringIO()): textbox.main(['--root', str(ROOT), '--ctx', 'MsgAlderwatchElder.*', '--png', str(out)])
        self.assertTrue(out.stat().st_size > 500)

class Traverse(unittest.TestCase):
    def test_verdicts(self):
        p = dict(enters=True)
        self.assertEqual(traverse.verdict('pass', p, True), 'passed'); self.assertEqual(traverse.verdict('pass', p, False), 'failed')
        self.assertEqual(traverse.verdict('blocked', p, False), 'passed'); self.assertEqual(traverse.verdict('observe', p, False), 'observed')
    def test_diagonal_prediction(self):
        m=load_legacy()
        for pos,d in [([25,20],'SE'),([26,21],'NW'),([25,19],'NE'),([26,18],'SW')]:
            self.assertTrue(traverse.predict(m,{'from':pos,'dir':d})['enters'])
    def test_redesigned_diagonal_prediction(self):
        m = load()
        for pos,d,expected in [([34,12],'SE',True),([35,13],'NW',True),
                               ([35,12],'SW',True),([34,13],'NE',True),
                               ([34,12],'NW',False)]:
            self.assertEqual(traverse.predict(m,{'from':pos,'dir':d})['enters'],expected)

    def test_subpixel_crossing_and_inconclusive_stop(self):
        m = load()
        self.assertEqual(traverse.sample_cell(m, (415.98, 321.7)), (25,20))
        self.assertIs(traverse.observed_outcome(m,(26,20),(25,20),[(415.98,321.7)],False),True)
        self.assertIsNone(traverse.observed_outcome(m,(26,20),(25,20),[(420.0,322.0)],False))
        self.assertIs(traverse.observed_outcome(m,(26,20),(25,20),[(420.0,322.0)]*3,True),False)
        self.assertIsNone(traverse.observed_outcome(m,(26,20),(25,20),[(399.0,322.0)],True))
    def test_resume_rejects_changed_plan(self):
        d = Path(tempfile.mkdtemp()); p = d / 'plan.json'
        original = json.loads((HERE.parent / 'plans/alderwatch_well_east.json').read_text()); p.write_text(json.dumps(original))
        args = ['--plan', str(p), '--dry-run', '--out', str(d/'run'), '--root', str(ROOT)]
        with contextlib.redirect_stdout(io.StringIO()): traverse.main(args)
        original['note'] = 'changed'; p.write_text(json.dumps(original))
        with self.assertRaises(SystemExit): traverse.main(args+['--resume'])
    def test_dry_run_never_passes(self):
        out = tempfile.mkdtemp()
        with contextlib.redirect_stdout(io.StringIO()): rc = traverse.main(['--plan', str(HERE.parent / 'plans/alderwatch_well_east.json'), '--dry-run', '--out', out, '--root', str(ROOT)])
        rep = json.loads((Path(out) / 'traverse_report.json').read_text()); self.assertEqual(rep['summary']['passed'], 0); self.assertEqual(rc, 2)
    def test_gate_ordering(self):
        self.assertEqual(accept.worst('passed', 'unverified', 'failed'), 'failed'); self.assertEqual(accept.worst('passed', 'unverified'), 'unverified'); self.assertEqual(accept.worst('passed', 'not_applicable'), 'passed')
    def test_natural_gate_rejects_diagnostic_reports(self):
        d = Path(tempfile.mkdtemp()); (d / 'r.json').write_text(json.dumps(dict(evidence='diagnostic-emulator: patched', probes={'a': dict(status='passed')}, coverage=dict(planned=1,tested=1,untested=[]))))
        self.assertEqual(accept.gate_traverse(dict(natural_reports=['r.json']), d, 'natural_reports', True)['status'], 'unverified')
        self.assertEqual(accept.gate_traverse(dict(traversal_reports=['r.json']), d, 'traversal_reports', False)['status'], 'unverified')

    def test_gate_binds_exact_report_plan_and_candidate(self):
        d = Path(tempfile.mkdtemp()); (d/'shot.png').write_bytes(b'test placeholder')
        p = dict(name='probe-plan',probes=[dict(name='a',**{'from':[25,18]},dir='E',expect='pass')]); (d/'plan.json').write_text(json.dumps(p))
        exp = dict(map='Field_Alderwatch_Exterior',rom_sha256='rom',elf_sha256='elf',map_sha256='map')
        identity = dict(schema=2,mode='diagnostic',plan_sha256=traverse.digest(d/'plan.json'),rom_sha256='rom',elf_sha256='elf',map_sha256='map')
        report = dict(plan=p['name'],map=exp['map'],identity=identity,evidence='diagnostic-emulator: patched',probes={'a':dict(status='passed',cell=[25,18],dir='E',expect='pass',trace=[[418,296]],screenshot='shot.png')},coverage=dict(planned=1,tested=1,untested=[]))
        cfg=dict(traversal_reports=['r.json'],traversal_plans={'r.json':'plan.json'})
        def check(want):
            (d/'r.json').write_text(json.dumps(report)); self.assertEqual(accept.gate_traverse(cfg,d,'traversal_reports',False,exp)['status'],want)
        check('passed'); identity['rom_sha256']='stale'; check('unverified'); identity['rom_sha256']='rom'
        report['probes']['a']['dir']='W'; check('unverified'); report['probes']['a']['dir']='E'
        report['probes']['a']['status']='failed'; check('failed'); report['probes']['a']['status']='passed'
        (d/'shot.png').unlink(); check('unverified')
    def test_gate_rejects_empty_static_observe_and_partial_reports(self):
        d = Path(tempfile.mkdtemp()); cfg = dict(traversal_reports=['r.json'])
        for evidence, probes, cov in [
            ('STATIC', {'a': dict(status='passed')}, dict(planned=1,tested=1,untested=[])),
            ('diagnostic-emulator: patched', {}, dict(planned=0,tested=0,untested=[])),
            ('diagnostic-emulator: patched', {'a': dict(status='observed')}, dict(planned=1,tested=1,untested=[])),
            ('diagnostic-emulator: patched', {'a': dict(status='passed')}, dict(planned=2,tested=1,untested=['b'])),
        ]:
            (d / 'r.json').write_text(json.dumps(dict(evidence=evidence,probes=probes,coverage=cov)))
            self.assertEqual(accept.gate_traverse(cfg,d,'traversal_reports',False)['status'],'unverified')
        cfg['traversal_reports'].append('missing.json')
        self.assertEqual(accept.gate_traverse(cfg,d,'traversal_reports',False)['status'],'unverified')

class Doorways(unittest.TestCase):
    def test_all_seven_source_bound_round_trips(self):
        plans=list(doorways.generate(ROOT))
        self.assertEqual(len(plans),7)
        self.assertEqual({p['name'].removeprefix('alderwatch_door_') for p in plans},set(doorways.INTERIORS))
        for p in plans:
            self.assertEqual(p['start']['mode'],'diagnostic')
            self.assertEqual(p['start']['scene'],'SceneId_Alderwatch')
            walks=[s for s in p['steps'] if 'walk_to' in s]
            self.assertEqual(len(walks),3)
            self.assertNotEqual(walks[0]['expect_scene'],'SceneId_Alderwatch')
            self.assertEqual(walks[1]['expect_scene'],'SceneId_Alderwatch')
            self.assertEqual(walks[2]['expect_scene'],'SceneId_Alderwatch')
            m=load(); x,z=p['start']['xz']; c=m.actor_cell(x,z); tx,tz=walks[2]['walk_to']; target=m.actor_cell(tx,tz)
            d=next(d for d,(_,dx,dz) in sim.CARD.items() if (c[0]+dx,c[1]+dz)==target)
            self.assertTrue(sim.edge(m,*c,d)); self.assertEqual(m.kind(m.cell(*target)),'walkable')
            # Departure may change with architecture. It must still select
            # the first valid ordinary cell, never an event or wall.
            viable = [direction for direction in ('S','E','W')
                      if m.kind(m.cell(c[0]+sim.CARD[direction][1],
                                       c[1]+sim.CARD[direction][2])) == 'walkable'
                      and sim.edge(m,*c,direction)]
            self.assertTrue(viable)
            self.assertEqual(d,viable[0])
    def test_route_avoids_trigger_cells_and_unreachable_targets(self):
        m=load_legacy(); path=traverse.route_cells(m,(33,11),(23,11))
        self.assertIsNotNone(path)
        self.assertEqual(path[0],(33,11)); self.assertEqual(path[-1],(23,11))
        self.assertTrue(all(m.kind(m.cell(*c))!='event' for c in path[1:]))
        self.assertIsNone(traverse.route_cells(m,(25,18),(27,19)))
        self.assertIsNone(traverse.route_cells(m,(10,16),(10,15)))
    def test_redesigned_route_avoids_triggers_and_walls(self):
        m = load()
        start, target = (11,40), (34,12)
        path = traverse.route_cells(m,start,target)
        self.assertIsNotNone(path)
        self.assertEqual((path[0],path[-1]),(start,target))
        self.assertTrue(all(m.kind(m.cell(*c))!='event' for c in path[1:]))
        wall = (24,18)
        self.assertEqual(m.kind(m.cell(*wall)),'blocked')
        self.assertIsNone(traverse.route_cells(m,start,wall))

    def test_checkpoint_counts_incomplete_probes(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'report.json'; rep={'probes':{'a':{'status':'observed'},'b':{'status':'unverified'}}}
            traverse.checkpoint(rep,path)
            saved=json.loads(path.read_text())
            self.assertEqual(saved['coverage'],{'planned':2,'tested':1,'untested':['b']})
            self.assertEqual(saved['summary']['passed'],0)
            self.assertEqual(saved['summary']['unverified'],1)
            self.assertFalse(path.with_suffix('.tmp').exists())
    def test_npc_inventory_excludes_story_actor(self):
        actors=npc_inventory.inventory(ROOT)['actors']
        self.assertEqual(len(actors),24)
        self.assertEqual(len({(a['map'],a['id']) for a in actors}),24)
        self.assertTrue(all(a['candidate_approaches'] for a in actors))
        self.assertNotIn('SPRITE_ALDERWATCH_AJA',{a['name'] for a in actors})
    def test_actor_comment_names_and_conditions(self):
        actors=sim.parse_actors(ROOT,'games/tbs/src/scene/alderwatch_actor_tables.inc','sAlderwatchActors')
        self.assertEqual(len(actors),11)
        self.assertEqual(actors[0]['name'],'gate_watch')
        self.assertEqual(actors[1]['name'],'well_keeper')
        self.assertEqual(actors[0]['pixel'],[216,632])
        self.assertEqual(actors[2]['name'],'supply_worker')
        self.assertEqual(actors[2]['waypoints'],[(328,616),(328,632)])
        self.assertEqual(actors[3]['waypoints'],[(296,488),(296,472)])
        self.assertEqual(actors[-1]['condition'],'FLAG_ALDERWATCH_AJA_INTRO_DONE')
        self.assertEqual(actors[-1]['sprite'],'SPRITE_ALDERWATCH_AJA')
    def test_actor_parser_fails_closed_on_unsupported_row_or_waypoint(self):
        src = ROOT / 'games/tbs/src/scene/alderwatch_actor_tables.inc'
        original = src.read_text()
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'actors.inc'
            p.write_text(original.replace('PIXELS(216), PIXELS(0), PIXELS(632)',
                                          'PIXELS(216), UNKNOWN_Y, PIXELS(632)',1))
            with self.assertRaisesRegex(ValueError,'parsed .* actor rows'):
                sim.parse_actors(d,p.name,'sAlderwatchActors')
            p.write_text(original.replace('SC_MOVE(PIXELS(328), PIXELS(0), PIXELS(616))',
                                          'SC_MOVE(PIXELS(328), UNKNOWN_Y, PIXELS(616))',1))
            with self.assertRaisesRegex(ValueError,'unparsed movement waypoint'):
                sim.parse_actors(d,p.name,'sAlderwatchActors')

    def test_route_turns_preserved(self):
        path=[(1,1),(2,1),(3,1),(3,2),(3,3),(4,3)]
        self.assertEqual(traverse.route_waypoints(path),[(3,1),(3,3),(4,3)])
        self.assertEqual(traverse.route_waypoints([(1,1)]),[])

class Cli(unittest.TestCase):
    def test_smoke(self):
        d = Path(tempfile.mkdtemp())
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(ashcol.main(['overlay', 'alderwatch/exterior', '--out', str(d / 'o.png'), '--crop', '20,14,32,26', '--flag']), 0)
            self.assertEqual(ashcol.main(['inspect', 'alderwatch/exterior', '26', '19']), 0)
            self.assertEqual(ashcol.main(['audit', 'alderwatch/exterior', '--json', str(d / 'a.json')]), 0)
        self.assertTrue((d / 'o.png').stat().st_size > 1000); self.assertIn('findings', json.loads((d / 'a.json').read_text()))
if __name__ == '__main__': unittest.main(verbosity=2)
