import sys,json,os
from pathlib import Path
sys.path[:0]=['tools/ashfall_devkit/runner','tools/qa/collision'];from ashfall_runner import Run
root=Path('/mnt/data/r588-door-'+sys.argv[1]);root.mkdir(exist_ok=True)
base=Path('/mnt/data/Ashfall-Lower-World-Demo/Ashfall-Lower-World.sav');host='/mnt/data/ashfall-recovery/build-kit/mgba-headless/mgba_host';sc='SceneId_NorthroadEldermere';inside='SceneId_NorthroadEldermereIn05'
steps=[{'expect':{'scene':sc,'near':[408,472,4]}},{'shot':'visible-door'},{'press':'UP','hold':0.55,'wait':1.4},{'shot':'after-up'}]
if sys.argv[1]=='before':steps +=[{'expect':{'scene':sc}}]
else:steps +=[{'expect':{'scene':inside,'near':[136,216,10]}},{'press':'DOWN','hold':0.55,'wait':1.4},{'expect':{'scene':sc,'near':[408,472,10]}},{'shot':'returned'}]
plan=dict(name='Actual shop door art centered approach',start=dict(mode='diagnostic',scene=sc,entrance=1,xz=[408,472],flags=['0xea0','0xea1','0xea4','0xbe9']),steps=steps)
rom='/tmp/r587-eldermere.gba' if sys.argv[1]=='before' else 'out/tbs-en/tbs-en.gba';elf='/tmp/r587-eldermere.elf' if sys.argv[1]=='before' else 'out/tbs-en/tbs-en.elf';r=Run(plan,rom,elf,'/tmp',root,base,'headless',host=host);ok=r.go();print(ok,r.rep.get('error'),flush=True);(root/'plan.json').write_text(json.dumps(plan,indent=2))
