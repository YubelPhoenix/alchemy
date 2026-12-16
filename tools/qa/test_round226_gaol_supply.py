"""Round226 local extension scope, immutable old gates, graph and Eventforge contract."""
from pathlib import Path
import subprocess,sys,json,re
ROOT=Path(__file__).resolve().parents[2]
BASE='d6d891e608'
sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/map_factory'),str(ROOT/'tools/ashfall_devkit/quest'),str(ROOT/'tools/ashfall_devkit/scene')]
import mapfab,solve,eventforge
from gaol_masonry_gaps import PATCH as MASONRY_232
P='games/tbs/src/map/fab_gaol_service_lower/map.txt'
SCENE='games/tbs/src/scene/gaol.c'
INC='games/tbs/src/scene/gaol_service_lower.inc'
FLAG='games/tbs/include/flags.h'
PO='games/tbs/text/en.po'
def old(p):return subprocess.check_output(['git','show',BASE+':'+p],cwd=ROOT,text=True)
def current(p):return (ROOT/p).read_text()
def test_exact_scope():
 allowed={P,P.replace('map.txt','metatiles.tsv'),SCENE,INC,FLAG,PO,
          'games/tbs/src/field/maps.c','games/tbs/src/system/resource/directory.s',
          *(P.replace('map.txt',n) for n in ('map.s','palette.png','tiles_a.png'))}
 assert set(subprocess.check_output(['git','diff','--name-only',BASE,'--','games'],cwd=ROOT,text=True).splitlines())==allowed
 assert current(SCENE).replace(' if(GAOL_IS(GaolServiceLower)&&GameFlag_Get(FLAG_GAOL_INFIRMARY_ESCORTED))GaolService_OpenSupplyWing();\n','')==old(SCENE)
 assert current(FLAG).replace('#define FLAG_GAOL_SUPPLY_CLAIMED 0xb9f\n','')==old(FLAG)
 assert current(PO).startswith(old(PO))
 assert current(P.replace('map.txt','metatiles.tsv')).startswith(old(P.replace('map.txt','metatiles.tsv')))
def test_preserved_map_and_solver():
 s=mapfab.Source.get('fab_gaol_service_lower');before=mapfab.viewer.grid(old(P))[1]
 oldwalk={(x,y) for y in range(s.H) for x in range(s.W) if before[y*128+x][1]==0}
 walk={(x,y) for y in range(s.H) for x in range(s.W) if s.cell(0,x,y)[1]==0}
 # Round227 intentionally corrected two desk halves previously passable.
 corrected={(13,4),(4,14)}
 assert oldwalk-corrected<=walk and oldwalk-walk==corrected and len(walk-oldwalk)==52
 for y in range(s.H):
  for x in range(s.W):
   if x>=14 or y<20 or (x,y) in oldwalk:
    for i,(ox,oy) in enumerate(s.offs):
     prior=before[(y+oy)*128+x+ox]
     if i==0 and (x,y) in corrected:assert s.cell(i,x,y)==(prior[0],255,prior[2])
     elif i==0 and (x,y) in {(7,9),(13,9),(8,19),(22,23),(21,24),(22,25)}:assert s.cell(i,x,y)[1:]==prior[1:]
     elif i==2 and (x,y) in {(7,9),(13,9),(8,19),(22,23),(21,24),(22,25)}:assert s.cell(i,x,y)==(0,0,0) and prior[0]==12
     elif i==2 and (x,y) in MASONRY_232:assert prior[0]==0 and s.cell(i,x,y)==(MASONRY_232[x,y],*prior[1:])
     else:assert s.cell(i,x,y)==prior
 for x in range(36,42):assert s.d['cells'][32*128+x]==before[32*128+x]
 plan={'start':['lower',18,30],'goal':['lower',11,27],'puzzles':[{'key':'weight','floor':'lower','at':[20,24],'opens':{'lower':[[22,14,2,1]]}},{'key':'force','floor':'lower','at':[13,7],'requires':['weight'],'opens':{'lower':[[6,12,2,1]]}},{'key':'escort','floor':'lower','at':[5,6],'requires':['force'],'opens':{'lower':[[6,21,2,1]]}}]}
 assert ('lower',11,27) not in solve.reach({'lower':walk},plan)
 assert solve.solve(plan,{'lower':walk})['order']==['weight','force','escort']
def test_event_and_reward():
 p=json.loads((ROOT/'tools/ashfall_devkit/scene/plans/round226-gaol-supply.json').read_text());assert not eventforge.check(p)
 generated=eventforge.to_c(p).replace('Event_ShowMessageAndWait(ACTOR_PARTY_LEADER, 0);','Event_ShowMessageAndWait(ACTOR_PARTY_LEADER | SPEAKER_WINDOW_BOTTOM_BAND, 0);')
 assert generated.strip() in current(INC)
 assert 'PartyInventory_Add(ITEM_VIAL)==-1' in current(INC) and 'else { GameFlag_Set(FLAG_GAOL_SUPPLY_CLAIMED)' in current(INC)
 tail=current(PO)[len(old(PO)):];assert list(map(int,re.findall(r'msgid "(\d+)"',tail)))==list(range(13368,13374))
 for m in re.findall(r'msgstr "([^\n]*)"',tail):assert max(map(len,m.removesuffix('{end_wait}').split(r'\n')))<=27
