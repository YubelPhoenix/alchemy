"""Verify packed Nexus map states against the exact prior source."""
from round_anchor import anchored
from pathlib import Path
import re, subprocess, sys
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/map_factory'),str(ROOT/'tools/dark_story')]
import mapfab as m
import statepack as sp
from verify_effective_catalogue import parse_catalogue
BASE='b534c358cf'
MAP='games/tbs/src/map/fab_rift_nexus/'
SCENE='games/tbs/src/scene/umbral_rift.c'
def old(path):
 return subprocess.check_output(['git','show',BASE+':'+path],cwd=ROOT,text=True)
@anchored('e383ae4694')  # exact historical grid superseded by Round210 bridge
def test_states_replay_and_preserve_every_physical_cell():
 s=m.Source.get('fab_rift_nexus');w,h=s.W,s.H
 before=m.viewer.grid(old(MAP+'map.txt'))[1]
 base=[[s.cell(li,x,y) for y in range(h) for x in range(w)] for li in range(3)]
 raw=s.d['cells'];spare={(x,0):raw[x] for x in range(80,84)}
 t=(ROOT/'games/tbs/src/scene/rift_nexus_strips.inc').read_text();strips=[]
 for side in ('West','East'):
  block=t.split('sNexus'+side+'Signal[] = {')[1].split('};')[0]
  strips.append([tuple(map(int,t)) for t in re.findall(r'\{(\d+), (\d+), (\d+), (\d+), (\d+)\}',block)])
 west,both=sp.replay(base,spare,strips,w,h);east,reverse=sp.replay(base,spare,strips[::-1],w,h)
 assert both==reverse
 for g,active in [(sp.grid_of(base,w,h),set()),(west,{(9,23),(19,6)}),(east,{(30,23),(21,6)}),(both,{(9,23),(19,6),(30,23),(21,6)})]:
  for x,y in [(9,23),(19,6),(30,23),(21,6)]:assert g[x,y]==(34 if (x,y) in active else 33,0,0)
  for (x,y),cell in g.items():assert cell[1:]==before[y*128+x][1:]
 assert all(a[1:]==b[1:] for a,b in zip(raw,before))
 assert sum(a!=b for a,b in zip(raw,before))==72
 for f in ('map.s','metatiles.tsv','shapes.tsv','blend.tsv'): assert (ROOT/(MAP+f)).read_text()==old(MAP+f)
@anchored('e383ae4694')  # round guard: checked at its own round
def test_existing_gate_and_save_flags_unchanged():
 t=(ROOT/SCENE).read_text();b=old(SCENE)
 a='static void UmbralRift_NexusGate(void) {';z='// Two inhabited-world fragments'
 assert t.split(a)[1].split(z)[0]==b.split(a)[1].split(z)[0]
 init=t.split('s32 UmbralRift_Initialize(void) {')[1].split('// Reaching the Memory Room')[0]
 for side in ('West','East'):
  assert f'if (GameFlag_Get(FLAG_RIFT_NEXUS_{side.upper()}))\n      UmbralRift_ApplyFracturedBridge(sNexus{side}Signal);' in init
 assert (ROOT/'games/tbs/include/flags.h').read_text()==old('games/tbs/include/flags.h')
@anchored('e383ae4694')  # round guard: checked at its own round
def test_archive_tactics_only_two_existing_records_changed():
 p='games/tbs/text/en.po';old_catalogue,_=parse_catalogue(old(p));new,_=parse_catalogue((ROOT/p).read_text())
 assert old_catalogue.keys()==new.keys()
 assert {i for i in new if new[i]!=old_catalogue[i]}=={12855,12856}
 for i in (12855,12856):assert new[i][1].startswith(old_catalogue[i][1].replace('{end_wait}','{page_break}'))
 assert 'wards away' in new[12855][1] and 'left to heal' in new[12856][1]
 assert (ROOT/'games/tbs/src/battle/battle/boss_ai.c').read_text()==old('games/tbs/src/battle/battle/boss_ai.c')
 assert (ROOT/'games/tbs/src/game/enemies.c').read_text()==old('games/tbs/src/game/enemies.c')
