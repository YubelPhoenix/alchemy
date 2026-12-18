"""Seeded native Move socket diagnostics; no natural progression claim."""
import argparse,json,sys
from pathlib import Path
sys.path[:0]=['tools/ashfall_devkit/runner','tools/qa/collision']
from ashfall_runner import Run
p=argparse.ArgumentParser(description=__doc__);p.add_argument('out',type=Path);p.add_argument('kit',type=Path);p.add_argument('seed',type=Path);p.add_argument('--mode',choices=['west-first','east-first','full','legacy'],default='west-first');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
f2='SceneId_NorthroadSepulcherF2'
flags=['0xbed','0xbee','0xbef'];old=['0xba8','0xba9','0xbaa','0xbab','0xbac','0xbad']
s={'mode':'diagnostic','scene':f2,'entrance':1,'xz':[792,232],'flags':['0x855','0x854','0x850','0x96f','0x89f','0x8e2','0xba0','0xba1','0xba2','0xba3','0xba4','0xba5','0xba6','0xba7','0xea0','0xea1','0xea4','0x9a7']+old[:3],'clear':flags+old[3:],'shortcut_l':'0x8c'}
if a.mode=='full':s['fill_inventory']='party'
if a.mode=='legacy':s['xz']=[824,232]
west=(824,'10',flags[0]);east=(952,'11',flags[1]);order=[east,west] if a.mode=='east-first' else [west,east]
positions={'10':[824,232],'11':[952,232]};values=dict.fromkeys(flags,0)
steps=[{'expect':{'scene':f2,'actor_xz':dict(positions),'flags':dict(values)}},{'remember_items':['0xbd']},{'shot':'initial'}]
def walk(x,z,avoid=True):
 return {'walk_to':[x,z],'expect_scene':f2,'map':'fab_sepulcher_f2','avoid':[p[:] for p in positions.values()] if avoid else [],'tol':3,'budget':300,'max_random_battles':2}
def expect():return {'expect':{'scene':f2,'actor_xz':{k:v[:] for k,v in positions.items()},'flags':dict(values),'item_delta':{'0xbd':values[flags[2]]}}}
def face(d):return {'press':d,'hold':0.15,'wait':0.35}
def talk(x,z):return [walk(x,z-24),face('DOWN'),{'press':'A','hold':0.12,'wait':1.2},{'expect':{'dialogue':'open'}},{'free':True,'shots':True,'reject_menu':True}]
def move(x,z,d):return [walk(x,z-32),face('DOWN'),{'expect':{'facing':16384}},{'press':'L','hold':0.15,'wait':1.8},{'press':d,'hold':1.3,'wait':3}]
def save():return [{'native_save':{'flags':flags+old}},{'reload':True},expect()]
if a.mode=='legacy':
 steps += [{'expect':{'near':[824,200,4]}},walk(824,168),expect(),{'shot':'escaped-old-position'}]
else:
 x,actor,flag=order[0];steps += talk(x,232)+[expect()]
 for i,(x,actor,flag) in enumerate(order):
  steps += move(x,232,'DOWN');positions[actor]=[x,248];values[flag]=1;steps += [expect(),{'shot':f'socket-{i+1}'}]
  if i==0:steps += talk(x,248)+[expect()]+save()+[{'shot':'partial-continued'},walk(888,168)]
 steps += talk(order[-1][0],248)
 if a.mode!='full':values[flags[2]]=1
 steps += [expect(),{'shot':'offering-result'},walk(888,168)]+talk(order[0][0],248)+[expect()]+save()+[{'shot':'completed-continued'}]
 # Both new actors remain clear of the main processional route.
 steps += [walk(888,168),walk(888,312),walk(888,168),walk(712,168),expect(),{'shot':'exit-wing'}]
sc={'name':f'R623 Sepulcher sockets {a.mode}','start':s,'steps':steps}
(a.out/'scenario.json').write_text(json.dumps(sc,indent=2)+'\n');r=Run(sc,'out/tbs-en/tbs-en.gba','out/tbs-en/tbs-en.elf','/tmp',a.out,a.seed,'headless',host=str(a.kit/'mgba-headless/mgba_host'));ok=r.go();print(ok,r.rep.get('error'),r.rep.get('last_completed'),flush=True);raise SystemExit(not ok)
