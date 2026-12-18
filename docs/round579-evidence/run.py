"""Ordinary-input native prologue replay. Records shell and body separately.
No writes to emulator memory; all actions by controller.
"""
import hashlib,json,os,struct,sys
from pathlib import Path
from PIL import Image

root = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(root/'tools/ashfall_devkit/runner'), str(root/'tools/qa')]
from headless.headless_driver import HeadlessSession
from battle_motion_capture import Reader, symbols, in_ram

out = Path(os.environ.get('ASHFALL_BARRIER_EVIDENCE', '/mnt/data/r579-native'))
out.mkdir(parents=True, exist_ok=True)
rom = root/'out/tbs-en/tbs-en.gba'
host = os.environ.get('ASHFALL_MGBA_HOST','/mnt/data/ashfall-recovery/build-kit/mgba-headless/mgba_host')
sym = symbols(root/'out/tbs-en/tbs-en.elf')
timeline = json.loads((root/'docs/round575-evidence/report.json').read_text())['timeline']
report = {'rom_sha256':hashlib.sha256(rom.read_bytes()).hexdigest(), 'ordinary_inputs':True,'samples':[]}
with HeadlessSession(rom,out/'session',host=host) as s:
    s.replay_until(timeline,6715)
    g=s.gdb(); r=Reader(g,sym); sb=sym['gSaveBlock']
    seen=set(); last=None; last_frame=-1; moments=[]
    for i in range(3200):
        if i%16==0: s.hold(['A'],2); s.run(1)
        else: s.run(3)
        scene=struct.unpack('<Hh',g.read(sb+448,4))
        w=r.u32(sym['gBattleWork'])
        if in_ram(w,0x82c) and r.u32(w)==428:
            flags=g.read(w+0x47,1)[0]
            obj=w+116+8*44; a=r.actor(obj)
            if a:
                actor=r.u32(obj); spr=r.u32(actor+80); shell=None
                if in_ram(spr,56):
                    for p in struct.unpack('<4I',g.read(spr+40,16)):
                        if in_ram(p,24):
                            b=g.read(p,24)
                            if struct.unpack_from('<H',b)[0]==514:
                                shell={'frame':b[22],'base':b[23],'kind':b[4]};break
                if shell:
                    frame=shell['frame']; key=(frame,flags,a['pose']);
                    if key!=last:
                        row={'at':s.frames,'round_flags':flags,'shell':shell,'body':a,'spoils':struct.unpack('<iii',g.read(w+0x530,12))};report['samples'].append(row)
                        if frame not in seen or frame in range(3,12):
                            # Capture transitions at native resolution; no post-render drawing.
                            path=out/f'frame-{s.frames:05d}-shell-{frame:02d}.png'
                            s.frame(path); moments.append((s.frames,path.name,frame)); seen.add(frame)
                        if frame>=3 and frame<12:print('impact',s.frames,frame,flags,'pose',a['pose'],flush=True)
                    last=key
        if scene[0]==8:
            s.run(45);s.frame(out/'bedroom.png');break
    report['scene']=list(scene);report['frames']=s.frames;report['timeline']=s.timeline;report['seen_shell_frames']=sorted(seen);report['captures']=moments
    (out/'report.json').write_text(json.dumps(report,indent=2));print('seen',sorted(seen),'scene',scene,flush=True)
    assert scene[0]==8, 'opening did not finish'
    assert {0,3,6,9,12}.issubset(seen), seen
