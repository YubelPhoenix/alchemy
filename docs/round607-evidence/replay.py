"""Fresh cartridge controller-input replay, read-only actor, dust and shell probes."""
import hashlib,json,os,struct,sys
from pathlib import Path
root=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(root/'tools/ashfall_devkit/runner'),str(root/'tools/qa')]
from headless.headless_driver import HeadlessSession
from battle_motion_capture import Reader,symbols,in_ram
out=Path(os.environ.get('ASHFALL_INTRO_EVIDENCE','/mnt/data/r607-native'));out.mkdir(parents=True,exist_ok=True)
rom=Path(os.environ.get('ASHFALL_TEST_ROM',root/'out/tbs-en/tbs-en.gba'));elf=Path(os.environ.get('ASHFALL_TEST_ELF',root/'out/tbs-en/tbs-en.elf'));sym=symbols(elf)
host=os.environ.get('ASHFALL_MGBA_HOST','/mnt/data/ashfall-recovery/build-kit/mgba-headless/mgba_host')
timeline=json.load(open(root/'docs/round575-evidence/report.json'))['timeline']
report={'rom_sha256':hashlib.sha256(rom.read_bytes()).hexdigest(),'elf_sha256':hashlib.sha256(elf.read_bytes()).hexdigest(),'ordinary_inputs':True,'samples':[],'captures':[],'debris':[]}
with HeadlessSession(rom,out/'session',host=host) as s:
    s.replay_until(timeline,1800);s._keys(0)
    g=s.gdb();r=Reader(g,sym);sb=sym['gSaveBlock'];first=None;last=None;seen=set();rise=[];last_y=None;phase_seen=set();debris_waves=0;last_debris=False;after=os.environ.get('ASHFALL_BASELINE')!='1'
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
            flags=g.read(w+0x47,1)[0]
            # Native actor slots: temporary non-unit rocks, identified by their sprite animation ID.
            if 3 <= flags <= 8:
                base=r.u32(sym['gActors']); rocks=[]; dust=[]
                if in_ram(base,64*112):
                    actors=g.read(base,16*112)
                    for slot in range(16):
                        b=actors[slot*112:(slot+1)*112]
                        if not struct.unpack_from('<I',b)[0] or (b[0x54]&15)!=1:continue
                        spr=struct.unpack_from('<I',b,80)[0]
                        if not in_ram(spr,56):continue
                        layer=r.u32(spr+40)
                        if not in_ram(layer,24):continue
                        anim=struct.unpack('<H',g.read(layer,2))[0]
                        if anim not in (200,222):continue
                        entry={'slot':slot,'xyz':struct.unpack_from('<iii',b,8),'collision':b[0x59],'frozen':b[0x61],'color':g.read(layer+5,1)[0],'frame':g.read(layer+22,1)[0]}
                        (rocks if anim==200 else dust).append(entry)
                if rocks or dust:
                    if not last_debris:debris_waves+=1
                    report['debris'].append({'at':s.frames,'round':flags,'wave':debris_waves,'rocks':rocks,'dust':dust})
                    if debris_waves==1:capture(f'debris-{len(report["debris"])}')
                elif last_debris:
                    report['debris'].append({'at':s.frames,'round':flags,'wave':debris_waves,'rocks':[],'dust':[]})
                    if debris_waves==1:capture('debris-cleanup')
                last_debris=bool(rocks or dust)
            obj=w+116+8*44;a=r.actor(obj)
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
        if first is not None and sc==(313,2) and (s.frames-first)%24<3:capture('aftermath')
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
    print('debris waves',debris_waves,'samples',len(report['debris']),flush=True)
    assert debris_waves==6, debris_waves
    for n in range(1,7):
        wave=[a for a in report['debris'] if a['wave']==n]
        assert len(wave)>4 and not wave[-1]['rocks'] and not wave[-1]['dust'],n
        assert max(len(a['rocks']) for a in wave)==3,n
        assert all(not r['collision'] and r['frozen'] for a in wave for r in a['rocks']),n
        assert max(r['xyz'][1] for a in wave for r in a['rocks'])>=60*65536,n
        assert min(r['xyz'][1] for a in wave for r in a['rocks'])==0,n
        assert max(len(a['dust']) for a in wave)==3,n
        assert all(not d['collision'] and d['frozen'] and d['xyz'][1]==0 for a in wave for d in a['dust']),n
        assert any(not a['rocks'] and a['dust'] for a in wave),n
        assert len({len(a['rocks']) for a in wave})>=3,n
    active_rise=[a for a in rise if a['body']['y']>0]
    assert abs(active_rise[-1]['body']['y']-160)<0.001
    speeds=[(b['body']['y']-a['body']['y'])/(b['at']-a['at']) for a,b in zip(active_rise,active_rise[1:])]
    assert min(speeds)>0 and max(speeds)<4, speeds
    assert speeds[0]<speeds[-1],speeds
    print('dust: six waves, staggered rock cleanup; ascent speed',round(speeds[0],3),'to',round(speeds[-1],3),flush=True)

