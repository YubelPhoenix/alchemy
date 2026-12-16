"""Fresh-cartridge normal-input native Aura diagnostics, no memory writes."""
import sys,struct,json,hashlib
from pathlib import Path
ROOT=Path('/mnt/data/ashfall-r563');sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/runner'))
from headless.headless_driver import HeadlessSession
out=Path('/mnt/data/r571-aura-native'); route=json.load(open('/mnt/data/r569-native/report.json')); host='/mnt/data/ashfall-recovery/build-kit/mgba-headless/mgba_host'; sb=0x02000240
jenna=sb+0x2c0+0x14c*5; rom=ROOT/'out/tbs-en/tbs-en.gba'
report={'rom_sha256':hashlib.sha256(rom.read_bytes()).hexdigest(),'cases':{}}
def state(s):
 g=s.gdb();raw=g.read(jenna+0x58,128);hpmax,ppmax,hp,pp=struct.unpack('<4h',g.read(jenna+0x34,8));return {'frame':s.frames,'scene':list(struct.unpack('<Hh',g.read(sb+448,4))),'hp_max':hpmax,'pp_max':ppmax,'hp':hp,'pp':pp,'psynergy':[struct.unpack_from('<H',raw,j*4)[0]&0x3fff for j in range(32) if struct.unpack_from('<H',raw,j*4)[0]]}
for name,steps,cost in [('Aura',3,7),('Healing-Aura',4,11),('Cool-Aura',5,16)]:
 with HeadlessSession(rom,out/('cast-'+name),host=host) as s:
  s.replay_until(route['timeline'],6887)
  for key in ['A','A','RIGHT','A']+(['RIGHT'] if steps==5 else ['DOWN']*steps):s.press(key,.15,.12)
  before=state(s);s.shot(out/(name+'-menu.png'));s.press('A',.15,.12);s.shot(out/(name+'-target.png'));s.press('A',.15,.12)
  trace=[]; best=None; bestframe=None
  for i in range(150):
   t=state(s); trace.append(t)
   if t['pp']==before['pp']-cost and t['hp']>before['hp'] and (best is None or t['hp']>best['hp']):
    best=t;s.shot(out/(name+'-healed.png'))
   if i in (8,16,24,32):s.shot(out/(name+f'-effect-{i}.png'))
   if i%7==6:s.press('A',.03,.04)
   else:s.run(4)
   if best and i>45:break
  print(name,before,best,flush=True)
  assert all(x in before['psynergy'] for x in (87,88,89)),before
  assert best is not None,(name,trace[-10:])
  # Continue through the automatic final summon, then confirm normal Jenna lacks the temporary abilities.
  for i in range(150):
   t=state(s)
   if t['scene'][0]==8:break
   s.press('A',.5,.12)
  after=state(s);assert after['scene'][0]==8,after;assert not set(after['psynergy'])&{87,88,89},after
  report['cases'][name]={'before':before,'healed':best,'after':after,'trace':trace,'timeline':s.timeline};print('bedroom',name,after,flush=True)
  (out/'casts.json').write_text(json.dumps(report,indent=2))
