import sys,struct,json,hashlib
from pathlib import Path
root=Path('/mnt/data/ashfall-r563');sys.path.insert(0,str(root/'tools/ashfall_devkit/runner'))
from headless.headless_driver import HeadlessSession
out=Path('/mnt/data/r574-native');rom=root/'out/tbs-en/tbs-en.gba';host='/mnt/data/ashfall-recovery/build-kit/mgba-headless/mgba_host';sb=0x02000240
route=json.load(open(root/'docs/round569-evidence/forced-summon-input-trace.json'))
early=json.load(open(root/'docs/round568-evidence/early-skip-input-trace.json'))
report={'rom_sha256':hashlib.sha256(rom.read_bytes()).hexdigest(),'cases':{}}
for label in ['battle-start','field-skip']:
 with HeadlessSession(rom,out/label,host=host) as s:
  def scene():return struct.unpack('<Hh',s.gdb().read(sb+448,4))
  if label=='battle-start':
   s.replay_until(route['timeline'],6887);s.press('A',.15,.12);assert scene()==(510,428),scene();s.shot(out/'before-start.png');s.press('START',.75,.12);s.shot(out/'after-start.png');assert scene()==(510,428),scene()
  else:s.replay_until(early['timeline'],530)
  for i in range(260):
   if scene()==(8,20):break
   s.press('A',.6,.12)
  assert scene()==(8,20),scene()
  g=s.gdb();data={k:hashlib.sha256(g.read(addr,n)).hexdigest() for k,addr,n in [('save',sb,0xd20),('flags',sb-0x200,0x200),('snapshots',0x02001000,0x3e1*4)]};s.run(100);s.shot(out/(label+'-bedroom.png'));s.sync_save();report['cases'][label]={'scene':scene(),'frames':s.frames,'hashes':data,'flash':hashlib.sha256((s.work/'qa.sav').read_bytes()).hexdigest(),'timeline':s.timeline};print(label,report['cases'][label]['scene'],flush=True)
  (out/'report.json').write_text(json.dumps(report,indent=2))
