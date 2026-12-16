"""Read-only runner condition regression tests; not emulator evidence."""
import unittest
from ashfall_runner import Run, Fail, active_field_voice, inventory_quantity

class FacingCondition(unittest.TestCase):
    def test_exact_native_facing(self):
        run = object.__new__(Run)
        self.assertEqual(run.check({'facing': 0x8000}, {'facing': 0x8000}), [])
        self.assertTrue(run.check({'facing': 0x8000}, {'facing': 0xc000}))
        self.assertTrue(run.check({'facing': 0x8000}, {'facing': None}))

class ActorFacingCondition(unittest.TestCase):
    def test_exact_placed_actor_angles(self):
        run = object.__new__(Run)
        run.actor_facing = lambda actor: {8: 0x2000, 9: 0xa000}[actor]
        self.assertEqual(run.check({'actor_facing': {'8': 0x2000, '9': 0xa000}}, {}), [])
        self.assertTrue(run.check({'actor_facing': {'9': 0xc000}}, {}))
        with self.assertRaises(Fail): run.check({'actor_facing': {'9': -1}}, {})

    def test_native_facing_offset_and_invalid_actor(self):
        class Memory:
            def __init__(self): self.data = {}; self.halted = False
            def halt(self): self.halted = True
            def resume(self): self.halted = False
            def read(self, address, size):
                assert self.halted
                return bytes(self.data.get(address+i, 0) for i in range(size))
            def put(self, address, value, size):
                self.data.update((address+i,b) for i,b in enumerate(value.to_bytes(size,'little')))
        r = object.__new__(Run); r.g = Memory(); r.sym = {'gFieldWork': 0x03000000}
        r.g.put(0x03000000, 0x02001000, 4)
        r.g.put(0x02001000+0x14+9*4, 0x02002000, 4)
        r.g.put(0x02002006, 0xa000, 2)
        self.assertEqual(r.actor_facing(9), 0xa000)
        self.assertFalse(r.g.halted)
        with self.assertRaises(Fail): r.actor_facing(8)
        self.assertFalse(r.g.halted)
        with self.assertRaises(Fail): r.actor_facing(66)

class ActorCollisionFlagsCondition(unittest.TestCase):
    class Memory:
        def __init__(self): self.data = {}; self.halted = False
        def halt(self): self.halted = True
        def resume(self): self.halted = False
        def read(self, address, size):
            assert self.halted
            return bytes(self.data.get(address+i, 0) for i in range(size))
        def put(self, address, value, size):
            self.data.update((address+i,b) for i,b in enumerate(value.to_bytes(size,'little')))

    def test_reads_collision_flags_at_native_actor_offset(self):
        r = object.__new__(Run); r.g = self.Memory(); r.sym = {'gFieldWork': 0x03000000}
        r.g.put(0x03000000, 0x02001000, 4)
        r.g.put(0x02001000+0x14+10*4, 0x02002000, 4)
        r.g.put(0x02002000+0x59, 0x11, 1)
        self.assertEqual(r.actor_collision_flags(10), 0x11)
        self.assertFalse(r.g.halted)

    def test_rejects_bad_actor_ids_and_pointers_and_resumes(self):
        r = object.__new__(Run); r.g = self.Memory(); r.sym = {'gFieldWork': 0x03000000}
        with self.assertRaises(Fail): r.actor_collision_flags(66)
        r.g.put(0x03000000, 0x02001000, 4)
        with self.assertRaises(Fail): r.actor_collision_flags(9)
        self.assertFalse(r.g.halted)
        r.g.put(0x02001000+0x14+9*4, 0x01000000, 4)
        with self.assertRaises(Fail): r.actor_collision_flags(9)
        self.assertFalse(r.g.halted)

