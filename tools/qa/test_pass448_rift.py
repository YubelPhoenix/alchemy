"""Pass448 source checks, not native acceptance."""
from pathlib import Path
from collections import deque
import sys,unittest,json
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab
class RiftTraces(unittest.TestCase):
 def test_two_door_route_with_solid_actors(self):
  m=mapfab.Source.get('map_191')
  if (m.W,m.H)!=(22,24): self.skipTest('Original geometry: run on preserved Pass448 branch; Pass449 installed geometry checked separately')
  a=(4,21);b=(11,21);blocked={(5,17),(13,18)};q=deque([a]);seen={a}
  while q:
   x,y=q.popleft()
   for n in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
    if n in seen or n in blocked or not(0<=n[0]<m.W and 0<=n[1]<m.H):continue
    if m.cell(0,*n)[1]!=255:seen.add(n);q.append(n)
  for n in (b,(5,18),(13,17),(12,18)):self.assertIn(n,seen)
 def test_both_traces_are_required_and_do_not_gate_exit(self):
  c=(ROOT/'games/tbs/src/scene/umbral_rift.c').read_text()
  self.assertIn('if (GameFlag_Get(FLAG_RIFT_WEST_TRACE_READ) &&\n      GameFlag_Get(FLAG_RIFT_EAST_TRACE_READ))',c)
  t=c.split('static struct Trigger sUmbralCrossboneTriggers[] = {')[1].split('};')[0]
  self.assertIn('UMBRAL_CROSSBONE_TO_FOUNTAIN, CONDITION_ALWAYS',t)
  self.assertIn('UMBRAL_CROSSBONE_TO_MAZE, CONDITION_ALWAYS',t)
  self.assertIn('PSYNERGY_ANYWHERE(ABILITY_REVEAL, PSYNERGY_PHASE_ACTS)',t)
  self.assertIn('PIXELS(88), 0, PIXELS(280)' if mapfab.Source.get('map_191').W==22 else 'PIXELS(168), 0, PIXELS(136)',c)
 def test_sarah_report_independent(self):
  c=(ROOT/'games/tbs/src/scene/kalay.c').read_text();s=c.split('if (GameFlag_Get(FLAG_WEYARD_MOGALL_ESCORT_DONE) &&',1)[1].split('  if (GameFlag_Get(FLAG_MOURNHOLLOW_CLERK_COMPARED)',1)[0]
  self.assertIn('!GameFlag_Get(FLAG_WEYARD_SARAH_ESCORT_SHARED)',s)
  self.assertIn('GameFlag_Set(FLAG_WEYARD_SARAH_ESCORT_SHARED)',s)
  self.assertNotIn('FLAG_WEYARD_SARAH_MOGALL_SHARED',s)
 def test_redevelopment_strict_walls_and_reciprocal_reach(self):
  import sim
  if mapfab.Source.get('map_191').W!=22: self.skipTest('Historical prefab source is preserved at Pass448; installed layout checked by Pass449 tests')
  spec=json.loads((ROOT/'docs/rift-redevelopment/crossbone-candidate.json').read_text())
  b=mapfab.Builder(spec);b.build();m=mapfab.FabMap(b)
  floor={(x,y) for rx,ry,rw,rh in spec['sections'][0]['ops'][1]['rects'] for y in range(ry,ry+rh) for x in range(rx,rx+rw)}
  for y in range(b.m.H):
   for x in range(b.m.W):
    if (x,y) not in floor:self.assertEqual(b.m.layers[0][y*b.m.W+x][1],255,(x,y))
  targets={(e['x'],e['y']) for e in spec['entrances']+spec['targets']}
  for e in spec['entrances']:
   seen,_=sim.reach(m,[(e['x'],e['y'])]);self.assertTrue(targets<=set(seen));self.assertTrue(set(seen)<=floor)
  self.assertEqual({c[1] for c in b.m.layers[0] if 1<=c[1]<=239},{1,2})
if __name__=='__main__':unittest.main()
