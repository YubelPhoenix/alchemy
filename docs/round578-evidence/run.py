"""Ordinary input prologue replay; capture native weapon state and Vengeance frames."""
import sys,struct,json,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[2];sys.path[:0]=[str(root/'tools/ashfall_devkit/runner'),str(root/'tools/qa')]
from headless.headless_driver import HeadlessSession
from battle_motion_capture import symbols
out=Path('/mnt/data/r578-final-native');out.mkdir(exist_ok=True)
rom=root/'out/tbs-en/tbs-en.gba';host='/mnt/data/ashfall-recovery/build-kit/mgba-headless/mgba_host';sym=symbols(root/'out/tbs-en/tbs-en.elf');timeline=json.loads((root/'docs/round575-evidence/report.json').read_text())['timeline'];sb=sym['gSaveBlock'];report={}
with HeadlessSession(rom,out/'session',host=host) as s:
 g=s.gdb();s.replay_until(timeline,6715)
 def unit(u):
  addr=sb+0x2c0+0x14c*u
  return {'level':g.read(addr+15,1)[0], 'inventory':list(struct.unpack('<15H',g.read(addr+0xd8,30)))}
 def scene():return struct.unpack('<Hh',g.read(sb+448,4))
 report['battle']={'jenna':unit(5),'isaac':unit(0),'scene':scene()};s.frame(out/'equipped-battle.png');print(report['battle'],flush=True)
 captures=[];seen=set();was_vengeance=False
 for i in range(1200):
  # A at regular intervals; no memory writes or forced RNG.
  if i%4==0:s.hold(['A'],2);s.run(6)
  else:s.run(8)
  h=struct.unpack('<I',g.read(sym['gHeapSlots']+39*4,4))[0]
  if 0x02000000<=h<0x02040000 or 0x03000000<=h<0x03008000:
   a=struct.unpack('<I',g.read(h+0x7828,4))[0]
   if 0x02000000<=a<0x02040000 or 0x03000000<=a<0x03008000:
    kind,side,user,first,ran,n,variant=struct.unpack('<7i',g.read(a,28))
    if kind==424:
     if not was_vengeance:print('Vengeance native frame',s.frames,'variant',variant,flush=True)
     was_vengeance=True
     captures.append({'frame':s.frames,'variant':variant,'side':side,'user':user,'target':first})
     s.frame(out/f'vengeance-{s.frames:05d}.png')
    else:was_vengeance=False
  else:was_vengeance=False
  if scene()[0]==8:
   s.run(45);s.frame(out/'bedroom.png');break
 report['bedroom']={'jenna':unit(5),'isaac':unit(0),'scene':scene()};report['captures']=captures;report['frames']=s.frames;report['timeline']=s.timeline;report['rom_sha256']=hashlib.sha256(rom.read_bytes()).hexdigest()
 print(report['bedroom'],len(captures),flush=True)
 (out/'report.json').write_text(json.dumps(report,indent=2))
 assert report['battle']['jenna']['inventory'].count(0x21c)==1
 assert report['bedroom']['scene'][0]==8
 assert all((i&0x1ff)!=28 for who in ('jenna','isaac') for i in report['bedroom'][who]['inventory'])
 assert captures, 'No natural Vengeance proc captured'
