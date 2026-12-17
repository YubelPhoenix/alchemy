import sys,json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor,as_completed
sys.path[:0]=['/tmp','tools/ashfall_devkit/runner','tools/qa/collision'];import r587_doors_final as d
sc='SceneId_NorthroadCaerVareth'; flags=['0xea0','0xea1','0xea4','0xb13']; mode=sys.argv[1];d.ROM=Path('out/tbs-en/tbs-en.gba');d.ELF=Path('out/tbs-en/tbs-en.elf');d.OUT=Path('/mnt/data/r590-'+mode);d.OUT.mkdir(exist_ok=True)
def direct(name,x,z):
 return dict(name=name,start=dict(mode='diagnostic',scene=sc,entrance=1,xz=[x,z],flags=flags),steps=[{'expect':{'scene':sc,'near':[x,z,4]}},{'shot':'approach'},{'press':'UP','hold':0.55,'wait':1.4},{'expect':{'scene':sc}},{'shot':'after-up'}])
plans=[direct('inn-upper-facade',104,472),direct('shop-upper-facade',248,488)]
for name,x,z in [('inn',104,472),('shop',248,488)]:
 plans.append(dict(name=name+'-gate-to-balcony',start=dict(mode='diagnostic',scene=sc,entrance=1,xz=[88,584],flags=flags),steps=[{'walk_to':[x,z],'map':'Field_FabCaerVareth','avoid_behaviors':list(range(1,240)),'tol':3,'budget':45,'expect_scene':sc},{'shot':'approach'},{'press':'UP','hold':0.55,'wait':1.4},{'expect':{'scene':sc}},{'shot':'after-up'}]))
if mode=='candidate':
 plans += [p for p in d.mk() if p['name'].startswith('Caer') and p['name'] not in ('CaerVarethIn01','CaerVarethIn02')]
 for n in ('CaerVarethIn01','CaerVarethIn02'):
  p=json.load(open(f'docs/round587-evidence/doors/{n}/scenario.json'));plans.append(p)
 for n in ('stair-1','stair-2','stair-3','square'):
  p=json.load(open(f'docs/round487-evidence/native/{n}/scenario.json'));p['name']=n;p['start']['flags']=p['start'].get('flags',[])+flags;plans.append(p)
 p=json.load(open('docs/round550-evidence/arcade-scenario.json'));p['name']='arcade';p['start']['flags']=p['start'].get('flags',[])+flags;plans.append(p)
(d.OUT/'plans.json').write_text(json.dumps(plans,indent=2))
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=5) as pool:
  for f in as_completed([pool.submit(d.run,p) for p in plans]):
   try:print(f.result(),flush=True)
   except Exception as e: print(repr(e),flush=True)
