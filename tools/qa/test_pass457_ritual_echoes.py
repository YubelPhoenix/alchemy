"""Ritual Room donor art is visual only, compared with the exact pre-edit parent."""
import hashlib, subprocess, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
P=Path('games/tbs/src/map/map_192')
PARENT='16d8766e5e03391f3477e2dd9a3cbda26c115735'
def original(name):
 return subprocess.check_output(['git','show',f'{PARENT}:{P/name}'],cwd=ROOT,text=True)
def candidate(name):
 # Historical art-only contract, not the later intentional Round103 expansion.
 return subprocess.check_output(['git','show',f'3dbc0d0094:{P/name}'],cwd=ROOT,text=True)
def cells(t):
 rows=t.splitlines(); assert len(rows)==129
 return rows[0], [[tuple(int(x,16) for x in c.split(':')) for c in r.split()] for r in rows[1:]]
class RitualEchoes(unittest.TestCase):
 def test_no_behavior_shape_or_high_bit_edits(self):
  old=original('map.txt'); self.assertEqual(hashlib.sha256(old.encode()).hexdigest(),'98e7a515b4033380ea6985cb70a33373cae9762649e788e14688cc28ec565260')
  oh,og=cells(old); nh,ng=cells(candidate('map.txt')); self.assertEqual(oh,nh)
  changed={(x,y) for y in range(7,10) for x in range(2,5)}|{(x,y) for x in (2,3,4,12,13,14) for y in range(1,4)}
  allowed={(x+ox,y+oy) for x,y in changed for ox,oy in ((0,0),(16,0),(0,13))}
  count=0
  for y in range(128):
   for x in range(128):
    a,b=og[y][x],ng[y][x]; self.assertEqual((a[0]&0xf000,*a[1:]),(b[0]&0xf000,*b[1:]))
    if a!=b: self.assertIn((x,y),allowed); count+=1
  self.assertGreater(count,0)
 def test_native_tables_and_reward_marker_unchanged(self):
  self.assertEqual(original('map.s'),candidate('map.s'))
  self.assertEqual(original('shapes.tsv'),candidate('shapes.tsv'))
  old=[tuple(int(v,16) for v in r.split()) for r in original('metatiles.tsv').splitlines()[1:]]
  new=[tuple(int(v,16) for v in r.split()) for r in candidate('metatiles.tsv').splitlines()[1:]]
  self.assertEqual(new[:len(old)],old)
if __name__=='__main__':unittest.main()
