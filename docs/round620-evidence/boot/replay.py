import argparse,sys,json,struct,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[3];sys.path.insert(0,str(root/'tools/ashfall_devkit/runner'))
from headless.headless_driver import HeadlessSession
parser=argparse.ArgumentParser(description='R620 new-game-only prologue boot diagnostic; use a native R620 Dunrath F3 save (scene 307).')
for name in ('rom','host','out','save'):
 parser.add_argument(name,type=Path)
args=parser.parse_args();rom,host,out,save=args.rom.resolve(),str(args.host.resolve()),args.out.resolve(),args.save.resolve();out.mkdir(exist_ok=False)
r={'rom_sha256':hashlib.sha256(rom.read_bytes()).hexdigest(),'cases':{}}
for label,sv in [('blank',None),('saved-continue',save),('saved-new',save),('saved-cancel-new',save)]:
 with HeadlessSession(rom,out/label,save=sv,host=host) as s:
  g=s.gdb(); trace=[]
  def sc():return struct.unpack('<Hh',g.read(0x02000240+448,4))
  def snap(k):
   x={'frame':s.frames,'scene':sc(),'label':k};trace.append(x);print(label,x,flush=True)
   s.frame(out/f'{label}-{k}.png');return x['scene']
  for i in range(120):
   s.run(60);assert sc()[0] in (0,1),('idle started game',label,sc())
  snap('idle')
  if label=='blank':
   # blank cartridge has already reached name entry, no input at all.
   assert sc()[0] in (0,1)
   for i in range(4):
    s.press('A',.5); snap(f'a{i}')
    if sc()[0]==313:break
   assert sc()[0]==313
  else:
   for i in range(5):
    if sc()[0]==1:break
    s.press('START',1);snap(f'start{i}')
   assert sc()[0] in (0,1)
   s.run(120);snap('menu')
   if label!='saved-continue':
    s.press('LEFT',.3);snap('new-selected')
    s.press('A',.5);snap('name-entry')
    assert sc()[0] in (0,1)
    if label=='saved-cancel-new':
     s.hold(['B'],120);s.run(60);snap('cancelled');assert sc()[0] in (0,1)
     s.run(600);snap('after-cancel');assert sc()[0] in (0,1)
    else:
     for i in range(5):
      s.press('A',.5);snap(f'a{i}')
      if sc()[0]==313:break
     assert sc()[0]==313,sc()
   else:
    for i in range(10):
     s.press('A',.5);ss=snap(f'a{i}');assert ss[0]!=313
     if ss[0] not in (0,1):break
    assert sc()[0]==307,sc()
    s.run(180);snap('resumed-field');assert sc()[0]==307
  if label in ('blank','saved-new'):
   s.run(180);snap('prologue-field');assert sc()[0]==313
  r['cases'][label]={'trace':trace,'timeline':s.timeline,'save_sha256':hashlib.sha256(sv.read_bytes()).hexdigest() if sv else None}
  (out/'report.json').write_text(json.dumps(r,indent=2))
