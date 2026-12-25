"""Static source acceptance for Nythera's cliffside exterior (approved December 15, 2026), as installed in games/."""
import re, sys, tempfile, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'tools/ashfall_devkit/map_factory'), str(ROOT / 'tools/qa/collision'), str(ROOT / 'tools/qa/map_graphics')]
from PIL import Image
import nythera_blockout as n, sim, viewer, composition_bench as bench
TBS = ROOT / 'games/tbs/src'


class Village(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cv, cls.plan = n.build(); cls.tables = (TBS / 'scene/nythera_scene_tables.inc').read_text(); cls.scene = (TBS / 'scene/nythera.c').read_text()
        project = viewer.Project(str(ROOT)); cls.m = bench.open_map(bench.find_row('NorthroadMoonlightVillage', project), project)   # the installed files
        cls.seen, _ = sim.reach(cls.m, [(11, 52)], dynamic_blocked=[(x, n.ground_row(x, y)) for x, y in n.RESIDENTS.values()])

    @staticmethod
    def picture(path):
        with Image.open(path) as im:
            return im.mode, im.size, im.getpalette(), im.tobytes()

    def table(self, name):
        return self.tables.split(f'sNorthroadMoonlightVillage{name}[] = {{', 1)[1].split('\n};', 1)[0]

    def test_installed_files_are_the_generators(self):
        """The ground is nythera_ground.py's since 25 December 2026, drawn over the map the author's playtests mended by hand; it changes no square's walking and no height."""
        import subprocess, sys, tempfile, shutil
        from pathlib import Path
        root = Path(__file__).resolve().parents[2]; live = root/'games/tbs/src/map/fab_moonlightvillage'; before = root/'tools/ashfall_devkit/map_factory/frozen/nythera_before'
        kept = lambda f: [c.split(':')[1:] for l in (f/'map.txt').read_text().split('\n')[1:] for c in l.split()]
        self.assertEqual(kept(live), kept(before)); self.assertEqual((live/'shapes.tsv').read_bytes(), (before/'shapes.tsv').read_bytes())
        now = {f.name: f.read_bytes() for f in live.iterdir()}
        try:
            subprocess.run([sys.executable, str(root/'tools/ashfall_devkit/map_factory/nythera_ground.py'), '--write'], check=True, stdout=subprocess.DEVNULL)
            self.assertEqual({f.name for f in live.iterdir() if f.read_bytes() != now[f.name]}, set())
        finally:
            for n, b in now.items(): (live/n).write_bytes(b)

    def test_budget(self):
        r = self.plan['report']
        self.assertLessEqual(r['tiles'], 1024); self.assertLessEqual(r['palette_rows'], 14); self.assertLessEqual(r['animation_frames_in_sheet_d'], 512); self.assertEqual(r['unresolved_tile_words'], 0)

    def test_tables_follow_the_layout(self):
        ent, act = n.scene_rows()
        # R664: the path past the facility door is level with the inn yard (64), two rows further down in map space.
        moved = {'424, 32, 280,': '424, 64, 312,', 'PIXELS(408), PIXELS(0), PIXELS(344)': 'PIXELS(408), PIXELS(0), PIXELS(376)'}
        def now(row):
            for a, b in moved.items(): row = row.replace(a, b)
            return row
        for row in ent: self.assertIn(now(row), self.table('Entrances'))
        for row in act: self.assertIn(now(row), self.table('Actors'))
        self.assertIn('SCENE_EXIT(7, NorthroadNytheraAccess, 1)', self.tables); self.assertIn('SCENE_EXIT(1, NorthroadMoonlightVillage, 7)', self.tables)

    def test_every_door_resident_and_bridge_is_reached_with_the_residents_in_place(self):
        behaviour = lambda c: self.m.cell(*c)['behavior']
        for name, (x, y) in n.doors().items():
            c = (x, n.ground_row(x, y)); self.assertIn(c, self.seen, name); self.assertEqual(behaviour(c), n.DOOR_IDS[name])
            self.assertIn((x, n.ground_row(x, y + 1)), self.seen, name)
        self.assertEqual(behaviour(tuple(self.plan['cave'])), n.FACILITY_EXIT); self.assertIn(tuple(self.plan['cave']), self.seen)
        self.assertEqual({behaviour((x, n.ground_row(x, y))) for x, y in n.EXIT}, {1})
        for i, (x, y) in n.RESIDENTS.items():
            g = n.ground_row(x, y); self.assertTrue(any((x + a, g + b) in self.seen for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))), i)
        for c in self.plan['bridges']: self.assertIn(tuple(c), self.seen)

    def test_levels_join_only_by_stairs(self):
        steps = {(x + c, lip + hi // 2 - 1 + k) for x, lip, hi, lo in n.STAIRS for c in (0, 1) for k in range(3)}
        for x, z in self.seen:
            for dx, dz, d in bench.CARD:
                c = (x + dx, z + dz)
                if c in self.seen and not {c, (x, z)} & steps and self.cv.shape[c][1] != self.cv.shape[(x, z)][1]:
                    self.assertFalse(sim.edge(self.m, x, z, d), ((x, z), d))

    def test_every_tread_is_walked_straight_from_landing_to_landing(self):
        """Ayre's native finding: two stairs met a building at the top, so the climb stopped partway at 60.5 and 92.5 px."""
        for x, lip, hi, lo in n.STAIRS:
            for c in (x, x + 1):
                foot, head = lip + hi // 2 + 2, lip + hi // 2 - 2      # the flat cells below and above the three tread rows
                if (c, head) == (37, 23): continue                                    # a tree's trunk stands behind this landing, and is solid (R664)
                for start, heading, end, height in ((foot, 12, head, hi), (head, 4, foot, lo)):
                    w = sim.walk(self.m, c * 16 + 8, start * 16 + 8, heading, abs(head - foot) * 16)
                    self.assertIsNone(w['blocked_at'], (c, start, w['result'])); self.assertEqual(w['final'], (c * 16 + 8, end * 16 + 8))
                    self.assertEqual(sim.ground_at(self.m, *w['final']) / 65536, height * 8)

    def test_first_meeting_windows_clear_both_characters(self):
        """The bottom band (messages.c: top row = 20 - height) starts under Isaac's feet; a box over a speaker's head would not fit."""
        s = self.scene.split('static void Northroad_MoonlightFirstArrival(void) {', 1)[1].split('/* She flees', 1)[0]
        said = re.findall(r'Event_SetMessageId\((\w+)\);\s*Event_ShowMessageThenWait\((\w+)( \| SPEAKER_WINDOW_BOTTOM_BAND)?', s)
        self.assertEqual(len(said), 3); self.assertTrue(all(flag for _, _, flag in said))
        po = (ROOT / 'games/tbs/text/en.po').read_text(); camera = min(800 - 96, 2 * n.H * 8 - 160)
        for name, _, _ in said:
            body = re.search(r'msgctxt "' + name + r'"\nmsgid "\d+"\nmsgstr ((?:"[^\n]*"\n?)+)', po)[1]; text = ''.join(re.findall(r'"(.*)"', body))
            lines = max(page.count('\\n') + 1 for page in text.replace('{end_wait}', '').split('{page_break}')); height = 2 * lines + 2
            self.assertGreaterEqual((20 - height) * 8, 800 - camera, name)

    def test_first_arrival_is_staged_once_and_cannot_be_avoided(self):
        s = self.scene.split('static void Northroad_MoonlightFirstArrival(void) {', 1)[1].split('s32 Nythera_Initialize', 1)[0]
        for m in ('Apology', 'Isaac', 'Fascination', 'Aftermath'): self.assertIn('MsgMoonlightFirstAttack' + m, s)
        self.assertNotIn('Battle', s); self.assertIn('if (GameFlag_Get(FLAG_MOONLIGHT_ATTACK_SEEN)', s)
        self.assertLess(s.index('Actor_ReleaseById(ACTOR_MOONLIGHT_BURGUNDY)'), s.index('MsgMoonlightFirstAttackAftermath'))
        self.assertLess(s.index('MsgMoonlightFirstAttackAftermath'), s.index('GameFlag_Set(FLAG_MOONLIGHT_ATTACK_SEEN)'))
        import json, nythera_storyboard as ns
        plan = json.loads(ns.PLAN.read_text()); self.assertEqual(ns.check(self.m, plan), [])
        walks = [(b['walk'], *b['to']) for b in plan['beats'] if 'walk' in b]
        blow = self.scene.split('static void Northroad_MoonlightHitIsaac(void) {', 1)[1].split('\n}', 1)[0]; s = s.replace('Northroad_MoonlightHitIsaac();', blow)
        self.assertEqual(walks, [(a, int(x), int(z)) for a, x, z in re.findall(r'Actor_(?:Walk|Move)ToAndWait\((\w+), (\d+), (\d+)\)', s)])   # code and plan agree

    def test_kept_positions_settle_on_open_ground(self):
        self.assertIn('Actor_SetPosition(ACTOR_PARTY_LEADER, PIXELS(176), PIXELS(840))', self.scene); self.assertIn((176 // 16, 840 // 16), self.seen)

    def test_moon_pool_planes_and_no_global_tint(self):
        # The pool's water is on the middle layer over its reflection; walls, steps and bridge decks share that layer (under people).
        px, py, pw, ph = n.POND
        self.assertTrue(any(any(self.cv.cells[1][y][x]) for y in range(py, py + ph) for x in range(px, px + pw)))
        self.assertNotIn('SceneId_NorthroadMoonlightVillage', (ROOT / 'games/tbs/include/ashfall_day_night.h').read_text())

    def test_fog_is_scene_local_and_bounded(self):
        state = viewer.blend_inventory((TBS / 'map/fab_moonlightvillage/blend.tsv').read_text())
        self.assertEqual(state['firstTargets'], [])                    # only semi-transparent sprites blend; no layer turns to glass
        fog = (TBS / 'scene/nythera_fog.inc').read_text()
        import nythera_storyboard as ns
        bank, drift = ns.fog_tables(fog)
        self.assertEqual(ns.FOG_BANK.read_text(), ns.fog_bank_c(ns.fog_bank())); self.assertEqual(bank, ns.fog_bank())   # generated, never hand-edited; nothing is drawn at run time
        self.assertTrue(all(not bank[y][x] for y in range(32) for x in range(128) if y in (0, 31) or x in (0, 127)))   # no bank is cut at its edge
        self.assertTrue(all(w[2] >= 240 + 128 and w[3] >= 160 + 32 for w in drift)); self.assertGreaterEqual(len({tuple(w[2:4]) for w in drift}), 12)   # wraps off screen, each in its own box
        self.assertEqual(len(drift), 12); self.assertEqual(max(map(max, bank)), 12)
        self.assertIn('Oam_AddSpriteAtDepth(sprite, 0)', fog); self.assertIn('0xdc00', fog)      # last depth slot; palette 13, priority 3
        self.assertNotIn('PLTT', fog); self.assertIn('if (gVramCacheEntries[entry].size != FOG_BYTES)\n    return;', fog)
        self.assertIn('(REG_DISPCNT & FOG_WINDOWS_ON)', fog)
        self.assertEqual(self.scene.count('Nythera_StartFog();'), 1)

    def test_inn_service_and_area_names(self):
        self.assertIn('EVENT(Northroad_TalkMoonlightInn)', self.tables); self.assertIn('Inn_CheckIn(INN_MOONLIGHT_VILLAGE, ACTOR_FIRST_PLACED);', self.scene)
        self.assertIn('if (innId == INN_MOONLIGHT_VILLAGE)\n    return 10;', (TBS / 'shop/shop/inn.c').read_text())
        rules = (TBS / 'overworld/scene_rules.s').read_text()
        for room in ('Village', 'KeeperHome', 'Inn', 'WesternHome', 'EasternHome', 'MeetingHouse'): self.assertIn('scene_name NorthroadMoonlight' + room + ', -1, 10632', rules)


if __name__ == '__main__': unittest.main()
