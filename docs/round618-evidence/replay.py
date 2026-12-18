#!/usr/bin/env python3
"""Seeded native lower-world lighting vs surface controls; no live writes."""
import json, struct, sys, hashlib
from pathlib import Path
sys.path.insert(0,'tools/ashfall_devkit/runner')
import save_patch as sp
from ashfall_runner import Run
from lighting_clock_trace import TAG, phase
kit, out, rom, elf = map(Path, sys.argv[1:5]); kind=sys.argv[5]; initial=int(sys.argv[6])
out.mkdir(parents=True,exist_ok=False)
sav=sp.Sav((kit/'qa/pass247/original.sav').read_bytes()); b=sav.buffer(0)
struct.pack_into('<I', b,sp.SAVEBLOCK_OFF+8,TAG|initial); sav.store(0,b)
seed=out/'seed.sav'; seed.write_bytes(sav.d)
sc=json.loads(Path('docs/round613-evidence/scenario.json').read_text()); sc['name']=f'R618 {kind} {initial}'; sc['steps']=[]
if kind=='surface':
    sc['start'].update(scene='SceneId_WorldMap',flags=[],xz=[4708,2596]); sc['start']['clear']+=['0xea0','0xea1','0xea4']
elif kind=='town':
    sc=json.loads(Path('tools/ashfall_devkit/runner/scenarios/veylan-lodging-roundtrip.json').read_text()); sc['steps']=[]; sc['start']['flags']=['0xea0','0xea1','0xea4']; sc['start']['clear']=[]
r=Run(sc,rom,elf,Path('/tmp'),out,seed,'headless',host=str(kit/'mgba-headless/mgba_host'))
def n(addr,size=4):return int.from_bytes(r.g.read(addr,size),'little')
def palette():return list(struct.unpack('<224H',r.g.read(0x05000000,448)))
try:
    r.make_save();r.start_session(r.save);r.continue_game();r.s.run(120)
    field=r.snap([0xea0]); assert field['scene']==r.scene_id(sc['start']['scene']),field
    report={'kind':kind,'initial_phase':initial,'field':field,'field_palette':palette(),'phase':phase(n(r.sym['gSaveBlock']+8))}
    r.s.shot(out/'field.png')
    if kind=='town':
        r.step(0,{'native_save':{'flags':['0xea0']}});r.step(1,{'reload':True});r.s.run(120)
        report['continued']=r.snap([0xea0]); report['continued_palette']=palette();r.s.shot(out/'continued.png')
        assert report['continued']['scene']==field['scene'] and report['continued']['flags']==field['flags']
        assert report['continued_palette']==report['field_palette']
    else:
        for i in range(20):
            r.s.hold(['LEFT' if i%2 else 'RIGHT'],100);r.s.run(15)
            if r.snap()['scene']==510:break
        assert r.snap()['scene']==510
        r.s.run(180)
        sb=r.sym['gSaveBlock'];w=n(r.sym['gBattleWork']);v=n(r.sym['gBattleBackgroundWork']);raw=r.g.read(0x05000000,1024);source=r.g.read(w+0x544,256)
        assert n(w+0x648,2)==r.scene_id('ResourceId_GrasslandBackdrop')
        assert n(sb+0x22b,1)==0 and n(sb+0x1c8,2)==field['scene']
        assert source==raw[192:448], 'palette mismatch'
        report.update(battle_palette=list(struct.unpack('<128H',source)),other_bg_sha256=hashlib.sha256(raw[:192]+raw[448:512]).hexdigest(),obj_sha256=hashlib.sha256(raw[512:]).hexdigest(),battle_phase=phase(n(sb+8)),ambient_resource=n(v+24))
        r.s.shot(out/'battle.png')
        r.s.run(600); report['after_palette']=list(struct.unpack('<128H',r.g.read(0x05000000+192,256)));report['after_phase']=phase(n(sb+8))
        if kind=='lower':assert report['after_palette']==report['battle_palette']
    (out/'readback.json').write_text(json.dumps(report,indent=2)+'\n');r.rep.update(ok=True,status='passed');print(kind,initial,'passed')
except Exception as e:
    r.rep.update(ok=False,status='failed',error=repr(e));raise
finally:r.write_report();r.s.stop()
