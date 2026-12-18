import sys,struct,json
from pathlib import Path
sys.path.insert(0,'/mnt/data/ashfall-r563/tools/ashfall_devkit/runner')
from headless.headless_driver import HeadlessSession
root=Path('/mnt/data/ashfall-r563'); out=Path('/mnt/data/r568-native');out.mkdir(exist_ok=True)
rom=root/'out/tbs-en/tbs-en.gba';host='/mnt/data/ashfall-recovery/build-kit/mgba-headless/mgba_host'
sb=0x02000240
with HeadlessSession(rom,out/'session',host=host) as s:
 def scene(): return int.from_bytes(s.gdb().read(sb+448,2),'little')
 def shot(n): s.shot(out/(n+'.png'));print(n,s.frames,scene(),flush=True)
 s.run(198)
 for i,k in enumerate(['START','START']+['A']*30):
  s.press(k,.65,.18)
  if scene()==0x139:break
 shot('arrival'); print('arrival inputs',i,flush=True)
 # Try START during opening, then confirm after prompt appears.
 s.run(35);s.press('START',.55,.1);shot('skip-prompt')
 s.press('A',.7,.12);shot('skip-confirm')
 for i in range(50):
  if scene()==8:break
  s.press('A',.65,.12)
 shot('bedroom');print('result',scene(),flush=True)
 (out/'report.json').write_text(json.dumps({'scene':scene(),'frames':s.frames,'timeline':s.timeline,'ordinary_inputs':True,'ok':scene()==8},indent=2))
