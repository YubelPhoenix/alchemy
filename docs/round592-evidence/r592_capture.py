import sys,json,struct,os,subprocess
from pathlib import Path
sys.path[:0]=['tools/ashfall_devkit/runner','tools/qa/collision']
from ashfall_runner import Run
import save_patch as sp
from lighting_clock_trace import TAG
name=sys.argv[1]; root=Path('/mnt/data/r592-'+name);root.mkdir(exist_ok=True)
build=Path('/mnt/data/r592-baseline-build') if name=='baseline' else Path('out/tbs-en'); rom=build/'tbs-en.gba';elf=build/'tbs-en.elf';host='/mnt/data/ashfall-recovery/build-kit/mgba-headless/mgba_host'
sav=sp.Sav(Path('/mnt/data/Ashfall-Lower-World-Demo/Ashfall-Lower-World.sav').read_bytes());buf=sav.buffer(0);struct.pack_into('<I',buf,sp.SAVEBLOCK_OFF+8,TAG|72000);sav.store(0,buf);seed=root/'seed.sav';seed.write_bytes(sav.d)
sc=json.load(open('docs/round591-evidence/candidate/scenario.json'));sc['name']='R592 Dunrath departure '+name;sc['steps']=sc['steps'][:9]+[{'wait':0.5}];(root/'scenario.json').write_text(json.dumps(sc,indent=2))
r=Run(sc,str(rom),str(elf),'/tmp',root,seed,'headless',host=host);ok=r.go();print('route',ok,r.rep.get('error'),flush=True)
if not ok:sys.exit(1)
route=json.load(open(root/'route.json'));first=route['boundaries'][4]['frame']-1;last=route['boundaries'][-1]['frame'];ids={'ACTOR_DUNRATH_PRISONER':10,'ACTOR_DUNRATH_WARDER':11,'ACTOR_PARTY_LEADER':0};(root/'actors.json').write_text(json.dumps(ids));
args=[sys.executable,'tools/ashfall_devkit/scene/eventforge.py','native','--plan','tools/ashfall_devkit/scene/plans/round498-dunrath-departure.json','--route',str(root/'route.json'),'--scenario',str(root/'scenario.json'),'--rom',str(rom),'--elf',str(elf),'--save',str(root/'diagnostic.sav'),'--actors',str(root/'actors.json'),'--out',str(root/'cinematic'),'--first',str(first),'--last',str(last),'--stride','1'];print(args,flush=True)
result=subprocess.run(args,env={**os.environ,'ASHFALL_MGBA_HOST':host},stdout=open(root/'review.log','w'),stderr=subprocess.STDOUT);(root/'review.exit').write_text(str(result.returncode));print('review exit',result.returncode,flush=True)
