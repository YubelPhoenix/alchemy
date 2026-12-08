#!/usr/bin/env python3
"""Tests for composite tilesets, textures, sliced rooms, locked regions, Townforge, Dunforge and forge_qa."""
import json, sys, tempfile, unittest  # noqa: E401
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mapfab, townforge, dunforge, forge_qa, composite  # noqa: E402,F401
sys.path.insert(0, str(HERE.parents[1] / 'qa/map_graphics'))

TOWN = json.loads((HERE / 'specs/town_harbor_demo.json').read_text())
DUN = json.loads((HERE / 'specs/dungeon_gaol_demo.json').read_text())


class Composite(unittest.TestCase):
    def test_mixed_tileset_needs_composite(self):
        with self.assertRaises(mapfab.FabError):
            mapfab.Library('harbor')
        self.assertEqual(mapfab.Library('harbor', mixed=True).tilesets, 2)

    def test_harbor_fits_gba_limits_and_is_deterministic(self):
        spec = townforge.Plan(TOWN).build().exterior_spec()
        a = mapfab.Builder(spec); a.build(); b = mapfab.Builder(spec); b.build()
        r = a.comp.report()
        self.assertLessEqual(r['tiles'], composite.TILE_LIMIT); self.assertLessEqual(r['palette_rows'], composite.PALETTE_ROWS)
        self.assertEqual(r['unresolved_tile_words'], 0)
        self.assertEqual(a.m.layers, b.m.layers); self.assertEqual(a.tables.mt, b.tables.mt)
        self.assertFalse(any(w & composite.PLACEHOLDER for row in a.tables.mt for w in row))

    def test_rebuild_over_disk_is_append_only(self):
        spec = townforge.Plan(TOWN).build().exterior_spec()
        with tempfile.TemporaryDirectory() as t:
            out = Path(t); b = mapfab.Builder(spec); b.build(); mapfab.write_output(spec, b, out)
            mt1 = (out / 'metatiles.tsv').read_text(); pal1 = (out / 'palette.png').read_bytes()
            b2 = mapfab.Builder(spec, mapfab.read_tables(out), out); b2.build(); mapfab.write_output(spec, b2, out, only='north')
            self.assertEqual((out / 'metatiles.tsv').read_text(), mt1)
            self.assertEqual((out / 'palette.png').read_bytes(), pal1)
            r, _ = mapfab.check(spec, out); self.assertEqual(r['status'], 'passed', r['summary'])


class Locked(unittest.TestCase):
    def test_locked_rect_survives_rebuild_with_another_seed(self):
        spec = townforge.Plan(TOWN).build().exterior_spec(); spec['locked'] = [[2, 2, 6, 5]]
        with tempfile.TemporaryDirectory() as t:
            out = Path(t); b = mapfab.Builder(spec); b.build(); mapfab.write_output(spec, b, out)
            before = mapfab.parse_grid((out / 'map.txt').read_text(), b.m.W, b.m.H)
            spec2 = dict(spec, seed=spec['seed'] + 99)
            b2 = mapfab.Builder(spec2, mapfab.read_tables(out), out); b2.build(); mapfab.write_output(spec2, b2, out)
            after = mapfab.parse_grid((out / 'map.txt').read_text(), b.m.W, b.m.H)
            for li in range(3):
                for y in range(2, 7):
                    for x in range(2, 8):
                        self.assertEqual(before[li][y * b.m.W + x], after[li][y * b.m.W + x])


class Town(unittest.TestCase):
    def test_every_door_linked_both_ways(self):
        with tempfile.TemporaryDirectory() as t:
            p, ext, ints, plan = townforge.generate(TOWN, t)
            sc = {s['name']: s for s in plan['scenes']['scenes']}; town = sc['Northroad' + TOWN['label']]
            self.assertEqual(len(ints), len(p.doors)); self.assertGreaterEqual(len(p.doors), 6)
            for e in town['exits'][1:]:
                inner = sc[e['to']]
                self.assertTrue(any(x['to'] == town['name'] and x['entrance'] == e['id'] for x in inner['exits']))
                self.assertTrue(any(en['id'] == e['id'] for en in town['entrances']))

    def test_variety_and_qa(self):
        spec = townforge.Plan(TOWN).build().exterior_spec(); r = forge_qa.qa_spec(spec)
        self.assertEqual(r['status'], 'passed', {k: v for k, v in r['checks'].items() if v.get('status') == 'failed'})
        self.assertGreaterEqual(len(r['checks']['repetition']['building_use']), 4)

    def test_seed_changes_layout(self):
        a = townforge.Plan(TOWN, 1).build().exterior_spec(); b = townforge.Plan(TOWN, 2).build().exterior_spec()
        self.assertNotEqual(a['sections'], b['sections'])