class VoiceCondition(unittest.TestCase):
    def test_exact_voice(self):
        run = object.__new__(Run)
        self.assertEqual(run.check({'voice_sound': 268}, {'voice_sound': 268}), [])
        self.assertTrue(run.check({'voice_sound': 268}, {'voice_sound': 272}))
        self.assertTrue(run.check({'voice_sound': 268}, {'voice_sound': None}))

    def test_scripted_voice_is_distinct_from_talk_voice(self):
        run = object.__new__(Run)
        state = {'voice_sound': None, 'scripted_voice_sound': 276, 'talk_actor': None}
        self.assertEqual(run.check({'scripted_voice_sound': 276, 'talk_actor': None}, state), [])
        self.assertTrue(run.check({'scripted_voice_sound': 272}, state))
        self.assertTrue(run.check({'voice_sound': 276}, state))
        self.assertTrue(run.check({'scripted_voice_sound': 276}, {'voice_sound': 276}))

    def test_live_window_only(self):
        class Memory:
            def __init__(self): self.data = {}
            def put(self, address, value, size):
                self.data.update((address+i,b) for i,b in enumerate(value.to_bytes(size,'little')))
            def read(self, address, size):
                return bytes(self.data.get(address+i,0) for i in range(size))
        g = Memory(); fw=0x02001000; work=0x02003000; w=work+0x500
        symbols={'gWindowWork':0x03001e8c}
        g.put(fw+0x1f8,w,4); g.put(symbols['gWindowWork'],work,4)
        g.put(work+0x12f4,260,2)
        self.assertIsNone(active_field_voice(g,symbols,fw))
        g.put(w+22,1,2)
        self.assertEqual(active_field_voice(g,symbols,fw),260)
        g.put(work+0x12f4,0,2)
        self.assertEqual(active_field_voice(g,symbols,fw),0)
        # Field message pointer is not assigned until typing finishes.
        g.put(fw+0x1f8,0,4)
        self.assertIsNone(active_field_voice(g,symbols,fw))
        g.put(work+0x620,w,4)
        self.assertEqual(active_field_voice(g,symbols,fw),0)
        g.put(work+0x620,0x02002000,4)
        self.assertIsNone(active_field_voice(g,symbols,fw))
        g.put(symbols['gWindowWork'],0x0203ffff,4)
        self.assertIsNone(active_field_voice(g,symbols,fw))
        self.assertIsNone(active_field_voice(g,symbols,0))

class InventoryCondition(unittest.TestCase):
    def test_quantity_and_equipment_bits(self):
        self.assertEqual(inventory_quantity([0, 0xba, 0xba | 0x200 | 0x400 | (4 << 11), 0xbb], 0xba), 6)
        self.assertEqual(inventory_quantity([0, 0xbb], 0xba), 0)
        with self.assertRaises(ValueError): inventory_quantity([0], 0)
    def test_count_requires_exact_quantity(self):
        run = object.__new__(Run)
        run.item_count = lambda item: 1 if item == 0xba else 0
        self.assertEqual(run.check({'item_count': {'0xba': 1}}, {'scene': 1}), [])
        self.assertTrue(run.check({'item_count': {'0xba': 2}}, {'scene': 1}))

class DialogueAdvance(unittest.TestCase):
    def test_last_press_can_close_window(self):
        from types import SimpleNamespace
        r = object.__new__(Run); r.rep = {'steps': []}; inputs = []
        r.dialogue_open = lambda: len(inputs) < 2
        r.s = SimpleNamespace(press=lambda key, wait, hold: inputs.append((key, wait, hold)))
        r.step(0, {'free': True, 'max': 2, 'hold': 0.35, 'wait': 1.2})
        self.assertEqual(inputs, [('A', 1.2, 0.35)] * 2)
        self.assertEqual(r.rep['steps'][0]['presses'], 2)
    def test_opt_in_menu_guard_preserves_native_failure_without_pressing_a(self):
        from types import SimpleNamespace
        r = object.__new__(Run); r.rep = {'steps': []}; inputs = []
        r.dialogue_open = lambda: True
        r.flag = lambda n: 1 if n == 0x106 else 0
        r.snap = lambda ids: {'flags': {'0x106': 1}, 'frame': 42}
        r.shot = lambda name: name + '.png'
        r.s = SimpleNamespace(press=lambda *a, **k: inputs.append(a))
        with self.assertRaisesRegex(Fail, 'field menu opened instead of expected dialogue'):
            r.step(0, {'free': True, 'reject_menu': True})
        self.assertEqual(inputs, [])
        self.assertEqual(r.rep['steps'][0]['state']['flags'], {'0x106': 1})
        self.assertFalse(r.rep['steps'][0]['ok'])
    def test_open_window_still_fails_after_limit(self):
        from types import SimpleNamespace
        r = object.__new__(Run); r.rep = {'steps': []}; r.dialogue_open = lambda: True
        r.s = SimpleNamespace(press=lambda *a, **k: None)
        r.snap = lambda: {'frame': 42, 'scene': 147}
        r.dlg_raw = {'event_flag': 1}
        r.shot = lambda name: name + '.png'
        with self.assertRaisesRegex(Fail, 'dialogue still open'):
            r.step(0, {'free': True, 'max': 1})
        evidence = r.rep['steps'][-1]
        self.assertFalse(evidence['ok'])
        self.assertEqual(evidence['state']['frame'], 42)
        self.assertEqual(evidence['dialogue_raw'], {'event_flag': 1})
        self.assertEqual(evidence['file'], 'FAIL-0.png')

