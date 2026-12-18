import sys,json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
sys.path[:0]=['tools/ashfall_devkit/runner','tools/qa/collision']
from ashfall_runner import Run
root=Path('/mnt/data/r596-native')
flags=['0xea0','0xea1','0xea4','0xb13']
world='SceneId_LowerWorld'; plans=[]
for n,back,key,ent,dx,bx in [('HollowCrown',[9252,4580],'RIGHT',205,120,296),('Sepulcher',[8476,4620],'LEFT',206,184,328)]:
 f1='SceneId_Northroad'+n+'F1';f2='SceneId_Northroad'+n+'F2'
 plans.append(dict(name=n+'-gate',start=dict(mode='diagnostic',scene=world,entrance=ent,xz=back,flags=flags),steps=[{'shot':'outside'},{'press':key,'hold':0.55,'wait':1.4},{'expect':{'scene':f1,'near':[600,600,10]}},{'shot':'inside'},{'press':'DOWN','hold':0.4,'wait':1.4},{'expect':{'scene':world,'near':back+[12]}},{'shot':'returned'}]))
 for off in (0,16):
  plans.append(dict(name=f'{n}-door-{off}',start=dict(mode='diagnostic',scene=f1,entrance=2,xz=[dx+off,40],flags=flags+['0xba0','0xba1','0xba2','0xba3','0xba4','0xba5','0xba6','0xbb0','0xbb1','0xbb2','0xbb3','0xbb4','0xbb5','0xbb6']),steps=[{'shot':'approach'},{'press':'UP','hold':0.65,'wait':1.4},{'expect':{'scene':f2,'near':[bx,600,12]}},{'shot':'inside'},{'press':'DOWN','hold':0.65,'wait':1.4},{'expect':{'scene':f1,'near':[dx,40,12]}},{'shot':'returned'}]))
def run(p):
 out=root/p['name'];out.mkdir(exist_ok=True);(out/'scenario.json').write_text(json.dumps(p,indent=2));r=Run(p,'out/tbs-en/tbs-en.gba','out/tbs-en/tbs-en.elf','/tmp',out,Path('/mnt/data/ashfall-recovery/build-kit/qa/pass247/original.sav'),'headless',host='/mnt/data/ashfall-recovery/build-kit/mgba-headless/mgba_host');return p['name'],r.go(),r.rep.get('error')
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=4) as ex:
  for res in ex.map(run,plans):print(res,flush=True)