class Terrace(unittest.TestCase):
    def test_raised_district_reached_only_by_stairs(self):
        import sim
        p = townforge.Plan(TOWN).build(); spec = p.exterior_spec(); tr = spec['generator']['terrace']
        self.assertTrue(tr and tr['height'] == 4)
        b = mapfab.Builder(spec); b.build(); fm = mapfab.FabMap(b); W = b.m.W; ey = tr['edge_y']
        sh = b.tables.shapes
        self.assertEqual(sh[b.m.layers[0][(ey - 3) * W + 5][2]][1], 4, 'terrace ground stands 4 higher')
        self.assertEqual(sh[b.m.layers[0][(ey + 2) * W + 5][2]][1], 0, 'ground below stays at 0')
        e = spec['entrances'][0]; seen, _ = sim.reach(fm, [(e['x'], e['y'])])
        self.assertIn((tr['stairs'][0], ey - 3), seen, 'the terrace is reached up the stairs')
        blocked, _ = sim.reach(fm, [(e['x'], e['y'])], dynamic_blocked=[(c + k, ey - r) for c in tr['stairs'] for k in (0, 1) for r in (0, 1)])
        self.assertNotIn((tr['stairs'][0], ey - 3), blocked, 'with the stairs closed the terrace is out of reach (retaining wall)')


    def test_two_levels_step_up_from_the_harbor(self):
        """"levels": 2: the middle band stands `lower` above the harbor and the north band `height` above it,
        each behind its own retaining wall with stairs at the cross streets; every entrance is reached."""
        import sim
        town = dict(TOWN, id=TOWN['id'] + '_two', label=TOWN['label'] + 'Two', size=[48, 58],
                    terrace=dict(TOWN['terrace'], levels=2, lower=4))
        p = townforge.Plan(town).build(); spec = p.exterior_spec()
        elev = {s['name']: s.get('elevation', 0) for s in spec['sections']}
        self.assertEqual((elev['north'], elev['middle'], elev['harbor']), (8, 4, 0))
        b = mapfab.Builder(spec); b.build(); fm = mapfab.FabMap(b); W = b.m.W; sh = b.tables.shapes
        self.assertEqual(sh[b.m.layers[0][(p.edge2_y - 3) * W + 5][2]][1], 4, 'middle ground stands 4 higher')
        self.assertEqual(sh[b.m.layers[0][(p.edge_y - 3) * W + 5][2]][1], 8, 'north ground stands 8 higher')
        e = spec['entrances'][0]; seen, _ = sim.reach(fm, [(e['x'], e['y'])])
        for x in spec['entrances']:
            self.assertIn((x['x'], x['y']), seen, f'entrance {x["id"]} reached')


class Styles(unittest.TestCase):
    def test_village_and_stucco_towns_generate_and_pass_qa(self):
        for name in ('town_village_demo.json', 'town_stucco_demo.json'):
            town = json.loads((HERE / 'specs' / name).read_text())
            with tempfile.TemporaryDirectory() as t:
                p, ext, ints, plan = townforge.generate(town, t)
                self.assertGreaterEqual(len(p.doors), 5, name); self.assertEqual(len(ints), len(p.doors))
                r = forge_qa.qa_spec(ext)
                self.assertEqual(r['status'], 'passed', (name, {k: v for k, v in r['checks'].items() if v.get('status') == 'failed'}))
                self.assertGreaterEqual(len(r['checks']['repetition']['building_use']), 4, name)
                for s in ints:
                    b = mapfab.Builder(s); b.build(); self.assertEqual(mapfab.reachability(b)['status'], 'passed', s['id'])


