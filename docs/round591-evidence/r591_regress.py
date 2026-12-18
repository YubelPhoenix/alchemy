import sys,json,struct
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor,as_completed
sys.path[:0]=['tools/ashfall_devkit/runner','tools/qa/collision']
from ashfall_runner import Run
import save_patch as sp
from lighting_clock_trace import TAG
BASE=Path('/mnt/data/Ashfall-Lower-World-Demo/Ashfall-Lower-World.sav');HOST='/mnt/data/ashfall-recovery/build-kit/mgba-headless/mgba_host';ROOT=Path('/mnt/data/r591-regress');ROOT.mkdir(exist_ok=True)
def run(n,p,clock):
 out=ROOT/n;out.mkdir(exist_ok=True);data=json.load(open(p));start=data['start'];start['flags']+=['0xea0','0xea1','0xea4'];sc=dict(name='R591 '+n,start=start,steps=[s['step'] for s in data['steps']]);(out/'scenario.json').write_text(json.dumps(sc,indent=2));sav=sp.Sav(BASE.read_bytes());buf=sav.buffer(0);struct.pack_into('<I',buf,sp.SAVEBLOCK_OFF+8,TAG|clock);sav.store(0,buf);seed=out/'seed.sav';seed.write_bytes(sav.d);r=Run(sc,'out/tbs-en/tbs-en.gba','out/tbs-en/tbs-en.elf','/tmp',out,seed,'headless',host=HOST);ok=r.go();return n,ok,r.rep.get('error'),r.rep.get('last_completed'),len(sc['steps'])
if __name__=='__main__':
 tests=[('day','docs/round498-evidence/day-report.json',20000),('connected','docs/round498-evidence/connected-report.json',72000),('record','docs/round545-evidence/legacy-report.json',72000),('move','docs/round545-evidence/puzzle4-report.json',72000)]
 with ProcessPoolExecutor(max_workers=4) as pool:
  for f in as_completed([pool.submit(run,*t) for t in tests]):
   try:print(f.result(),flush=True)
   except Exception as e:print(repr(e),flush=True)