class RockStateCondition(unittest.TestCase):
    def test_exact_native_rock_state(self):
        run = object.__new__(Run)
        run.altmiller_rock_state = lambda: dict(rounds=1, phase=2, chosen=3)
        self.assertEqual(run.check({'altmiller_rock_state': {'rounds': 1, 'phase': 2}}, {'scene': 1}), [])
        self.assertTrue(run.check({'altmiller_rock_state': {'rounds': 0}}, {'scene': 1}))
        with self.assertRaises(Fail): run.check({'altmiller_rock_state': {'unknown': 1}}, {'scene': 1})

class ReportJournal(unittest.TestCase):
    def test_running_and_passed_reports_are_atomic(self):
        import json, tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as d:
            r = object.__new__(Run); r.out = Path(d)
            r.rep = {'ok': False, 'status': 'running', 'current_step': {'index': 3}}
            r.write_report()
            self.assertEqual(json.loads((r.out / 'report.json').read_text()), r.rep)
            r.rep.update(ok=True, status='passed', current_step=None)
            r.write_report()
            self.assertEqual(json.loads((r.out / 'report.json').read_text()), r.rep)
            self.assertFalse((r.out / 'report.json.tmp').exists())

    def test_step_failure_report_written_before_teardown(self):
        import json, tempfile
        from pathlib import Path
        from types import SimpleNamespace
        with tempfile.TemporaryDirectory() as d:
            r = object.__new__(Run); r.out = Path(d); r.sym = {}
            r.sc = {'steps': [{'expect': {'scene': 42}}]}
            r.rep = {'ok': False, 'steps': []}
            def start_session(save):
                def stop():
                    report = json.loads((r.out / 'report.json').read_text())
                    self.assertEqual(report['status'], 'failed')
                    self.assertFalse(report['ok'])
                r.s = SimpleNamespace(stop=stop)
            r.make_save = lambda: setattr(r, 'save', None)
            r.start_session = start_session
            r.boot = lambda: r.rep.update(boot_state={'scene': 41, 'frame': 17})
            r.shot = lambda name: None
            def fail(i, step): raise Fail('example failed assertion')
            r.step = fail
            self.assertFalse(r.go())
            report = json.loads((r.out / 'report.json').read_text())
            self.assertEqual(report['current_step']['last_state'], {'scene': 41, 'frame': 17})
            self.assertEqual(report['error'], 'example failed assertion')


