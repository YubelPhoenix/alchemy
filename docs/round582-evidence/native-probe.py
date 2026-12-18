"""Seeded Suhalla battle, controller-only inputs, per-frame sprite readback."""
import sys,struct,json,hashlib,os
from pathlib import Path
root=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(root/'tools/ashfall_devkit/runner'),str(root/'tools/qa')]
from ashfall_runner import Run
from battle_readback import read_battle_snapshot
from battle_controller import BattleReader
from tactical_probe import menu,tap,select
from battle_motion_capture import Reader
out=Path(sys.argv[2]);out.mkdir(exist_ok=True,parents=True)
fixture=Path(sys.argv[1])
sc=json.loads((root/'tools/ashfall_devkit/runner/scenarios/pass457/ash-gate-testimony-earned.json').read_text())
rom=root/'out/tbs-en/tbs-en.gba';elf=root/'out/tbs-en/tbs-en.elf'
r=Run(sc,rom,elf,'.',out,fixture,'headless',host=os.environ['ASHFALL_MGBA_HOST']);r.s=None
report={'fixture':'seeded defensive four-member roster; ordinary buttons, read-only actor memory','rom_sha256':hashlib.sha256(rom.read_bytes()).hexdigest(),'rounds':[],'captures':[],'ok':False}
try:
    r.make_save();r.start_session(r.save);r.boot()
    for i,step in enumerate(sc['steps']):r.step(i,step)
    reader=BattleReader(r.g,r.sym);motion=Reader(r.g,r.sym);g=r.g
    live=read_battle_snapshot(g,r.sym);print(live['formation'],live['enemies'],flush=True)
    assert live['formation']==387 and live['enemies'][0]['inventory'].get('28',live['enemies'][0]['inventory'].get(28))==1
    advance=r.s.run
    last=None;leap=False;land=False;done=False
    def sample():
        global last,leap,land,done
        w=motion.u32(r.sym['gBattleWork'])
        if not 0x02000000<=w<0x02040000:return
        a=motion.actor(w+116+8*44)
        if not a:return
        if a['anim']!=477:return
        if a['pose']==2 and a['base']==14 and a['frame']==15 and a['y']!=0:leap=True
        if leap and a['pose']==2 and a['base']==4 and a['y']==0:land=True
        if a['pose'] in (2,6,7) or (leap and not done):
            state=motion.state()
            row={'frame':r.s.frames,'actor':a,'yaw':state['yaw'],'party':state['party']}
            report['captures'].append(row)
            r.s.frame(out/f'frame-{r.s.frames:05d}.png')
            if leap and land and a['pose']==1 and abs(a['x']-a['ax'])<.1 and abs(a['z']-a['az'])<.1:
                done=True
    def capture_run(frames):
        for _ in range(frames):
            advance(1)
            if not done:sample()
        return r.s.frames
    def reach_party():
        for i in range(1200):
            phase=menu(reader)['phase']
            if phase=='party':r.s._keys(0);return
            if phase=='member':raise RuntimeError('overshot member menu')
            r.s._keys(1 if i%4==0 else 0);r.s.run(6)
        raise RuntimeError('party menu timeout')
    reach_party();r.s.run=capture_run
    for n in range(1,9):
        tap(r.s,'A',.35)
        for i in range(8):
            if menu(reader)['phase']!='member':break
            select(r.s,reader,'defend',out,i+n*10)
        reach_party();report['rounds'].append(n)
        print(n,'leap',leap,'land',land,'return',done,'frames',len(report['captures']),flush=True)
        if done:break
    report['ok']=leap and land and done
    assert report['ok'],'No complete native rear leap, strike and return observed'
except Exception as exc:
    report['error']=repr(exc);print(report['error'],flush=True)
finally:
    if r.s:
        report['timeline']=r.s.timeline;r.s.stop()
    (out/'leap-report.json').write_text(json.dumps(report,indent=2));r.write_report();print('OK',report['ok'],flush=True)
