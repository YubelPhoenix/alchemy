"""Forsaken Parish: every door is reached and leads back, nothing looks open and blocks, and the officers' story is wired."""
import re, sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(ROOT/'tools/qa/collision'), str(ROOT/'tools/qa/map_graphics')]
import approve, core, json, sim
GAOL = (ROOT/'games/tbs/src/scene/gaol.c').read_text(); STORY = (ROOT/'games/tbs/src/field/story_scenes.c').read_text()
class Parish(unittest.TestCase):
    def test_walls_are_honest(self): self.assertEqual(approve.check('ForsakenParish', json.load(open(approve.BOOK)))[0], [])
    def test_every_way_out_is_reached(self):
        m = core.Map(str(ROOT), 'Field_EditorParishExterior'); ok = sim.reach(m, [(13, 36)], strict=False)[0]
        for door in ((8, 14), (24, 21), (36, 30), (32, 24), (35, 15), (13, 37), (34, 36)): self.assertIn(door, ok)
        rows = re.findall(r'\{(\d),CONDITION_ALWAYS,(\d+),(\d+),(\d+)', GAOL[GAOL.index('parishEntrances[]='):].split('\n')[0]); self.assertEqual(len(rows), 6)
        for _, x, _, z in rows: self.assertIn((int(x)//16, int(z)//16), ok)
    def test_story(self):
        self.assertIn('Parish_OnArrival', GAOL)
        for flag in ('DOORWAY', 'STOOD', 'CELLAR', 'SISTER_ASKED', 'DARA_TOLD', 'DARA_HOME'): self.assertIn('GameFlag_SetFar(FLAG_PARISH_'+flag, STORY)
class TownsAreOpen(unittest.TestCase):
    def test_every_town_shows_and_opens(self):
        w = (ROOT/'games/tbs/src/scene/world_map.c').read_text()
        for icon in ('BLACKMERE', 'STUMP_VILLAGE', 'TEMPLE', 'VILLAGE'): self.assertIn('SPRITE_WORLD_MAP_'+icon+', CONDITION_ALWAYS', w)
        for town in ('Blackmere', 'Mournhollow', 'ForsakenParish', 'Veilrest', 'Ossuary', 'Aqueduct'):
            body = w.split('static void WorldMap_Enter'+town+'(void) {')[1].split('\n}')[0]; self.assertEqual(set(re.findall(r'GameFlag_Get\((\w+)', body))-{'FLAG_WORLD_MAP_ORDINARY_ACTORS'}, set())
if __name__ == '__main__': unittest.main()
