"""Seeded but connected native Caer Vareth testimony route; no mid-route flag injection."""
import argparse
import gzip
import json
import sys
from pathlib import Path
sys.path[:0] = ['tools/ashfall_devkit/runner', 'tools/qa/collision']
from ashfall_runner import Run
p = argparse.ArgumentParser()
p.add_argument('case', choices=['named','sealed','unreported'])
p.add_argument('out', type=Path)
p.add_argument('kit', type=Path)
p.add_argument('seed', type=Path)
a = p.parse_args()
a.out.mkdir(parents=True, exist_ok=False)
cap = 'SceneId_NorthroadCaerVareth'
home = cap + 'In03'
court = cap + 'In08'
old = json.load(gzip.open('docs/round621-evidence/'+('named' if a.case=='named' else 'sealed')+'/scenario.json.gz','rt'))
base = json.load(open('tools/ashfall_devkit/runner/scenarios/pass459/round261/court-to-family.json'))
start = dict(base['start'])
start['flags'] = list(dict.fromkeys(start['flags']+['0xea0','0xea1','0xea4','0x9a7']))
start['clear'] += ['0xbf3','0xbf4']
if a.case=='named':
    start['flags'].append('0xb9a')
    start['clear'].remove('0xb9a')
    start['flags'].append('0xbad')
    start['clear'].remove('0xbad')
else:
    # R621 naturally acquires the reward independently of witness privacy.
    start['flags'].append('0xbad')
    start['clear'].remove('0xbad')
def walk(x,z,scene,mapname=None,avoid=None):
    d={'walk_to':[x,z],'expect_scene':scene,'tol':4,'budget':240}
    if mapname:
        d['map']=mapname
        d['avoid_behaviors']=list(range(1,240))
    if avoid: d['avoid']=avoid
    return d
def press(key,hold=.08,wait=.4):return {'press':key,'hold':hold,'wait':wait}
def expect(scene,flags,**kw):return {'expect':{'scene':scene,'flags':flags,**kw}}
def free():return {'free':True,'max':40,'reject_menu':True,'shots':True}
def until(scene,key):return {'until':{'scene':scene},'press':key,'hold':.15,'wait':.7,'max':16}
def save(scene,flags):return [{'native_save':{'flags':list(flags)}},{'reload':True},expect(scene,flags)]
def talk(direction,actor):return [press(direction),press('A',.12,1.5),{'expect':{'dialogue':'open','talk_actor':actor}}]
if a.case=='unreported':
    start['scene']=home
    start['xz']=[104,120]
    steps=talk('UP',8)+[{'shot':'pre-verdict'},free(),expect(home,{'0xbb1':0,'0xbf3':0,'0xbf4':0})]
else:
    steps=old['steps'][101:131]
    steps[-1]['expect']['flags'].update({'0xbf3':1,'0xbf4':0})
    steps += [{'shot':'invitation-complete'}]+save(home,{'0xbb1':1,'0xbf3':1,'0xbf4':0})+[{'shot':'empty-home'}]
    steps += [walk(104,104,home,'Field_FabCaerVarethIn03'),{'shot':'vacated-actor-position'},walk(136,200,home,'Field_FabCaerVarethIn03'),until(cap,'DOWN'),expect(cap,{'0xbf3':1,'0xbf4':0})]
    # Current upper-house threshold and staircase routing from R621/R587.
    steps += [walk(472,584,cap,'Field_FabCaerVareth',[[216,568],[360,568],[424,568],[568,568],[424,344],[200,344],[296,344],[728,344]]),until(court,'UP'),expect(court,{'0xbb1':1,'0xbf3':1,'0xbf4':0}),{'shot':'witness-arrival'}]
    steps += [walk(168,140,court,'Field_FabCaerVarethIn08',[[120,88],[168,120]])]+talk('UP',9)+[{'shot':'hearing'},free(),expect(court,{'0xbb1':1,'0xbf3':1,'0xbf4':1}),{'shot':'hearing-complete'}]+save(court,{'0xbb1':1,'0xbf3':1,'0xbf4':1})+[{'shot':'court-continued'}]
    steps += talk('UP',9)+[{'shot':'witness-repeat'},free(),expect(court,{'0xbf3':1,'0xbf4':1})]
    steps += [walk(120,108,court,'Field_FabCaerVarethIn08',[[120,88],[168,120]])]+talk('UP',8)+[{'shot':'registrar-after'},free(),expect(court,{'0xbb1':1,'0xbf3':1,'0xbf4':1})]
    steps += [walk(152,152,court,'Field_FabCaerVarethIn08',[[120,88],[168,120]]),until(cap,'DOWN'),expect(cap,{'0xbf3':1,'0xbf4':1})]
sc={'name':'R649 '+a.case,'start':start,'steps':steps}
(a.out/'scenario.json').write_text(json.dumps(sc,indent=2)+'\n')
r=Run(sc,'out/tbs-en/tbs-en.gba','out/tbs-en/tbs-en.elf','/tmp',a.out,a.seed,'headless',host=str(a.kit/'mgba-headless/mgba_host'))
ok=r.go();print(a.case,ok,r.rep.get('error'),r.rep.get('last_completed'),flush=True);raise SystemExit(not ok)
