"""Source-level Blackmere courtyard checks; native evidence is separate."""
from collections import deque
from pathlib import Path
import sys
import unittest
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/ashfall_devkit/map_factory'))
import mapfab

class Courtyard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.src = mapfab.Source.get('map_editor_blackmere')
    def test_wall_and_supply_props(self):
        s = self.src
        for x in range(12, 18):
            self.assertEqual(s.cell(0, x, 0)[1], 255)
            self.assertIn(s.cell(1, x, 0)[0], (0x325, 0x326))
        for x,y in [(13,2),(13,3),(16,2),(12,5),(17,5)]:
            self.assertEqual(s.cell(0,x,y)[1],255)
            self.assertNotEqual(s.cell(1,x,y)[0],0x1a)
        for y in range(1,10):
            self.assertEqual(s.cell(0,14,y)[1],0)
            self.assertEqual(s.cell(0,15,y)[1],0)
    def test_walkable_lane_and_old_door_approaches(self):
        s=self.src
        actors={(200//16,200//16),(296//16,264//16),(216//16,72//16),(264//16,88//16)}
        start=(14,22); seen={start}; q=deque([start])
        while q:
            x,y=q.popleft()
            for dx,dy in [(0,1),(0,-1),(1,0),(-1,0)]:
                c=(x+dx,y+dy)
                if c in seen or c in actors or not (0<=c[0]<s.W and 0<=c[1]<s.H):continue
                if s.cell(0,*c)[1]==0:seen.add(c);q.append(c)
        for target in [(14,1),(13,6),(15,5),(5,9),(24,7),(11,21),(5,21),(24,21)]:
            self.assertIn(target,seen)
        for x,y,exit_id in [(5,8,3),(24,6,4),(11,20,2),(5,20,5),(24,20,6),(14,23,1),(15,23,1)]:
            self.assertEqual(s.cell(0,x,y)[1],exit_id)
    def test_dialogue_registration(self):
        c=(ROOT/'games/tbs/src/scene/gaol.c').read_text()
        for i,name in [(2,'Porter'),(3,'Elder')]:
            self.assertIn(f'TRIGGER_TALK,ACTOR_FIRST_PLACED+{i},CONDITION_ALWAYS,MSGNO(MsgWeyardBlackmereRation{name})',c)
            self.assertIn(f'PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED+{i},CONDITION_ALWAYS,MSGNO(MsgWeyardBlackmereRation{name}Thought)',c)
if __name__=='__main__':unittest.main()
