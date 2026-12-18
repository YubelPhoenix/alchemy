"""Seeded Campaignforge replay: earn Sepulcher proof, then report it below Weyard."""
import argparse,json,sys
from pathlib import Path
sys.path[:0]=['tools/ashfall_devkit/runner','tools/qa/collision']
from ashfall_runner import Run
p=argparse.ArgumentParser(description=__doc__);p.add_argument('out',type=Path);p.add_argument('kit',type=Path);p.add_argument('--named',action='store_true');p.add_argument('--seed',type=Path);p.add_argument('--rom',default='out/tbs-en/tbs-en.gba');p.add_argument('--elf',default='out/tbs-en/tbs-en.elf');a=p.parse_args()
a.out.mkdir(parents=True,exist_ok=True)
r=json.loads(Path('docs/round549-evidence/rites-report.json').read_text());c=json.loads(Path('tools/ashfall_devkit/runner/scenarios/pass459/round261/court-to-family.json').read_text());way=json.loads(Path('docs/round621-evidence/world-route.json').read_text())['waypoints']
s=dict(r['start']);s['flags']=list(dict.fromkeys(s['flags']+['0xea0','0xea1','0xea4','0x9a7']+[f for f in c['start']['flags'] if int(f,16)<0xba8]));s['clear']=list(dict.fromkeys(s['clear']+['0xbb1','0xb9a','0xba3']));
if a.named:
    s['flags'].append('0xb9a');s['clear'].remove('0xb9a')
s['flags']=[f for f in s['flags'] if f not in s['clear']]
world='SceneId_LowerWorld';f1='SceneId_NorthroadSepulcherF1';cap='SceneId_NorthroadCaerVareth';court=cap+'In08'
def walk(x,z,scene,**kw):return {'walk_to':[x,z],'expect_scene':scene,'tol':4,'budget':240,**kw}
steps=[x['step'] for x in r['steps']]+[
walk(184,120,f1),walk(600,600,f1,map='fab_sepulcher_f1',avoid=[[632,440],[200,408]]),
{'until':{'scene':world},'press':'DOWN','hold':0.25,'wait':0.7,'max':12},
{'expect':{'scene':world,'near':[8476,4620,12],'flags':{'0xea0':1,'0xbac':1,'0xbad':1,'0xbb1':0}}},{'shot':'sepulcher-world-return'}]
steps += [walk(x,z,world,max_random_battles=3) for x,z in way]
steps += [{'shot':'capital-approach'},{'until':{'scene':cap},'press':'RIGHT','hold':0.15,'wait':0.7,'max':12},{'expect':{'scene':cap,'near':[88,584,12],'flags':{'0xbac':1,'0xbb1':0}}},{'shot':'capital-arrival'},walk(472,584,cap,map='fab_caer_vareth',avoid=[[216,568],[360,568],[424,568],[568,568]]),{'until':{'scene':court},'press':'UP','hold':0.15,'wait':0.7,'max':12},{'expect':{'scene':court,'flags':{'0xbac':1,'0xbb1':0}}},walk(120,108,court,map='fab_caer_vareth_in08',avoid=[[120,88]]),{'press':'UP','hold':0.06,'wait':0.3}]
# Court-to-family is originally seeded at the registrar. Append its actual interaction.
family_steps=c['steps'][1:]
# R587 moved the upper house door's approach to z=360. Do not follow R261's obsolete z=328 row.
lo=next(i for i,st in enumerate(family_steps) if st.get('shot')=='outside-court')+1
hi=next(i for i,st in enumerate(family_steps) if st.get('shot')=='family-home')
family_steps[lo:hi]=[walk(472,360,cap,map='Field_FabCaerVareth',avoid_behaviors=list(range(1,240)),avoid=[[216,568],[360,568],[424,568],[568,568],[424,344],[200,344],[296,344],[728,344]]),{'press':'UP','hold':0.55,'wait':1.4},{'expect':{'scene':cap+'In03','flags':{'0xbb1':1}}}]
steps += family_steps
steps += [{'native_save':{'flags':['0xea0','0xbac','0xbb1']}},{'reload':True},{'expect':{'scene':cap+'In03','flags':{'0xea0':1,'0xbac':1,'0xbb1':1}}},{'shot':'family-continued'}]
if a.named:
    for step in steps:
        f=step.get('expect',{}).get('flags',{})
        if '0xb9a' in f:f['0xb9a']=1
        if '0xbad' in f and '0xbb1' in f:f['0xbad']=1
else:
    for step in steps:
        f=step.get('expect',{}).get('flags',{})
        if '0xbad' in f and '0xbb1' in f:f['0xbad']=1
sc=dict(name='R621 connected lower-world royal proof '+('named' if a.named else 'sealed'),start=s,steps=steps)
(a.out/'scenario.json').write_text(json.dumps(sc,indent=2)+'\n')
r=Run(sc,a.rom,a.elf,'/tmp',a.out,a.seed or a.kit/'qa/pass247/original.sav','headless',host=str(a.kit/'mgba-headless/mgba_host'))
ok=r.go(); print(ok,r.rep.get('error'),r.rep.get('last_completed'),flush=True);raise SystemExit(not ok)
