"""Blackmere residential native registration, map reachability and door reciprocity."""
from pathlib import Path
import sys,unittest,re
from collections import deque
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/qa/map_graphics'))
import viewer
class Houses(unittest.TestCase):
 def test_native_rooms(self):
  p=viewer.Project(ROOT);ext=p.load(216);code=(ROOT/'games/tbs/src/scene/gaol.c').read_text();s=(ROOT/'games/tbs/src/field/scenes.s').read_text()
  for i,name,slug,door,spawn,actor in [(222,'BlackmereClerkHome','clerkhome',(24,6),(104,200),(120,136)),(223,'BlackmereFamilyHome','familyhome',(5,20),(152,216),(152,136)),(224,'BlackmereWorkshop','workshop',(24,20),(152,248),(184,152))]:
   flag=i-218;x,y=door;d=p.load(i);w,h=[v//2 for v in d['header'][2:4]]
   self.assertEqual(ext['cells'][y*128+x][1],flag);self.assertEqual(ext['cells'][(y+1)*128+x][1],0)
   self.assertIn(f'SCENE_EXIT({flag},{name},1)',code);self.assertIn(f'SCENE_EXITS({name}),SCENE_EXIT(1,Blackmere,{flag})',code)
   self.assertIn(f'scene {name}, 0x468, 0x49, 2, 0x{i:x}',s)
   self.assertIn(f'GAOL_IS({name})?{slug}Entrances:',code)
   for kind in ['Exits','Actors','Triggers']:self.assertIn(f'if(GAOL_IS({name}))return {slug}{kind};',code)
   start=tuple(v//16 for v in spawn);npc=tuple(v//16 for v in actor);q=deque([start]);seen={start};exit_seen=False
   self.assertEqual(d['cells'][start[1]*128+start[0]][1],0);self.assertEqual(d['cells'][npc[1]*128+npc[0]][1],0)
   while q:
    x,y=q.popleft()
    for dx,dy in [(0,1),(0,-1),(1,0),(-1,0)]:
     a,b=x+dx,y+dy
     if not(0<=a<w and 0<=b<h) or (a,b) in seen or (a,b)==npc:continue
     kind=d['cells'][128*b+a][1]
     if kind==1:exit_seen=True
     if kind in (0,1):seen.add((a,b));q.append((a,b))
   self.assertTrue(exit_seen);self.assertTrue(any((npc[0]+dx,npc[1]+dy) in seen for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]));self.assertFalse(p.render(i)[1])
if __name__=='__main__':unittest.main()
