"""Native diagnostic motion replay with read-only per-frame actor and turn data."""
import argparse, json, struct, hashlib, sys
from pathlib import Path
from ashfall_runner import Run
from battle_readback import read_battle_snapshot
from battle_motion_capture import Reader
from tactical_probe import menu, tap, select
import save_patch as sp
p=argparse.ArgumentParser(); p.add_argument('case',choices=('aja-xian','aja-first','heart','ash-gate','ash-vale','wraith')); p.add_argument('build',choices=('baseline','candidate')); p.add_argument('--rounds',type=int,default=4);p.add_argument('--root',type=Path,required=True);p.add_argument('--base-save',type=Path,required=True);a=p.parse_args()
root=a.root;out=root/f'{a.case}-{a.build}';out.mkdir(exist_ok=False)
repo=Path.cwd();scenarios=repo/'tools/ashfall_devkit/runner/scenarios'
paths={'heart':(scenarios/'pass392/heart-suhalla-entry.json',8,393,177),'aja-xian':(repo/'docs/round529-evidence/victory-scenario.json',9,420,191),'aja-first':(scenarios/'pass434/aja-native-entry.json',None,392,176),'ash-gate':(scenarios/'pass457/ash-gate-testimony-earned.json',None,387,8),'ash-vale':(scenarios/'pass459/round83/accept.json',None,386,100),'wraith':(scenarios/'pass457-wraith-actual-defeat.json',7,390,174)}
path,n,formation,enemy=paths[a.case];sc=json.loads(path.read_text());sc['steps']=sc['steps'][:n];sc['name']=f'R531 {a.case} {a.build} native motion'
if a.case=='wraith':sc['steps'][0]['expect'].pop('sequence_result',None)
if a.case=='ash-vale':sc['start']['xz']=[440,834]
if a.case=='aja-xian':sc['steps']=sc['steps'][:8]+[{'wait': 5}]
rom=(root/'baseline.gba' if a.build=='baseline' else repo/'out/tbs-en/tbs-en.gba').resolve();elf=(root/'baseline.elf' if a.build=='baseline' else repo/'out/tbs-en/tbs-en.elf').resolve()
# Defensive fixture only, not balance acceptance. Use same preboot cartridge per build.
sav=sp.Sav(a.base_save.read_bytes());buf=sav.buffer(0)
for i in range(4):
    u=sp.SAVEBLOCK_OFF+0x2c0+0x14c*i
    for off,val in ((0x1a,700),(0x3e,700),(0x10,1500),(0x34,1500),(0x14,0x4000),(0x38,1500)):
        struct.pack_into('<H',buf,u+off,val)
# Explicit four-member diagnostic roster; originals are initialized units.
from fixture_inventory import party_members, PARTY_OFFSET
for i in range(8): sp.flag_put(buf,i,i<4)
buf[sp.SAVEBLOCK_OFF+PARTY_OFFSET:sp.SAVEBLOCK_OFF+PARTY_OFFSET+8]=bytes([0,1,2,3,0,0,0,0])
assert party_members(buf)==(0,1,2,3)
sav.store(0,buf);fixture=out/'fixture.sav';fixture.write_bytes(sav.d)
r=Run(sc,rom,elf,'.',out,fixture,'headless');r.s=None
report={'case':a.case,'build':a.build,'ok':False,'fixture':'preboot defensive fixture; four records patched, live roster verified; ordinary button inputs only','rom_sha256':hashlib.sha256(rom.read_bytes()).hexdigest(),'elf_sha256':hashlib.sha256(elf.read_bytes()).hexdigest(),'rounds':[],'motion':[],'actions':[]}

def sample():
    g=r.g;w=struct.unpack('<I',g.read(r.sym['gBattleWork'],4))[0]
    if not 0x02000000<=w<0x02040000:return
    t=g.read(w+0x654,0x64);unit=t[0];ability=struct.unpack_from('<I',t,0x4c)[0]
    obj=motion.actor(w+116+8*44)
    if not obj:return
    f=r.s.frames; moving=abs(obj['x']-obj['ax'])>.1 or abs(obj['z']-obj['az'])>.1 or abs(obj['y'])>.1 or obj['pose'] in (2, 6, 7)
    if unit==128 and ability and (not report['actions'] or report['actions'][-1]['ability']!=ability or report['actions'][-1]['round']!=len(report['rounds'])):
        report['actions'].append({'frame':f,'ability':ability,'round':len(report['rounds'])})
    lead = unit == 128 and bool(ability) and bool(report['actions']) and 0 <= f - report['actions'][-1]['frame'] <= 25
    if lead or moving or (report['motion'] and report['motion'][-1]['native_frame']==f-1 and report['motion'][-1]['moving']):
        data={'native_frame':f,'round':len(report['rounds']),'ability':ability,'unit':unit,'targets':list(t[2:2+min(t[1],7)]),'moving':moving,**obj}; state=motion.state(); data['party']=state['party']; data['yaw']=state['yaw']
        report['motion'].append(data)
        # Every native frame during enemy motion; only sparse idle shots.
        if unit==128 or obj['pose'] in (2, 6, 7) or moving:r.s.frame(out/'frames'/f'{f:06d}.png')

def reach_party():
    for i in range(8000):
        phase=menu(reader)['phase']
        if phase=='party':r.s._keys(0);return
        if phase=='member':raise RuntimeError('overshot member menu')
        r.s._keys(1 if i%18==0 else 0);r.s.run(1)
    raise RuntimeError('party menu timeout')

try:
    from battle_controller import BattleReader
    (out/'frames').mkdir();r.make_save();r.start_session(r.save);r.boot()
    for i,step in enumerate(sc['steps']):r.step(i,step)
    reader=BattleReader(r.g,r.sym);motion=Reader(r.g,r.sym)
    # Record from the first command, not just after the final button hold.
    # The original run primitive remains the only source of game time.
    advance=r.s.run
    def capture_run(frames):
        for _ in range(frames):
            advance(1)
            sample()
        return r.s.frames
    r.s.run=capture_run
    live=read_battle_snapshot(r.g,r.sym);assert live['formation']==formation and [x['enemy_id'] for x in live['enemies']]==[enemy] and [x['unit'] for x in live['party']]==[0,1,2,3],live
    reach_party()
    for n in range(1,a.rounds+1):
        live=read_battle_snapshot(r.g,r.sym);report['rounds'].append({'number':n,'start':live,'commands':[]})
        r.s._keys(0);r.s.run(24)
        for attempt in range(3):
            tap(r.s,'A',.35)
            if menu(reader)['phase']=='member':break
        for i in range(12):
            m=menu(reader)
            if m['phase']!='member':break
            rec=select(r.s,reader,'defend',out,i+n*10);report['rounds'][-1]['commands'].append(rec)
        assert report['rounds'][-1]['commands']
        reach_party();report['rounds'][-1]['end']=read_battle_snapshot(r.g,r.sym);r.shot(f'round-{n}-end')
        (out/'motion.json').write_text(json.dumps(report,indent=2))
    report['ok']=True
except Exception as exc:
    report['error']=repr(exc)
    if r.s:r.shot('failure')
finally:
    if r.s:report['timeline']=r.s.timeline;report['frames']=r.s.frames;r.s.stop()
    (out/'motion.json').write_text(json.dumps(report,indent=2));r.write_report();print(json.dumps({k:report.get(k) for k in ('ok','error','case','build','frames')}))
