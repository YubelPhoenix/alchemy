"""Source map and clue reachability checks; runtime evidence is separate."""
from collections import deque
from pathlib import Path
import sys
import unittest
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/ashfall_devkit/map_factory'))
import mapfab

class MournhollowLoading(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.src = mapfab.Source.get('map_editor_mournhollow')

    def test_loading_point_and_collision(self):
        s = self.src
        _, behavior, shape = s.cell(0,20,20)
        self.assertEqual(behavior,51)
        self.assertEqual(s.d['shapes'][shape], [0,16,0,0])
        self.assertEqual(s.cell(1,20,20)[0],0x348)
        for x,y in [(21,20),(21,21)]:
            self.assertEqual(s.cell(0,x,y)[1],255)
        self.assertEqual(s.cell(0,20,19)[1],0)

    def test_existing_paths_and_exits(self):
        s=self.src
        start=(14,21); seen={start}; q=deque([start])
        while q:
            x,y=q.popleft()
            for dx,dy in [(0,1),(0,-1),(1,0),(-1,0)]:
                c=(x+dx,y+dy)
                if c in seen or not (0<=c[0]<s.W and 0<=c[1]<s.H):continue
                if s.cell(0,*c)[1]==0:seen.add(c);q.append(c)
        for target in [(5,8),(15,7),(25,18),(25,7),(12,14),(20,19),(14,22),(15,22)]:
            self.assertIn(target,seen)
        for x,y,behavior in [(5,7,2),(15,6,3),(25,17,4),(25,6,5),(12,13,50),(14,23,1),(15,23,1)]:
            self.assertEqual(s.cell(0,x,y)[1],behavior)

    def test_inspection_does_not_grant_evidence(self):
        c=(ROOT/'games/tbs/src/scene/gaol.c').read_text()
        body=c.split('static void MournhollowLoadingPoint(void) {',1)[1].split('static const struct Trigger',1)[0]
        self.assertIn('GameFlag_Get(FLAG_MOURNHOLLOW_PROVISIONER_READ)',body)
        self.assertNotIn('GameFlag_Set',body)
        self.assertNotIn('PartyInventory_Add',body)
        self.assertIn('EXAMINE_TRIGGER(EXAMINE_SILENT),51,CONDITION_ALWAYS,EVENT(MournhollowLoadingPoint)',c)

if __name__=='__main__': unittest.main()
