import sys,struct,json,hashlib,subprocess
from pathlib import Path
R=Path('/mnt/data/r639-work/source'); out=Path('/tmp/r640/pace-final');out.mkdir(exist_ok=True)
sys.path.insert(0,str(R/'tools/ashfall_devkit/runner'))
from headless.headless_driver import HeadlessSession
host='/mnt/data/r639-work/kit/build-kit/mgba-headless/mgba_host'; rom=R/'out/tbs-en/tbs-en.gba'
T=json.loads((R/'docs/round638-evidence/replay.json').read_text())['timeline']; T=[x for x in T if x[0]<408]+[[408,0]]
sha=lambda b:hashlib.sha256(b).hexdigest()

scenes=[]; pages=[]; walk=False; wait=None; sky=None; hold_until=0; last_battle=-100; end=None; pos=0; oldscene=None
with HeadlessSession(rom,out/'run',host=host) as s:
 g=s.gdb()
 def sc():return struct.unpack('<Hh',g.read(0x02000240+448,4))
 def get_wait():
  p=struct.unpack('<I',g.read(0x03001e8c,4))[0]
  if not (0x02000000<=p<0x02040000):return None
  data=g.read(p+0x620,120)
  for i in range(3):
   off=i*40; w=struct.unpack_from('<I',data,off)[0]; index,count=struct.unpack_from('<HH',data,off+0x12)
   if 0x02000000<=w<0x02040000 and count>=900:return (w,index)
  return None
 def push(mask=1,hold=3):
  global hold_until
  s._keys(mask);hold_until=s.frames+hold
 while s.frames<16000:
  f=s.frames
  if hold_until and f>=hold_until:s._keys(0);hold_until=0
  if f<=408:
   while pos<len(T) and T[pos][0]==f:s._keys(T[pos][1]);pos+=1
  if f%3==0 and f>=408:
   a=sc()
   if a!=oldscene:
    oldscene=a;scenes.append([f,*a]);print('scene',f,a,flush=True);wait=None;sky=None
   if a==(313,3) and not walk and not hold_until and g.read(0x0200b5e0+6,1)==b'\1':
    walk=True;push(128,160);print('walking',f,flush=True)
   if a[0]==313 and a[1] in (1,3,7,5,9) and not hold_until:
    dispcnt=struct.unpack('<H',g.read(0x04000000,2))[0]
    if a[1] in (5,9) and dispcnt&7==1 and dispcnt&0x200:
     key=sha(g.read(0x0600a000,1280))
     if sky is None or sky[0]!=key:
      sky=(key,f);pages.append(['sky',f]);print('sky page',f,flush=True);s.frame(out/f'page-{f:05d}.png')
     if f-sky[1]>=150:push();sky=None
    else:
     w=get_wait()
     if w:
      if not wait or wait[0]!=w:
       wait=(w,f); pages.append(['field',f,*a]); print('field page',f,a,flush=True);s.frame(out/f'page-{f:05d}.png')
      if f-wait[1]>=120:push();wait=None
     else:wait=None
   if a[0]==510 and not hold_until and f-last_battle>=30:push();last_battle=f
   if a==(8,20) and g.read(0x02000040+0x106,1)[0]&16 and struct.unpack('<h',g.read(0x02000240+0x1da,2))[0]==7 and end is None:
    end=f+180;print('bedroom',f,flush=True)
  s.run(1)
  if s.frames%300==0:s.frame().save(out/f'sample-{s.frames:05d}.png')
  if end and s.frames>=end:break
 s.sync_save(); s.frame().save(out/'final.png'); data=dict(base='ec422fb177a217d7f71738737355920b02c79b31',rom_sha256=sha(rom.read_bytes()),frames=s.frames,scenes=scenes,pages=pages,timeline=s.timeline,bedroom_reached=bool(end),save_hash=sha(g.read(0x02000240,0xd20)),flags_hash=sha(g.read(0x02000040,0x200)),flash_hash=sha((s.work/'qa.sav').read_bytes()))
 (out/'report.json').write_text(json.dumps(data,indent=2));print({k:v for k,v in data.items() if k!='timeline'},flush=True)

