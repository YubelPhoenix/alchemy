"""Use the prior native Save/Continue to check four new-wing wall contacts."""
import sys,json
from pathlib import Path
sys.path[:0]=['tools/ashfall_devkit/runner','tools/qa/collision']
from ashfall_runner import Run
out=Path(sys.argv[1]);kit=Path(sys.argv[2]);seed=Path(sys.argv[3]);out.mkdir(parents=True,exist_ok=True)
f2='SceneId_NorthroadSepulcherF2'
flags={'0xba8':1,'0xba9':1,'0xbaa':1,'0xbab':0,'0xbac':0,'0xbad':0,'0xea0':1}
steps=[]
for name,x,z,key in [('north',888,72,'UP'),('south',888,328,'DOWN'),('east',984,200,'RIGHT'),('west',776,216,'LEFT')]:
    steps += [{'walk_to':[x,z],'expect_scene':f2,'map':'fab_sepulcher_f2','tol':3,'budget':500},{'press':key,'hold':0.7,'wait':0.3},{'expect':{'scene':f2,'near':[x,z,10],'flags':flags}},{'shot':name+'-contact'}]
sc={'name':'R622 new wing wall contacts','start':{'mode':'existing-save','scene':f2,'boot_inputs':['START','START']+['A']*20},'steps':steps}
(out/'scenario.json').write_text(json.dumps(sc,indent=2)+'\n')
r=Run(sc,'out/tbs-en/tbs-en.gba','out/tbs-en/tbs-en.elf','/tmp',out,seed,'headless',host=str(kit/'mgba-headless/mgba_host'))
ok=r.go();print(ok,r.rep.get('error'),r.rep.get('last_completed'),flush=True);raise SystemExit(not ok)
