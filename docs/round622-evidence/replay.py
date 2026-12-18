"""Seeded Campaignforge replay: new east burial wing before the original royal proof."""
import argparse,json,sys
from pathlib import Path
sys.path[:0]=['tools/ashfall_devkit/runner','tools/qa/collision']
from ashfall_runner import Run
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('out',type=Path);p.add_argument('kit',type=Path);p.add_argument('seed',type=Path)
a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
r=json.loads(Path('docs/round549-evidence/rites-report.json').read_text())
s=r['start'];s['flags']+=['0xea0','0xea1','0xea4','0x9a7']
f2='SceneId_NorthroadSepulcherF2'
flags={'0xba8':1,'0xba9':1,'0xbaa':1,'0xbab':0,'0xbac':0,'0xbad':0,'0xea0':1}
def walk(x,z):return {'walk_to':[x,z],'expect_scene':f2,'map':'fab_sepulcher_f2','avoid':[[13,9],[13,20],[16,20]],'tol':4,'budget':500,'max_random_battles':3}
extra=[walk(712,168),{'shot':'east-approach'},walk(776,168),{'shot':'east-threshold'},walk(888,168),{'shot':'royal-mosaic'},walk(888,72),{'shot':'north-burial-niche'},walk(888,312),{'shot':'south-burial-niche'},{'expect':{'scene':f2,'flags':flags}},{'native_save':{'flags':list(flags)}},{'reload':True},{'expect':{'scene':f2,'near':[888,312,8],'flags':flags}},{'shot':'east-continued'},walk(888,168),walk(712,168),walk(328,536),{'shot':'original-route-restored'}]
steps=[x['step'] for x in r['steps']];steps[21:21]=extra
sc={'name':'R622 eastern funerary wing and original rites','start':s,'steps':steps}
(a.out/'scenario.json').write_text(json.dumps(sc,indent=2)+'\n')
r=Run(sc,'out/tbs-en/tbs-en.gba','out/tbs-en/tbs-en.elf','/tmp',a.out,a.seed,'headless',host=str(a.kit/'mgba-headless/mgba_host'))
ok=r.go();print(ok,r.rep.get('error'),r.rep.get('last_completed'),flush=True);raise SystemExit(not ok)
