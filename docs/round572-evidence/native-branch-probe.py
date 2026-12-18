"""Ordinary-input prologue skip branches and read-only state comparisons."""
import sys,struct,json,hashlib,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/runner'))
from headless.headless_driver import HeadlessSession
out=Path(os.environ.get('ASHFALL_R572_OUT','/mnt/data/r572-native'));out.mkdir(parents=True,exist_ok=True);host=os.environ.get('ASHFALL_MGBA_HOST');sb=0x02000240
rom=ROOT/'out/tbs-en/tbs-en.gba';route=json.load(open(ROOT/'docs/round569-evidence/forced-summon-input-trace.json'))
early=json.load(open(ROOT/'docs/round568-evidence/early-skip-input-trace.json'))
def state(s):return struct.unpack('<Hh',s.gdb().read(sb+448,4))
def capture(s,label):
 g=s.gdb();data={'save':g.read(sb,0xd20),'flags':g.read(sb-0x200,0x200),'snapshots':g.read(0x02001000,0x3e1*4),'rng':g.read(0x03001cb4,4)}
 for name,raw in data.items():(out/f'{label}-{name}.bin').write_bytes(raw)
 return {name:hashlib.sha256(raw).hexdigest() for name,raw in data.items()}
def advance_to(s,target,limit=4000):
 # Check at frame granularity at the actual transition; A presses to advance dialogue.
 for i in range(limit):
  if state(s)==target:return
  if i%45==0:s._keys(1)
  elif i%45==7:s._keys(0)
  s.run(1)
 raise AssertionError((target,state(s),s.frames))
report={'rom_sha256':hashlib.sha256(rom.read_bytes()).hexdigest(),'cases':{}}
for label in ['complete','field','party','member_cancel']:
 with HeadlessSession(rom,out/label,host=host) as s:
  if label=='complete':
   s.replay_until(route['timeline'],8904)
  elif label=='field':
   s.replay_until(early['timeline'],530)
  else:
   s.replay_until(route['timeline'],6887)
   s.press('A',.15,.12)
   if label=='member_cancel':s.press('A',.15,.12)
   s.press('START',.75,.12);s.shot(out/f'{label}-prompt.png')
   if label=='member_cancel':
    s.press('B',.4,.12);s.shot(out/'member-cancelled.png');assert state(s)==(510,428)
    s.press('START',.75,.12);s.shot(out/'member-reopened.png')
   s.press('LEFT',.15,.12);s.press('A',.15,.12)
  advance_to(s,(0,20));s.shot(out/f'{label}-title-transition.png');tframe=s.frames;title=capture(s,label+'-title')
  advance_to(s,(8,20));bframe=s.frames;bedroom=capture(s,label+'-bedroom');s.run(100);s.shot(out/f'{label}-bedroom.png');s.sync_save()
  report['cases'][label]={'title_frame':tframe,'bedroom_frame':bframe,'title_hashes':title,'bedroom_hashes':bedroom,'flash_hash':hashlib.sha256((s.work/'qa.sav').read_bytes()).hexdigest(),'timeline':s.timeline};print(label,tframe,bframe,title,flush=True)
  (out/'verification.json').write_text(json.dumps(report,indent=2))
for stage in ['title','bedroom']:
 for label in ['field','party','member_cancel']:
  d={}
  for name in ['save','flags','snapshots','rng']:
   a=(out/f'complete-{stage}-{name}.bin').read_bytes();b=(out/f'{label}-{stage}-{name}.bin').read_bytes();d[name]=[i for i,(x,y) in enumerate(zip(a,b)) if x!=y]
  print(stage,label,{k:len(v) for k,v in d.items()},'save offsets',d['save'][:50],flush=True);report.setdefault('differences',{})[stage+'-'+label]=d
(out/'verification.json').write_text(json.dumps(report,indent=2))

# All branches must restore the same persisted state and untouched blank cartridge.
for label in ['field','party','member_cancel']:
 for region in ['save','flags','snapshots']:
  assert not report['differences']['bedroom-'+label][region], (label,region)
assert all(c['flash_hash']==hashlib.sha256(b'\xff'*65536).hexdigest() for c in report['cases'].values())
