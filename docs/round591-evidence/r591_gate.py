import sys,json
from pathlib import Path
sys.path[:0]=['tools/ashfall_devkit/runner','tools/qa/collision']
from ashfall_runner import Run
root=Path('/mnt/data/r591-gate');root.mkdir(exist_ok=True)
world='SceneId_LowerWorld';fort='SceneId_NorthroadDunrathCitadelF1';sc=dict(name='R591 Dunrath lower-world reciprocal gate',start=dict(mode='diagnostic',scene=world,entrance=204,xz=[8492,4072],flags=['0xea0','0xea1','0xea4','0xb13']),steps=[{'expect':{'scene':world,'near':[8492,4072,8]}},{'shot':'outside'},{'press':'RIGHT','hold':0.55,'wait':1.4},{'expect':{'scene':fort,'near':[392,664,10]}},{'shot':'inside'},{'press':'DOWN','hold':0.35,'wait':1.4},{'expect':{'scene':world,'near':[8492,4072,12]}},{'shot':'returned'}]);(root/'scenario.json').write_text(json.dumps(sc,indent=2));r=Run(sc,'out/tbs-en/tbs-en.gba','out/tbs-en/tbs-en.elf','/tmp',root,Path('/mnt/data/Ashfall-Lower-World-Demo/Ashfall-Lower-World.sav'),'headless',host='/mnt/data/ashfall-recovery/build-kit/mgba-headless/mgba_host');print(r.go(),r.rep.get('error'),flush=True)
