import sys,json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor,as_completed
sys.path[:0]=['/tmp','tools/ashfall_devkit/runner','tools/qa/collision'];import r587_doors_final as d
d.ROM=Path('out/tbs-en/tbs-en.gba');d.ELF=Path('out/tbs-en/tbs-en.elf');d.OUT=Path('/mnt/data/r588-doors-all');d.OUT.mkdir(exist_ok=True)
if __name__=='__main__':
 plans=[p for p in d.mk() if p['name'].startswith('Eldermere')];(d.OUT/'plans.json').write_text(json.dumps(plans,indent=2));
 with ProcessPoolExecutor(max_workers=6) as pool:
  for f in as_completed([pool.submit(d.run,p) for p in plans]):print(f.result(),flush=True)
