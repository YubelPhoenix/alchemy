import sys,json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
sys.path[:0]=['tools/ashfall_devkit/runner','tools/qa/collision'];from ashfall_runner import Run
root=Path('/mnt/data/r588-offer');root.mkdir(exist_ok=True)
def run(branch):
 sc='SceneId_NorthroadEldermere';flags={f'0x{x:x}':0 for x in range(0xb96,0xb9b)};end=dict(flags);end['0xb96']=int(branch=='accept');actors={'10':[296,504,2],'11':[56,504,2],'13':[536,488,2]};steps=[{'expect':{'flags':flags,'actor_near':actors}},{'press':'LEFT','hold':0.11,'wait':0.4},{'press':'A','hold':0.15,'wait':1.2},{'expect':{'dialogue':'open'}},{'shot':'offer'},dict(free=True,max=30,wait=1.0,reject_menu=True,shots=True,**({'pre':'RIGHT'} if branch=='decline' else {})),{'expect':{'dialogue':'closed','flags':end,'actor_near':actors}},{'shot':'after'}]
 plan=dict(name='Initial Eldermere quest '+branch,start=dict(mode='diagnostic',scene=sc,entrance=1,xz=[80,504],flags=['0xea0','0xea1','0xea4','0xbe9'],clear=list(flags)),steps=steps);out=root/branch;out.mkdir(exist_ok=True);(out/'plan.json').write_text(json.dumps(plan,indent=2));r=Run(plan,'out/tbs-en/tbs-en.gba','out/tbs-en/tbs-en.elf','/tmp',out,'/mnt/data/Ashfall-Lower-World-Demo/Ashfall-Lower-World.sav','headless',host='/mnt/data/ashfall-recovery/build-kit/mgba-headless/mgba_host');ok=r.go();return branch,ok,r.rep.get('error')
if __name__=='__main__':
 with ProcessPoolExecutor(2) as p: print(list(p.map(run,['accept','decline'])),flush=True)