class Dungeon(unittest.TestCase):
    def test_roles_and_solvable(self):
        with tempfile.TemporaryDirectory() as t:
            g, specs, plan, rep = dunforge.generate(DUN, t)
            self.assertEqual(rep['status'], 'passed', rep['problems'])
            roles = [r for f in g.floors for r in f.roles]
            for need in ('entry', 'key', 'boss'):
                self.assertIn(need, roles)
            self.assertEqual(roles.count('boss'), 1); self.assertEqual(g.floors[-1].roles.count('boss'), 1)
            self.assertTrue(all(f['loops'] >= 1 for f in rep['floors']))
            q = plan['quest']; self.assertIn('warden', q['battles']); self.assertEqual(len(q['npcs']), 3)
            # each quest NPC's trigger row goes to the table of the floor its actor stands on, at its actor id
            scenes = {s['name']: s for s in plan['scenes']['scenes']}
            for npc, role in zip(q['npcs'], ('entry', 'key', 'boss')):
                floor = g.npc_rooms[role][0]; name = npc['table'][1:-len('Triggers')]
                self.assertEqual(name, plan['scenes']['scenes'][floor]['name'], npc['name'])
                actors = scenes[name]['actors']; spot = g.npc_rooms[role][2]
                self.assertEqual((actors[npc['actor'] - 8]['x'], actors[npc['actor'] - 8]['z']), (spot[0] * 16 + 8, spot[1] * 16 + 8))

    def test_move_puzzle_native_shape(self):
        with tempfile.TemporaryDirectory() as t:
            g, specs, plan, rep = dunforge.generate(DUN, t)
            pz = rep['puzzles'][0]
            self.assertIsNotNone(pz['pushes']); self.assertTrue(pz['gate_blocks_way_down']); self.assertTrue(pz['way_down_after_solving'])
            self.assertEqual(pz['softlock_positions'], 0)
            q = plan['quest']['puzzles']['gate1']; self.assertEqual(q['kind'], 'pillar_plate'); self.assertIn('gate_open', plan['quest']['flags'])
            actors = [a for s in plan['scenes']['scenes'] for a in s['actors'] if a['sprite'] == 'SPRITE_STONE_PILLAR']
            self.assertEqual(len(actors), 1)

    def test_composite_animation_rewritten(self):
        import animation
        spec = townforge.Plan(TOWN).build().exterior_spec(); b = mapfab.Builder(spec); b.build()
        script = b.comp.anim_script(); self.assertTrue(script)
        cmds, chans, end, n = animation.program(script)
        self.assertGreaterEqual(len(chans), 1)
        for op, v in cmds.values():
            if op == 'frame':
                self.assertLess(v[2], 1024); self.assertGreaterEqual(v[0], 1536) if v[1] == 1 and v[0] else None

    def test_many_seeds_stay_solvable(self):
        for seed in range(1, 9):
            g = dunforge.Dungeon(DUN, seed); g.floor_npcs = [g.floor_spec(k)[1] for k in range(len(g.floors))]
            specs = [g.floor_spec(k)[0] for k in range(len(g.floors))]
            r = g.report(specs); self.assertEqual(r['status'], 'passed', (seed, r['problems']))

    def test_slice_walls_are_solid_and_floors_walkable(self):
        spec = dict(id='slice_unit', label='SliceUnit', library='gaol', size=[24, 20], seed=1,
                    sections=[dict(name='s', ops=[dict(op='fill', terrain='void'),
                                                  dict(op='slice', autotile='hall', rects=[[3, 3, 6, 5], [9, 5, 8, 2], [14, 7, 4, 8]])])],
                    entrances=[dict(id=1, x=5, y=5)])
        b = mapfab.Builder(spec); b.build(); W = b.m.W
        self.assertTrue(b.m.solid[2 * W + 5]); self.assertFalse(b.m.solid[5 * W + 5]); self.assertFalse(b.m.solid[6 * W + 12])
        self.assertEqual(mapfab.reachability(b)['status'], 'passed')


if __name__ == '__main__':
    unittest.main()
