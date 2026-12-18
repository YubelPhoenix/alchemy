"""Seeded Campaignforge royal trial controls; not natural campaign balance."""
import argparse,json,sys
from pathlib import Path
sys.path[:0]=['tools/ashfall_devkit/runner','tools/qa/collision']
from ashfall_runner import Run
p=argparse.ArgumentParser(description=__doc__);p.add_argument('out',type=Path);p.add_argument('kit',type=Path);p.add_argument('seed',type=Path);p.add_argument('--mode',choices=['locked','decline','victory','legacy','escape','defeat'],default='victory');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
f2='SceneId_NorthroadSepulcherF2';old=['0xba8','0xba9','0xbaa','0xbab','0xbac','0xbad','0xbed','0xbee','0xbef']; pending='0xbf0';won='0xbf1';earned=old if a.mode!='locked' else old[:3];flags={k:int(k in earned) for k in old};flags.update({pending:0,won:0});s={'mode':'diagnostic','scene':f2,'entrance':3,'xz':[856,152] if a.mode!='legacy' else [856,120],'flags':['0x855','0x854','0x850','0x96f','0x89f','0x8e2','0xba0','0xba1','0xba2','0xba3','0xba4','0xba5','0xba6','0xba7','0xea0','0xea1','0xea4','0x9a7']+earned,'clear':[k for k in old if k not in earned]+[pending,won]}
if a.mode=='defeat':s['injure']={'hp':1,'pp':0,'gauge_hp':1,'gauge_pp':0};s['clear'] += ['0xea2','0xea3','0xe99']
def expect():return {'expect':{'scene':f2,'flags':dict(flags)}}
steps=[{'wait':1},expect(),{'shot':'approach'},{'expect':{'near':[856,152,4]}}]
if a.mode=='legacy':steps += [{'walk_to':[888,168],'expect_scene':f2,'map':'fab_sepulcher_f2','avoid':[[856,120]],'tol':4,'budget':300},{'shot':'legacy-cleared'},expect()]
else:
 steps += [{'walk_to':[856,144],'expect_scene':f2,'map':'fab_sepulcher_f2','avoid':[[856,120]],'tol':2,'budget':150},{'until':{'facing':49152},'press':'UP','hold':0.06,'wait':0.25,'max':6},{'press':'A','hold':0.12,'wait':1.4},{'expect':{'dialogue':'open'}},{'shot':'dialogue'}]
 if a.mode=='locked':steps += [{'free':{'max':12,'reject_menu':True}},expect(),{'shot':'locked'}]
 elif a.mode=='decline':steps += [{'press':'RIGHT','hold':0.12,'wait':0.4},{'shot':'decline-choice'},{'press':'A','hold':0.12,'wait':1.4},{'free':{'max':12,'reject_menu':True}},expect(),{'shot':'declined'}]
 else:
  steps += [{'until':{'scene':510,'entrance':429,'flags':{pending:1,won:0}},'press':'A','hold':0.12,'wait':0.8,'max':20,'shots':True},{'wait':5},{'battle_checkpoint':'royal-sentinel'},{'shot':'guardian'}]
  if a.mode=='escape':
   steps += [{'press':'A','hold':0.12,'wait':2},{'press':'RIGHT','hold':0.12,'wait':0.4},{'shot':'run-selected'},{'press':'A','hold':0.12,'wait':3},{'until':{'scene':f2,'flags':{pending:0,won:0},'sequence_result':999},'press':'A','hold':0.12,'wait':0.7,'max':40},expect(),{'shot':'escaped'}]
  elif a.mode=='defeat':
   steps += [{'fight':{'ending':'defeat','max_seconds':180,'settle':5}},{'expect':{'scene':'SceneId_LowerWorld','flags':dict(flags)}},{'shot':'defeat-recovered'}]
  else:
   steps += [{'fight':{'ending':'victory','max_seconds':300,'settle':5}}];flags[won]=1;steps += [expect(),{'shot':'victory-return'},{'native_save':{'flags':list(flags)}},{'reload':True},expect(),{'shot':'continued'}]
sc={'name':f'R624 royal trial {a.mode}','start':s,'steps':steps};(a.out/'scenario.json').write_text(json.dumps(sc,indent=2)+'\n');r=Run(sc,'out/tbs-en/tbs-en.gba','out/tbs-en/tbs-en.elf','/tmp',a.out,a.seed,'headless',host=str(a.kit/'mgba-headless/mgba_host'));ok=r.go();print(ok,r.rep.get('error'),r.rep.get('last_completed'),flush=True);raise SystemExit(not ok)
