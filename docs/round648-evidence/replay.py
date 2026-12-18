"""R648 native seeded early win and independent Lalivero recognition branches."""
import argparse,copy,json,sys
from pathlib import Path
sys.path[:0]=['tools/ashfall_devkit/runner','tools/qa/collision']
from ashfall_runner import Run
p=argparse.ArgumentParser();p.add_argument('case');p.add_argument('out',type=Path);p.add_argument('kit',type=Path);p.add_argument('seed',type=Path);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
if a.case in ('mogall-win','mogall-legacy','mogall-defeat'):
    sc=json.loads(Path('tools/ashfall_devkit/runner/scenarios/pass459-mogall-kegare-staged-intro.json').read_text());sc['start']['clear']+=['0xbf2','0x96f','0x9a7'];sc['start']['clear']=[x for x in sc['start']['clear'] if x not in sc['start']['flags']]
    sc['steps']=sc['steps'][:8]
    if a.case=='mogall-legacy':
        sc['start']['clear'].remove('0xa21');sc['start']['flags'].append('0xa21');sc['steps']=sc['steps'][:7]+[{'expect':{'scene':'SceneId_MogallForestSign','dialogue':'closed','flags':{'0xa21':1,'0xbf2':0}}},{'shot':'legacy-skip'}]
    else:
        sc['steps']+=[{'until':{'scene':510,'entrance':422,'flags':{'0xa21':0,'0xbf2':0}},'press':'A','hold':0.12,'wait':0.8,'max':40,'shots':True},{'wait':3},{'shot':'battle'},{'fight':{'ending':'victory','max_seconds':300,'settle':5}},{'until':{'scene':'SceneId_MogallForestSign','flags':{'0xa21':1,'0xbf2':1},'dialogue':'closed'},'press':'A','hold':0.12,'wait':0.8,'max':35,'shots':True},{'shot':'victory'},{'native_save':{'flags':['0xa21','0xbf2']}},{'reload':True},{'expect':{'scene':'SceneId_MogallForestSign','flags':{'0xa21':1,'0xbf2':1},'dialogue':'closed'}},{'shot':'continued'}]
    if a.case=='mogall-defeat':
        sc['steps']=sc['steps'][:12];sc['steps'][11]['fight']['ending']='defeat';sc['steps'] += [{'expect':{'flags':{'0xa21':0,'0xbf2':0}}},{'shot':'defeat'}]
else:
    r=json.loads(Path('docs/round608-evidence/kegare-earned.json').read_text());sc={'start':copy.deepcopy(r['start']),'steps':[x['step'] for x in r['steps']]}
    sc['start']['clear'] += ['0xbf2']
    if a.case=='two-wins':sc['start']['clear'].remove('0xbf2');sc['start']['flags'].append('0xbf2')
    if a.case=='altin-only':sc['start']['flags'].remove('0xa21');sc['start']['clear'].append('0xa21')
    if a.case=='unseen':
        for f in ('0xa21','0xbde'):sc['start']['flags'].remove(f);sc['start']['clear'].append(f)
    if a.case=='forest-only':sc['start']['flags'].remove('0xbde');sc['start']['clear'].append('0xbde')
    if a.case=='retry':sc['start']['clear'].remove('0xa0f');sc['start']['flags'].append('0xa0f');sc['steps'][0]['expect']['flags']['0xa0f']=1;sc['steps'][3]['expect']['flags']['0xa0f']=1
    sc['steps'][0]['expect']['flags'].update({f:int(f in sc['start']['flags']) for f in ('0xa21','0xbf2','0xbde')})
sc['name']='R648 '+a.case;(a.out/'scenario.json').write_text(json.dumps(sc,indent=2)+'\n')
r=Run(sc,'out/tbs-en/tbs-en.gba','out/tbs-en/tbs-en.elf','/tmp',a.out,a.seed,'headless',host=str(a.kit/'mgba-headless/mgba_host'))
ok=r.go();print(a.case,ok,r.rep.get('error'),r.rep.get('last_completed'),flush=True);raise SystemExit(not ok)
