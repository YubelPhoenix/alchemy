"""R632 ordinary-controller diagnostics on the R631 English ROM. No memory writes.
Usage: ASHFALL_MGBA_HOST=... ASHFALL_NM=... python replay.py meteor|psy|heal|defeat [output-dir]
The input prefix is recorded from the R631 fresh New Game replay; if the build changes,
re-earn and inspect the first Attack menu before reusing this frame-specific route.
"""
import sys,json,struct,hashlib,subprocess,os
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'tools/ashfall_devkit/runner')]
from headless.headless_driver import HeadlessSession
from PIL import Image,ImageDraw
T=json.load(open(R/'docs/round631-evidence/native-audio-trace.json'))['timeline'];rom=R/'out/tbs-en/tbs-en.gba';host=os.environ.get('ASHFALL_MGBA_HOST');out=Path(sys.argv[2] if len(sys.argv)>2 else '/tmp/ashfall-r632');out.mkdir(exist_ok=True)
nm=os.environ.get('ASHFALL_NM','arm-none-eabi-nm');sy={p[2]:int(p[0],16) for l in subprocess.check_output([str(nm),str(rom.with_suffix('.elf'))],text=True).splitlines() if len(p:=l.split())==3};sb=sy['gSaveBlock'];jenna=sb+0x2c0+0x14c*5
mode=sys.argv[1];d=out/('run-'+mode);d.mkdir(exist_ok=True);records=[];images=[];events=[]
with HeadlessSession(rom,d/'run',host=host) as s:
 g=s.gdb();last=None
 def ptr(n):return struct.unpack('<I',g.read(sy[n],4))[0]
 def valid(p):return 0x02000000<=p<0x02040000
 def scene():return struct.unpack('<Hh',g.read(sb+448,4))
 def sample():
  global last
  if scene()!=(510,428):return
  b=ptr('gBattleWork');e=ptr('gEnemyUnits')
  if not (valid(b) and valid(e)):return
  if struct.unpack('<I',g.read(b,4))[0]!=428:return
  j=struct.unpack('<4h',g.read(jenna+0x34,8));h=struct.unpack('<4h',g.read(e+0x34,8));f=g.read(b+0x47,1)[0];sp=struct.unpack('<iii',g.read(b+0x530,12));v=(j,h,f,sp)
  if v!=last:records.append(dict(frame=s.frames,jenna=list(j),shell=list(h),round_flags=f,spoils=list(sp)));last=v;print(mode,records[-1],flush=True)
 def snap(label):images.append((s.frames,label,s.frame()));events.append([s.frames,label])
 def key(k):s.press(k,.15,.1);sample()
 s.replay_until(T,4100);s._keys(0);s.run(12);sample();snap('member menu');template=s.frame().crop((180,140,237,154)).tobytes()
 def await_menu():
  for i in range(1200):
   if scene()!=(510,428):return False
   # Member menu always resets to Attack. Compare the rendered command label,
   # not native memory manipulation. Read only state between controller presses.
   if s.frame().crop((180,140,237,154)).tobytes()==template:return True
   s._keys(1 if i%4==0 else 0);s.run(5);sample()
  raise AssertionError(('menu timeout',s.frames,scene()))
 def choose(which):
  s._keys(0);s.run(6)
  if which=='defend':key('LEFT');key('A')
  elif which=='flare':key('RIGHT');key('A');snap('Flare menu');key('A');key('A')
  elif which=='heal':key('RIGHT');key('A');key('DOWN');key('DOWN');key('DOWN');snap('Aura menu');key('A');key('A')
  elif which=='meteor':key('RIGHT');key('RIGHT');key('RIGHT');key('A');snap('Meteor menu');key('A');key('A')
  else:key('A');key('A')
  s._keys(0);s.run(10);sample()
 plans={'defeat':['defend']*14,'meteor':['meteor']+['attack']*10,'psy':['flare']+['attack']*10,'heal':['defend']*4+['heal']+['attack']*10}
 for choice in plans[mode]:
  if not await_menu():break
  snap('choose '+choice);choose(choice)
 else:print('plan exhausted',flush=True)
 # Reach bedroom, sample the actual last combat state on every controller tick.
 for i in range(6000):
  if scene()==(8,20):break
  a=scene();s._keys(1 if i%5==0 and (a[0]>=500 or a==(313,7) or a==(313,8)) else 0);s.run(5);sample()
 else:raise AssertionError(('bedroom timeout',s.frames,scene()))
 snap('bedroom');s.sync_save();report={'mode':mode,'rom_sha256':hashlib.sha256(rom.read_bytes()).hexdigest(),'final_scene':scene(),'final_frame':s.frames,'trace':records,'events':events,'timeline':s.timeline,'ordinary_inputs':True,'flash_hash':hashlib.sha256((s.work/'qa.sav').read_bytes()).hexdigest(),'bedroom_save_hash':hashlib.sha256(g.read(sb,0xd20)).hexdigest()};(d/'report.json').write_text(json.dumps(report,indent=2));print('FINAL',mode,scene(),flush=True)
 im=Image.new('RGB',(960,180*((len(images)+3)//4)),'#222222');draw=ImageDraw.Draw(im)
 for i,(f,l,m) in enumerate(images):x=i%4*240;y=i//4*180;im.paste(m,(x,y));draw.text((x+4,y+162),f'{f} {l}',fill='white')
 im.save(d/'review.png')
