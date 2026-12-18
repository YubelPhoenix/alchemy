import sys,json,os
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor,as_completed
sys.path[:0]=['/tmp','tools/ashfall_devkit/runner','tools/qa/collision']; import r587_doors_final as d
ROOT=Path('/mnt/data/r589-'+sys.argv[1]);ROOT.mkdir(exist_ok=True)
d.ROM=Path('out/tbs-en/tbs-en.gba');d.ELF=Path('out/tbs-en/tbs-en.elf');d.OUT=ROOT
SC='SceneId_NorthroadPortVeylan'; FLAGS=['0xea0','0xea1','0xea4','0xb13'];
def direct(name,x,z,expected):
 return dict(name=name,start=dict(mode='diagnostic',scene=SC,entrance=1,xz=[x,z],flags=FLAGS),steps=[{'expect':{'scene':SC,'near':[x,z,4]}},{'shot':'approach'},{'press':'UP','hold':0.55,'wait':1.4},{'shot':'after-up'},{'expect':{'scene':expected}}])
if __name__=='__main__':
 mode=sys.argv[1]
 if mode=='baseline':
  plans=[direct('inn-left-of-visible-door',296,216,'SceneId_NorthroadVeylanLodging'),direct('inn-visible-door',312,216,'SceneId_NorthroadVeylanLodging'),direct('storehouse-left-leaf',120,200,'SceneId_NorthroadVeylanStorehouse'),direct('storehouse-right-leaf',136,200,'SceneId_NorthroadVeylanStorehouse')]
 else:
  plans=[direct('inn-left-of-visible-door',296,216,SC),direct('inn-right-of-visible-door',328,216,SC),direct('storehouse-left-leaf',120,200,'SceneId_NorthroadVeylanStorehouse'),direct('storehouse-right-leaf',136,200,'SceneId_NorthroadVeylanStorehouse')]+[p for p in d.mk() if p['name'].startswith('Veylan')]
 (ROOT/'plans.json').write_text(json.dumps(plans,indent=2))
 with ProcessPoolExecutor(max_workers=5) as pool:
  for f in as_completed([pool.submit(d.run,p) for p in plans]):
   try:print(f.result(),flush=True)
   except Exception as e: print(repr(e),flush=True)
