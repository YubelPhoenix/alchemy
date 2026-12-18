import sys,struct,json
from pathlib import Path
root=Path('/mnt/data/ashfall-r563');sys.path[:0]=[str(root/'tools/ashfall_devkit/runner'),str(root/'tools/qa')]
from headless.headless_driver import HeadlessSession
from battle_motion_capture import Reader,symbols
out=Path('/mnt/data/r577-native');rom=root/'out/tbs-en/tbs-en.gba';host='/mnt/data/ashfall-recovery/build-kit/mgba-headless/mgba_host';sym=symbols(root/'out/tbs-en/tbs-en.elf');timeline=json.loads((root/'docs/round575-evidence/report.json').read_text())['timeline'];samples=[]
with HeadlessSession(rom,out/'sweep-session',host=host) as s:
 s.replay_until(timeline,6715);s._keys(0);g=s.gdb();r=Reader(g,sym);w=r.u32(sym['gBattleWork']);assert r.u32(w)==428
 cam=r.u32(sym['gBattleCamera']);view=r.u32(sym['gBattleBackgroundWork']);obj=w+116+8*44
 # Camera-only injected diagnostic, not natural play. Freeze camera easing and sweep every 22.5 degrees.
 for yaw in range(0,65536,4096):
  g.write(cam+0x36,struct.pack('<H',yaw),allow=True);g.write(view,struct.pack('<ii',yaw,0),allow=True);s.run(3)
  a=r.actor(obj);actor=r.u32(obj);spr=r.u32(actor+80);layer=r.u32(spr+40);kind=g.read(layer+4,1)[0];actual=struct.unpack('<H',g.read(cam+0x36,2))[0];row={'yaw':yaw,'actual_yaw':actual,'kind':kind,**a};samples.append(row);s.frame(out/f'sweep-{yaw:04x}.png');print(row,flush=True)
 (out/'sweep-report.json').write_text(json.dumps({'camera_only_injected':True,'samples':samples},indent=2))
