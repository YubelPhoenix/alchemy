"""Source invariants for the optional flooded chamber recovery; not runtime evidence."""
from collections import deque
from pathlib import Path
import sys
import unittest
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/ashfall_devkit/map_factory'))
import mapfab

class FloodCache(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = (ROOT / 'games/tbs/src/scene/survey_cavern.c').read_text()
    def test_props_and_bypass(self):
        s = mapfab.Source.get('map_editor_kalaysurveyfloodedoriginal')
        props = {(24, 15), (27, 15)}
        for cell in props:
            self.assertEqual(s.cell(0, *cell)[1:], (0, 0))
        start = (22, 29)
        seen = {start}; q = deque([start])
        while q:
            x, y = q.popleft()
            for dx, dy in [(1,0),(-1,0),(0,1),(0,-1)]:
                c = (x+dx,y+dy)
                if c in seen or c in props or not (0 <= c[0] < s.W and 0 <= c[1] < s.H): continue
                if s.cell(0,*c)[1] == 0: seen.add(c); q.append(c)
        for cell in [(21,4), (21,30), (24,16), (27,16)]: self.assertIn(cell, seen)
        self.assertEqual(s.cell(0,21,3)[1],2)
        self.assertEqual(s.cell(0,22,31)[1],1)
    def test_reward_only_after_local_reveal_and_successful_add(self):
        c=self.source
        self.assertIn('PSYNERGY_ANYWHERE(ABILITY_REVEAL, PSYNERGY_PHASE_ACTS)',c)
        self.assertIn('leader->x.part.pixel >= 400 && leader->x.part.pixel <= 456',c)
        self.assertIn('leader->z.part.pixel >= 224 && leader->z.part.pixel <= 272',c)
        f=c[c.index('static void SurveyFlooded_SearchCrate'):c.index('static const struct ActorTemplate sSurveyFloodedActors')]
        names=['GameFlag_Get(FLAG_SURVEY_FLOOD_CACHE_TAKEN)', '!GameFlag_Get(FLAG_SURVEY_FLOOD_LATCH_REVEALED)', 'PartyInventory_Add(ITEM_VIAL) == -1', 'GameFlag_Set(FLAG_SURVEY_FLOOD_CACHE_TAKEN)']
        offsets=[f.index(n) for n in names];self.assertEqual(offsets,sorted(offsets))
        self.assertEqual(f.count('PartyInventory_Add('),1)
    def test_only_flooded_dispatch(self):
        self.assertIn('SceneId_SurveyCavernFlooded) return sSurveyFloodedActors;',self.source)
        self.assertIn('SceneId_SurveyCavernFlooded) return sSurveyFloodedTriggers;',self.source)
if __name__ == '__main__': unittest.main()
