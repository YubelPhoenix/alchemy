"""Fresh cartridge controller-input replay, read-only actor and shell probes."""
import hashlib,json,os,struct,sys
from pathlib import Path
root=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(root/'tools/ashfall_devkit/runner'),str(root/'tools/qa')]
from headless.headless_driver import HeadlessSession
from battle_motion_capture import Reader,symbols,in_ram
out=Path(os.environ.get('ASHFALL_INTRO_EVIDENCE','/mnt/data/r601-native'));out.mkdir(parents=True,exist_ok=True)
rom=Path(os.environ.get('ASHFALL_TEST_ROM',root/'out/tbs-en/tbs-en.gba'));elf=Path(os.environ.get('ASHFALL_TEST_ELF',root/'out/tbs-en/tbs-en.elf'));sym=symbols(elf)
host=os.environ.get('ASHFALL_MGBA_HOST','/mnt/data/ashfall-recovery/build-kit/mgba-headless/mgba_host')
timeline=json.load(open(root/'docs/round575-evidence/report.json'))['timeline']
report={'rom_sha256':hashlib.sha256(rom.read_bytes()).hexdigest(),'elf_sha256':hashlib.sha256(elf.read_bytes()).hexdigest(),'ordinary_inputs':True,'samples':[],'captures':[]}
with HeadlessSession(rom,out/'session',host=host) as s:
    s.replay_until(timeline,1800);s._keys(0)
    g=s.gdb();r=Reader(g,sym);sb=sym['gSaveBlock'];first=None;last=None;seen=set();rise=[];last_y=None;phase_seen=set();after=os.environ.get('ASHFALL_BASELINE')!='1'
    def capture(label):
        name=f'{s.frames:05d}-{label}.png';s.frame(out/name);report['captures'].append(name)
    def scene():return struct.unpack('<Hh',g.read(sb+448,4))
    capture('exploration')
    for i in range(600):
        if scene()==(510,428):break
        s.run(6)
    assert scene()==(510,428),scene();report['battle_entry_frame']=s.frames;capture('entry')
    for i in range(4500):
        if i%16==0:s.hold(['A'],2);s.run(1)
        else:s.run(3)
        sc=scene();w=r.u32(sym['gBattleWork'])
        if sc==(510,428) and in_ram(w,0x82c) and r.u32(w)==428:
            flags=g.read(w+0x47,1)[0];obj=w+116+8*44;a=r.actor(obj)
            if a:
                actor=r.u32(obj);spr=r.u32(actor+80);shell=None
                if in_ram(spr,56):
                    for p in struct.unpack('<4I',g.read(spr+40,16)):
                        if in_ram(p,24):
                            b=g.read(p,24)
                            if struct.unpack_from('<H',b)[0]==514:shell={'frame':b[22],'base':b[23],'kind':b[4]};break
                if shell:
                    frame=shell['frame'];key=(frame,flags,a['pose']);row={'at':s.frames,'round_flags':flags,'shell':shell,'body':a,'spoils':struct.unpack('<iii',g.read(w+0x530,12)),'jenna':r.actor(w+116+44*g.read(w+0x2dc+5,1)[0]) if g.read(w+0x2dc+5,1)[0]<14 else None}
                    if key!=last:
                        report['samples'].append(row)
                        if frame not in seen or (flags&0x80 and frame in (9,10,11,12)):capture(f'shell-{frame}-round-{flags}')
                        seen.add(frame);last=key
                    # Capture the idle shell once at every round and use the
                    # full read-only trace to check persistent weakening.
                    if not flags&0x80 and frame in (0,1,2,13,14,15,16,17,18) and flags not in phase_seen and s.frames>3400:
                        capture(f'idle-round-{flags}');phase_seen.add(flags)
                    if flags&0x80 and a['y']!=last_y:
                        rise.append(row);last_y=a['y']
                        if len(rise)%5==1:capture(f'departure-{len(rise)}')
        if sc==(313,2) and first is None:first=s.frames;capture('aftermath-entry')
        if first is not None and sc==(313,2) and (s.frames-first)%120<3:capture('aftermath')
        if sc==(8,20):s.run(45);capture('bedroom');break
    report.update(scene=list(scene()),frames=s.frames,timeline=s.timeline,seen_shell_frames=sorted(seen),rise=rise,aftermath_entry_frame=first)
    s.sync_save();report['flash_sha256']=hashlib.sha256((s.work/'qa.sav').read_bytes()).hexdigest()
    (out/'report.json').write_text(json.dumps(report,indent=2));print('scene',scene(),'battle entry',report['battle_entry_frame'],'seen',sorted(seen),'rise max',max((a['body']['y'] for a in rise),default=0),'samples',len(report['samples']),flush=True)
    assert scene()==(8,20),scene()
    assert {0,3,6,9,12}.issubset(seen),seen
    if after:
        assert set(range(19)).issubset(seen),seen
        idle={n:sorted({a['shell']['frame'] for a in report['samples'] if a['round_flags']==n and a['shell']['frame'] in (0,1,2,13,14,15,16,17,18)}) for n in range(9)}
        print('per-round idle frames',idle,flush=True)
        for n in range(9):
            expected=set(range(0,3) if n<2 else range(13,16) if n<5 else range(16,19))
            assert set(idle[n])==expected,(n,idle[n],expected)
        assert all(a['body']['base'] not in (15,20) for a in report['samples'] if not a['round_flags']&0x80), 'premature eye closure'
        assert all(a['shell']['frame']!=12 for a in report['samples'] if not a['round_flags']&0x80), 'premature shell break'
    assert max(a['body']['y'] for a in rise)>=100
    assert all(not any(a['spoils']) for a in report['samples'])
