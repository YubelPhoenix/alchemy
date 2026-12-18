import sys,struct,json,hashlib
from pathlib import Path
root=Path('/mnt/data/ashfall-r563');sys.path[:0]=[str(root/'tools/ashfall_devkit/runner'),str(root/'tools/qa')]
from headless.headless_driver import HeadlessSession
from battle_motion_capture import Reader,symbols
out=Path('/mnt/data/r577-native');rom=root/'out/tbs-en/tbs-en.gba';host='/mnt/data/ashfall-recovery/build-kit/mgba-headless/mgba_host';sym=symbols(root/'out/tbs-en/tbs-en.elf');timeline=json.loads((root/'docs/round575-evidence/report.json').read_text())['timeline'];seen=set();samples=[]
with HeadlessSession(rom,out/'session',host=host) as s:
 g=s.gdb();r=Reader(g,sym);pos=0
 pos=s.replay_until(timeline,6100,pos)
 for f in range(6100,10001,8):
  pos=s.replay_until(timeline,f,pos)
  w=r.u32(sym['gBattleWork'])
  if not 0x02000000<=w<0x02040000:continue
  if r.u32(w)!=428:continue
  a=r.actor(w+116+8*44)
  if not a or a['anim']!=512:continue
  cam=r.u32(sym['gBattleCamera']); yaw=struct.unpack('<H',g.read(cam+0x36,2))[0] if 0x02000000<=cam<0x02040000 else None
  b=g.read(w+0x47,1)[0]; item={'native_frame':f,'round_flags':b,'yaw':yaw,**a};samples.append(item)
  key=(a['pose'],a['frame']%5 if a['frame'] is not None else -1, bool(b&128))
  if key not in seen:
   seen.add(key);s.frame(out/('pose-%s-direction-%s-final-%s.png'%key));print(item,flush=True)
 s.replay_until(timeline,10679,pos);s.frame(out/'finish.png');scene=struct.unpack('<Hh',g.read(sym['gSaveBlock']+448,4));print('finish',scene,flush=True)
 (out/'report.json').write_text(json.dumps({'scene':scene,'rom_sha256':hashlib.sha256(rom.read_bytes()).hexdigest(),'samples':samples,'ordinary_inputs':True,'ok':scene[0]==8},indent=2))
