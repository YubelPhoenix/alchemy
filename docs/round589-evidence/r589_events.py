import sys,json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor,as_completed
sys.path[:0]=['/tmp','tools/ashfall_devkit/runner','tools/qa/collision'];import r587_doors_final as d
from ashfall_runner import Run
root=Path('/mnt/data/r589-events');root.mkdir(exist_ok=True)
d.ROM=Path('out/tbs-en/tbs-en.gba');d.ELF=Path('out/tbs-en/tbs-en.elf');d.OUT=root
plans=[]
for n in ('never','decline-retry','full-decline'):
 data=json.load(open(f'docs/round244-evidence/{n}.json'));start=data['start'];start['flags']+=['0xea0','0xea1','0xea4','0xb13']; plans.append(dict(name='Jezera-'+n,start=start,steps=[s['step'] for s in data['steps']]))
(root/'plans.json').write_text(json.dumps(plans,indent=2))
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=3) as pool:
  for f in as_completed([pool.submit(d.run,p) for p in plans]):
   try:print(f.result(),flush=True)
   except Exception as e: print(repr(e),flush=True)
