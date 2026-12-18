"""R633 diagnostics. Usage: replay.py FRAME control|cancel|back|yes. Exact R633 ROM only; set ASHFALL_MGBA_HOST and ASHFALL_NM. See summary.json for frame targets. No memory writes."""
import sys, json, struct, hashlib, subprocess, os
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'tools/ashfall_devkit/runner'))
from headless.headless_driver import HeadlessSession
from PIL import Image,ImageDraw
T=json.load(open(R/'docs/round631-evidence/native-audio-trace.json'))['timeline'];rom=R/'out/tbs-en/tbs-en.gba';host=os.environ.get('ASHFALL_MGBA_HOST');nm=os.environ.get('ASHFALL_NM','arm-none-eabi-nm')
sy={p[2]:int(p[0],16) for l in subprocess.check_output([nm,str(rom.with_suffix('.elf'))],text=True).splitlines() if len(p:=l.split())==3};sb=sy['gSaveBlock'];target=int(sys.argv[1]);mode=sys.argv[2];out=Path(os.environ.get('ASHFALL_R633_OUT','/tmp/ashfall-r633'))/f'{target}-{mode}';out.mkdir(parents=True,exist_ok=True)
def sha(b):return hashlib.sha256(b).hexdigest()
def finish(s, g):
 def sc():return struct.unpack('<Hh',g.read(sb+448,4))
 seen=[]
 for i in range(2200):
  a=sc()
  if not seen or a!=tuple(seen[-1][1:]):seen.append([s.frames,*a]);print('scene',seen[-1],flush=True)
  if a==(8,20):break
  s._keys(1 if i%5==0 and (a[0]>=500 or (a[0]==313 and a[1] in (1,7,8))) else 0);s.run(5)
 else:raise AssertionError(('bedroom destination timeout',sc(),s.frames))
 # Destination is written while the title still runs. Wait for the actual
 # bedroom initialization (FLAG_VALE_STORM set, map 7 loaded) with no input.
 s._keys(0)
 for i in range(1200):
  flags=g.read(sy['gGameFlagBytes']+0x106,1)[0]
  if sc()==(8,20) and flags&16 and struct.unpack('<h',g.read(sb+0x1da,2))[0]==7:break
  s.run(1)
 else:raise AssertionError(('actual bedroom init timeout',sc(),s.frames))
 init_frame=s.frames
 s.run(30)
 data={name:g.read(addr,length) for name,addr,length in [('save',sb,0xd20),('flags',sy['gGameFlagBytes'],0x200),('snapshots',0x02001000,0x3e1*4),('rng',sy['gRandomSeed'],4)]}
 for name,raw in data.items():(out/(name+'.bin')).write_bytes(raw)
 s.sync_save();s.frame().save(out/'bedroom.png');s.run(300);s.frame().save(out/'bedroom-later.png')
 return dict(final_scene=list(sc()),bedroom_init_frame=init_frame,sampled_frame=init_frame+30,scenes=seen,save_hash=sha(data['save']),flags_hash=sha(data['flags']),snapshot_hash=sha(data['snapshots']),flash_hash=sha((s.work/'qa.sav').read_bytes()),rng=struct.unpack('<I',data['rng'])[0])
# Independent fresh-game uninterrupted control images for comparison.
if mode=='control':
 with HeadlessSession(rom,out/'run',host=host) as s:
  g=s.gdb();s.replay_until(T,8700);s._keys(0);report=finish(s,g);(out/'report.json').write_text(json.dumps(report,indent=2));print(report,flush=True)
 sys.exit(0)
if mode in ('cancel','back'):
 with HeadlessSession(rom,out/'control',host=host) as s:
  pos=s.replay_until(T,target);s._keys(0);ref={}
  for i in range(25):
   s.run(1);ref[s.frames]=sha(s.frame().tobytes())
  # Reference continuation starts at the same target, from ordinary inputs.
with HeadlessSession(rom,out/'run',host=host) as s:
 g=s.gdb();pos=s.replay_until(T,target);s._keys(0);s.frame().save(out/'before.png');print('before',s.frames,struct.unpack('<Hh',g.read(sb+448,4)),flush=True)
 s._keys(8);s.run(3);s._keys(0);s.run(12);s.frame().save(out/'prompt.png');prompt=sha(s.frame().tobytes());s.run(45);assert sha(s.frame().tobytes())==prompt,'prompt moved while waiting'
 if mode=='yes':s._keys(32);s.run(2);s._keys(0);s.run(5);s.frame().save(out/'yes.png')
 s._keys(2 if mode=='back' else 1);s.run(2);s._keys(0);match=[];offset=None
 if mode in ('cancel','back'):
  # Static shots have duplicate frame hashes. Test all candidate offsets,
  # not just the first identical frame in the uninterrupted reference.
  candidates={}
  for i in range(45):
   s.run(1);h=sha(s.frame().tobytes());hits=[f for f,v in ref.items() if h==v]
   candidates={s.frames-f:candidates.get(s.frames-f,[])+[(s.frames,f)] for f in hits}
   if candidates:
    offset,match=max(candidates.items(),key=lambda kv:len(kv[1]))
    if len(match)>=8:break
  print('resume matches',match,flush=True);assert len(match)>=8, 'no eight consecutive identical continuation frames'
  s.frame().save(out/'resumed.png')
  # Reapply remaining recorded inputs shifted to the film's exact continuation frame.
  newT=[[f+offset,m] for f,m in T if f+offset>s.frames]
  end=T[-1][0]+offset;s.replay_until(newT,end);s._keys(0)
 report=finish(s,g);report.update(mode=mode,target=target,matched_frames=match,offset=offset,rom_sha256=sha(rom.read_bytes()),timeline=s.timeline)
 (out/'report.json').write_text(json.dumps(report,indent=2));print({k:v for k,v in report.items() if k!='timeline'},flush=True)
