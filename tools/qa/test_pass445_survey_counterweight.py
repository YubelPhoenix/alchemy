"""Source-level invariants; native movement/reload evidence is separate."""
from collections import deque
from pathlib import Path
import sys
import unittest
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/ashfall_devkit/map_factory'))
import mapfab

class Counterweight(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = (ROOT / 'games/tbs/src/scene/survey_cavern.c').read_text()
        cls.m = mapfab.Source.get('map_editor_kalaysurveyancientchamber')
    def test_native_plate_and_ground(self):
        m = self.m
        self.assertEqual(m.cell(0,23,12), m.cell(0,15,12))
        for cell in ((21,12),(22,12),(23,12),(23,14),(23,16),(22,14),(22,16)):
            self.assertEqual(m.cell(0,*cell)[1:], (0,0))
    def test_reciprocal_path_with_pillar_positions(self):
        m = self.m
        for pillar in ((21,12),(22,12),(23,12)):
            blocked = {(23,14),(23,16),(4,19),pillar}
            start = (14,25); seen = {start}; q = deque([start])
            while q:
                x,y = q.popleft()
                for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                    n = x+dx,y+dy
                    if n in blocked or n in seen or not (0<=n[0]<m.W and 0<=n[1]<m.H): continue
                    if m.cell(0,*n)[1] in (0,1,2): seen.add(n);q.append(n)
            self.assertIn((20,7),seen)
            self.assertIn((22,14),seen)
            self.assertIn((22,16),seen)
    def test_claim_only_after_solve_and_inventory_success(self):
        c=self.source
        f=c[c.index('static void SurveyAncient_CounterweightChest'):c.index('static const struct ActorTemplate sSurveyAncientActors')]
        order=['GameFlag_Get(FLAG_SURVEY_COUNTERWEIGHT_CLAIMED)', '!GameFlag_Get(FLAG_SURVEY_COUNTERWEIGHT_SET)', 'PartyInventory_Add(ITEM_ELIXIR) == -1', 'GameFlag_Set(FLAG_SURVEY_COUNTERWEIGHT_CLAIMED)']
        self.assertEqual([f.index(n) for n in order],sorted(f.index(n) for n in order))
        self.assertEqual(f.count('PartyInventory_Add('),1)
    def test_native_move_and_stable_solved_template(self):
        c=self.source
        self.assertIn('pillar->x.fixed >> 20 == 23 && pillar->z.fixed >> 20 == 12',c)
        self.assertIn('PSYNERGY_ON_ACTOR(ABILITY_MOVE), SURVEY_ANCIENT_PILLAR, FLAG_SURVEY_COUNTERWEIGHT_SET',c)
        self.assertIn('SPRITE_STONE_PILLAR, FLAG_SURVEY_COUNTERWEIGHT_SET, MOVEMENT_TYPE_STAND,\n      PIXELS(344), 0, PIXELS(200)',c)
        self.assertIn('SPRITE_STONE_PILLAR, IF_FLAG_SET(FLAG_SURVEY_COUNTERWEIGHT_SET), MOVEMENT_TYPE_STAND,\n      PIXELS(376), 0, PIXELS(200)',c)
if __name__ == '__main__': unittest.main()