class NaturalStart(unittest.TestCase):
    def test_no_fixture_and_no_patch_fields(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as d:
            r = object.__new__(Run); r.out = Path(d); r.rep = {'evidence': {}}
            r.sc = {'start': {'mode': 'natural', 'scene': 8, 'boot_inputs': ['START', 'A']}}
            r.make_save()
            self.assertIsNone(r.save)
            self.assertIn('blank cartridge', r.rep['evidence']['start'])
            r.sc['start']['flags'] = ['0xa76']
            with self.assertRaisesRegex(Fail, 'cannot patch'): r.make_save()
            del r.sc['start']['flags']
            (r.out / 'session0').mkdir()
            with self.assertRaisesRegex(Fail, 'fresh output'): r.make_save()

    def test_natural_boot_records_inputs_and_checks_scene(self):
        from types import SimpleNamespace
        r = object.__new__(Run); r.sc = {'start': {'mode': 'natural', 'scene': 8, 'boot_inputs': ['START', 'A']}}
        r.rep = {}; keys = []; states = iter([{'scene': 1, 'x': 0}, {'scene': 8, 'x': 567}])
        r.s = SimpleNamespace(press=lambda k, *a, **kw: keys.append(k))
        r.snap = lambda: next(states); r.shot = lambda n: None; r.write_report = lambda: None
        r.boot()
        self.assertEqual(keys, ['START', 'A'])
        self.assertEqual(r.rep['boot_state'], {'scene': 8, 'x': 567})

    def test_existing_save_copies_without_restamping(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as d:
            r = object.__new__(Run); r.out = Path(d); r.rep = {'evidence': {}}
            r.base = r.out / 'source.sav'; r.base.write_bytes(b'original bytes')
            r.sc = {'start': {'mode': 'existing-save', 'scene': 20, 'boot_inputs': ['START', 'A']}}
            r.make_save()
            self.assertNotEqual(r.save, r.base)
            self.assertEqual(r.save.read_bytes(), r.base.read_bytes())
            self.assertIn('no restamping', r.rep['evidence']['start'])

    def test_wrong_scene_fails(self):
        from types import SimpleNamespace
        r = object.__new__(Run); r.sc = {'start': {'mode': 'natural', 'scene': 8, 'boot_inputs': ['A']}}
        r.rep = {}; r.s = SimpleNamespace(press=lambda *a, **kw: None)
        r.snap = lambda: {'scene': 1, 'x': 0}; r.shot = lambda n: None; r.write_report = lambda: None
        with self.assertRaisesRegex(Fail, 'natural boot did not reach'): r.boot()


class LoopJournal(unittest.TestCase):
    def test_records_progress_before_press_and_condition_success(self):
        from types import SimpleNamespace
        r = object.__new__(Run); r.rep = {'steps': []}; inputs = []; journal = []
        r.snap = lambda: {'scene': 8, 'frame': len(inputs)}
        r.check = lambda c, st=None: ['not yet'] if len(inputs) < 2 else []
        r.s = SimpleNamespace(press=lambda *a, **kw: inputs.append(a[0]))
        r.write_report = lambda: journal.append(dict(r.rep['loop_progress']))
        r.step(4, {'until': {'scene': 8}, 'max': 4})
        self.assertEqual([x['presses'] for x in journal], [0, 1, 2])
        self.assertEqual(journal[-1]['unmet'], [])
        self.assertEqual(r.rep['steps'][0]['presses'], 2)


class CoherentFlags(unittest.TestCase):
    def test_group_adjacent_bytes_and_reject_invalid_ids(self):
        from types import SimpleNamespace
        r = object.__new__(Run); r.sym = {'gGameFlagBytes': 0x2000000}; reads = []
        def read(addr, n):
            reads.append((addr, n)); return bytes([0xff] * n)
        r.g = SimpleNamespace(read=read)
        self.assertEqual(r.read_flags_halted([0x21, 0x22, 0x28, 0x834]), {'0x21':1,'0x22':1,'0x28':1,'0x834':1})
        self.assertEqual(reads, [(0x2000004,2),(0x2000106,1)])
        with self.assertRaises(Fail): r.read_flags_halted([4096])
    def test_check_uses_captured_flags_without_second_read(self):
        r = object.__new__(Run)
        def forbidden(n): raise AssertionError('second read')
        r.flag = forbidden
        self.assertEqual(r.check({'flags':{'0x021':1}}, {'flags':{'0x21':1}}), [])
        self.assertTrue(r.check({'flags':{'0x21':0}}, {'flags':{'0x21':1}}))

class DiagonalWalk(unittest.TestCase):
    def test_opt_in_diagonal_uses_simultaneous_controller_input(self):
        from types import SimpleNamespace
        r = object.__new__(Run)
        state = {'scene': 2, 'x': 0.0, 'z': 0.0}
        inputs = []
        def combo(keys, wait, hold):
            inputs.append((keys, wait, hold))
            if 'RIGHT' in keys: state['x'] += 10
            if 'LEFT' in keys: state['x'] -= 10
            if 'DOWN' in keys: state['z'] += 10
            if 'UP' in keys: state['z'] -= 10
        r.snap = lambda: dict(state)
        r.s = SimpleNamespace(press_combo=combo, press=lambda *a, **k: self.fail('axis-only input used'))
        end = r.walk(20, -20, tol=4, budget=8, diagonal=True)
        self.assertEqual((end['x'], end['z']), (20, -20))
        self.assertEqual([v[0] for v in inputs], [['RIGHT', 'UP'], ['RIGHT', 'UP']])
        self.assertTrue(all(v[2] > 0 for v in inputs))

    def test_axis_first_remains_default(self):
        from types import SimpleNamespace
        r = object.__new__(Run)
        state = {'scene': 2, 'x': 0.0, 'z': 0.0}
        inputs = []
        def press(key, wait, hold):
            inputs.append(key)
            if key == 'RIGHT': state['x'] = 10
            if key == 'UP': state['z'] = -10
        r.snap = lambda: dict(state)
        r.s = SimpleNamespace(press=press, press_combo=lambda *a, **k: self.fail('diagonal input not opted in'))
        end = r.walk(10, -10, tol=4, budget=8)
        self.assertEqual((end['x'], end['z']), (10, -10))
        self.assertEqual(inputs, ['UP', 'RIGHT'])


class StrictWalk(unittest.TestCase):
    def fixture(self, end):
        r = object.__new__(Run); r.rep={'steps':[]}; r.start_scene=8; r.trace=[]
        r.snap=lambda: {'scene':8,'x':0,'z':0}
        r.walk=lambda *a, **k: end; r.shot=lambda n: n+'.png'
        return r
    def test_stalled_walk_is_not_passed(self):
        r=self.fixture({'scene':8,'x':0,'z':0})
        with self.assertRaisesRegex(Fail,'did not reach'): r.step(0,{'walk_to':[100,100]})
        self.assertFalse(r.rep['steps'][0]['ok'])
    def test_unexpected_scene_is_not_passed(self):
        r=self.fixture({'scene':9,'x':100,'z':100})
        with self.assertRaisesRegex(Fail,'ended in scene'): r.step(0,{'walk_to':[100,100]})
    def test_explicit_transition_is_allowed(self):
        r=self.fixture({'scene':9,'x':0,'z':0})
        r.step(0,{'walk_to':[100,100],'expect_scene':9})
        self.assertTrue(r.rep['steps'][0]['ok'])
    def test_target_in_tolerance(self):
        r=self.fixture({'scene':8,'x':98,'z':103})
        r.step(0,{'walk_to':[100,100],'tol':4})
        self.assertTrue(r.rep['steps'][0]['ok'])

if __name__ == '__main__':
    unittest.main()

class ActorPositionCondition(unittest.TestCase):
    def test_reads_actor_id_table_and_rejects_bad_pointer(self):
        import struct
        class Memory:
            def __init__(self): self.data={}; self.halted=False
            def halt(self): self.halted=True
            def resume(self): self.halted=False
            def put(self,a,b): self.data.update((a+i,v) for i,v in enumerate(b))
            def read(self,a,n):
                assert self.halted
                return bytes(self.data.get(a+i,0) for i in range(n))
        r=object.__new__(Run);r.g=Memory();r.sym={'gFieldWork':0x03001000}
        fw=0x02001000;actor=0x02002000
        r.g.put(r.sym['gFieldWork'],struct.pack('<I',fw))
        r.g.put(fw+0x14+9*4,struct.pack('<I',actor))
        r.g.put(actor+8,struct.pack('<iii',672<<16,0,128<<16))
        self.assertEqual(r.check({'actor_xz':{'9':[672,128]}},{}),[])
        self.assertTrue(r.check({'actor_xz':{'9':[672,176]}},{}))
        with self.assertRaisesRegex(Fail,'absent'):r.actor_xz(10)
        self.assertFalse(r.g.halted)
        with self.assertRaises(Fail):r.actor_xz(66)

class BattleReturnCondition(unittest.TestCase):
    def test_exact_return(self):
        run = object.__new__(Run)
        state = {'scene': 86, 'entrance': 97, 'sequence_result': 2}
        want = {'scene': 86, 'entrance': 97, 'sequence_result': 2}
        self.assertEqual(run.check(want, state), [])
        for field, value in [('scene', 510), ('entrance', 99), ('sequence_result', -1), ('sequence_result', 1)]:
            self.assertTrue(run.check(want, dict(state, **{field:value})))
        self.assertTrue(run.check(want, {'scene': 86}))

class ActorStageCondition(unittest.TestCase):
    def test_tolerance_and_absence_distinct(self):
        r = object.__new__(Run)
        r.actor_position = lambda actor: [279.95,427.64] if actor == 3 else None
        self.assertEqual(r.check({'actor_near': {'3':[280,428,1]}, 'actor_present': {'3':True,'4':False}}, {}), [])
        self.assertTrue(r.check({'actor_near': {'3':[280,428,0]}}, {}))
        self.assertTrue(r.check({'actor_near': {'4':[280,428,1]}}, {}))
        self.assertTrue(r.check({'actor_present': {'3':False}}, {}))
        with self.assertRaises(Fail): r.check({'actor_near': {'3':[280,428,17]}}, {})
        with self.assertRaises(Fail): r.check({'actor_present': {'3':1}}, {})

class MapRouteSceneBoundary(unittest.TestCase):
    def test_map_route_stops_at_unexpected_scene_instead_of_walking_in_battle(self):
        from unittest.mock import patch
        r = object.__new__(Run); r.rep = {'steps': []}
        r.snap = lambda: {'scene': 15, 'x': 10, 'z': 20}
        calls = []
        def walk(x, z, **kw):
            calls.append((x,z)); r.trace = [(15,10,20)]
            return {'scene': 510, 'x': 0, 'z': 0}
        r.walk = walk; r.shot = lambda n: n+'.png'
        with patch('pathing.route', return_value=([(10,30),(40,30),(40,50)], 10)):
            with self.assertRaisesRegex(Fail, 'scene 510, wanted 15'):
                r.step(0, {'walk_to':[40,50], 'map':'fixture'})
        self.assertEqual(calls, [(10,30)])
        self.assertEqual(r.rep['steps'][0]['end']['scene'],510)

    def test_map_route_accepts_explicit_expected_scene_transition(self):
        from unittest.mock import patch
        r = object.__new__(Run); r.rep = {'steps': []}
        r.snap = lambda: {'scene': 15, 'x': 10, 'z': 20}
        def walk(x, z, **kw):
            r.trace = [(15,10,20)]; return {'scene': 16, 'x': 100, 'z': 200}
        r.walk = walk
        with patch('pathing.route', return_value=([(10,30),(40,50)], 10)):
            r.step(0, {'walk_to':[40,50], 'map':'fixture', 'expect_scene':16})
        self.assertTrue(r.rep['steps'][0]['ok'])


def test_free_readback_captures_and_targets_one_choice():
    from types import SimpleNamespace
    r = object.__new__(Run); r.rep = {'steps': []}; inputs = []; shots = []
    r.dialogue_open = lambda: sum(k == 'A' for k in inputs) < 3
    r.s = SimpleNamespace(press=lambda key, wait, hold: inputs.append(key))
    r.shot = lambda name: shots.append(name) or name + '.png'
    r.step(7, {'free': True, 'max': 3, 'shots': True, 'pre': 'RIGHT', 'pre_at': [1]})
    assert inputs == ['A', 'RIGHT', 'A', 'A']
    assert shots == ['free-7-000', 'free-7-001', 'free-7-002']
    assert r.rep['steps'][0]['presses'] == 3

class NativeFlashBaseline(unittest.TestCase):
    def baseline(self, raw, *, supplied=None, prior=False, size=None):
        import tempfile
        from pathlib import Path
        from types import SimpleNamespace
        from unittest.mock import Mock
        with tempfile.TemporaryDirectory() as tmp:
            r=object.__new__(Run); r.backend='headless'
            r.rep={'steps':[{'native_write':{}}] if prior else []}
            p=Path(tmp)/'qa.sav'; p.write_bytes(raw)
            r.s=SimpleNamespace(work=p.parent,save=supplied,sync_save=Mock(return_value=len(raw) if size is None else size))
            return r.native_flash_before()

    def test_unallocated_fresh_flash(self):
        import hashlib
        data, observation=self.baseline(b'')
        self.assertEqual(data,b'\xff'*65536)
        self.assertEqual(observation,dict(kind='unallocated_blank_cartridge',raw_bytes=0,raw_sha256=hashlib.sha256(b'').hexdigest()))

    def test_exact_flash_is_not_normalized(self):
        data, observation=self.baseline(b'\x11'*65536,supplied='existing.sav')
        self.assertEqual(data,b'\x11'*65536)
        self.assertEqual(observation['kind'],'observed_flash')

    def test_refuse_empty_loaded_or_written_flash(self):
        for args in ({'supplied':'existing.sav'},{'prior':True}):
            with self.assertRaises(Fail): self.baseline(b'',**args)

    def test_refuse_partial_and_mismatched_dump(self):
        with self.assertRaises(Fail): self.baseline(b'\xff'*1024)
        with self.assertRaises(Fail): self.baseline(b'',size=65536)
