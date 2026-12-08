"""Expanded vault retains existing three-layer cells, all routes and rewards."""
from pathlib import Path
import subprocess,sys,json
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/map_factory'),str(ROOT/'tools/qa/collision')]
import mapfab,core,sim
from test_pass457_xian_aftercare import entries,validate
PARENT='4b73097b48'
def prior(path):return subprocess.check_output(['git','show',PARENT+':'+path],cwd=ROOT,text=True)
def test_expansion_preserves_old_map_and_routes():
 p='games/tbs/src/map/map_editor_ossuaryvault/map.txt';old=mapfab.viewer.grid(prior(p))[1];s=mapfab.Source.get('map_editor_ossuaryvault');assert (s.W,s.H)==(34,20)
 offsets=[(0,0),(24,0),(0,20)]
 # The old outer padding can change; all active floor and event cells are preserved.
 for y in range(20):
  for x in range(21):
   for li,(ox,oy) in enumerate(offsets):assert s.cell(li,x,y)==old[(oy+y)*128+ox+x]
 old_walk={(x,y) for y in range(20) for x in range(24) if old[y*128+x][1]==0}
 walk={(x,y) for y in range(20) for x in range(34) if s.cell(0,x,y)[1]==0};assert len(old_walk)==183 and len(walk)==290 and old_walk<=walk
 seen,_=sim.reach(core.Map(ROOT,'Field_EditorOssuaryVault'),[(6,18)]);assert len(seen)==297 and walk<=seen
 assert {(21,11),(22,12),(26,6),(30,15)}<=seen and (26,5) not in seen
 assert s.cell(0,26,5)[1:]==(55,2)
 assert s.d['shapes'][2]==[0,2,0,0]
 assert not mapfab.project().render(s.row)[1]
 old_special={(x,y):old[y*128+x] for y in range(20) for x in range(24) if old[y*128+x][1] not in (0,255)}
 assert all(s.cell(0,*xy)==v for xy,v in old_special.items())
 assert {(x,y) for y in range(20) for x in range(34) if s.cell(0,x,y)[1] not in (0,255)}==set(old_special)|{(26,5)}
def test_environmental_inspection_only():
 p='games/tbs/src/scene/gaol.c';old=prior(p);new=subprocess.check_output(['git','show','5754eec2e5dd6007d027f24fc514a4a691a239aa:'+p],cwd=ROOT,text=True);fn='static void OssuaryNamelessCrypt(void) {\n Event_Start(); FieldMessage_Show(MsgWeyardOssuaryNamelessCrypt,1); Event_End();\n}\n';trigger='\n {EXAMINE_TRIGGER(EXAMINE_SILENT),55,CONDITION_ALWAYS,EVENT(OssuaryNamelessCrypt)},';assert fn in new and trigger in new and new.replace(fn,'').replace(trigger,'')==old
 p='games/tbs/text/en.po';old=entries(prior(p));new=entries(subprocess.check_output(['git','show','5754eec2e5dd6007d027f24fc514a4a691a239aa:'+p],cwd=ROOT,text=True));ledger=json.loads((ROOT/'docs/ashfall-pass457-vanilla-revisions.json').read_text());row=next(r for r in ledger['replacements'] if r['id']=='05414');assert old['05414']==(row['context'],row['original']);assert new['05414']==(row['context'],row['revised'].replace('\n',r'\n'));validate('05414',old['05414'][1],new['05414'][1]);assert set(new)-set(old)=={'12959'}
