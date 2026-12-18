"""Blackmere depot's existing investigation and expanded storage lane."""
from collections import deque
from pathlib import Path
import sys, hashlib, json, subprocess
from test_pass457_xian_aftercare import entries, validate
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab

def test_connected_stock_bay():
 s=mapfab.Source.get('map_editor_blackmeredepot');assert (s.W,s.H,s.offs)==(26,17,[(0,0),(26,0),(0,17)])
 q=deque([(9,15)]);seen=set(q);npc=(11,9)
 while q:
  x,y=q.popleft()
  for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]:
   a,b=x+dx,y+dy
   if 0<=a<s.W and 0<=b<s.H and (a,b) not in seen and (a,b)!=npc and s.cell(0,a,b)[1]==0:seen.add((a,b));q.append((a,b))
 old_region=sorted(x for x in seen if x[0]<17)
 # Both original south exit cells, the unique ledger, and the clerk approach survive.
 assert len(old_region)==88
 assert len(seen)==128 and (21,9) in seen and (12,11) in seen and (11,10) in seen
 assert {(x,y) for y in range(s.H) for x in range(s.W) if s.cell(0,x,y)[1]==50}=={(12,10)}
 assert {(x,y) for y in range(s.H) for x in range(s.W) if s.cell(0,x,y)[1]==1}=={(9,16),(10,16)}
 assert all(s.cell(0,x,y)[1]==255 for x,y in [(17,4),(18,4),(19,4),(22,11),(21,12),(23,8)])
 # The old room's walkable footprint is identical, not merely the same count.
 assert hashlib.sha256(json.dumps(old_region,separators=(',',':')).encode()).hexdigest()=='17e5f8e0cfd21088f4b16a805784b610cd80909c70ac036b1da91367478c90ad'

def test_karagol_original_dialogue():
 p='games/tbs/text/en.po';old=entries(subprocess.check_output(['git','show','09c1b067e4:'+p],cwd=ROOT,text=True));new=entries((ROOT/p).read_text());m=json.loads((ROOT/'docs/ashfall-pass457-vanilla-revisions.json').read_text());rows={r['id']:r for r in m['replacements']}
 for i in ('07590','07603'):
  row=rows[i];assert old[i]==(row['context'],row['original'])
  expected=row['revised'].replace('\n',r'\n')
  # R380 intentionally changed spoken contractions; preserve the historical manifest.
  if i=='07603': expected=expected.replace('they cannot row',"they can't row").replace('we cannot sail',"we can't sail")
  assert new[i]==(row['context'],expected);validate(i,old[i][1],new[i][1]);assert old[i]!=new[i]
