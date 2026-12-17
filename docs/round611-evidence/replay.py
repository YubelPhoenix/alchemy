#!/usr/bin/env python3
"""R611 seeded encounter/defeat diagnostic, using Campaignforge and read-only bus readback.
Run from repo root: python docs/round611-evidence/replay.py KIT OUT lower|surface
KIT is extracted R463 build-kit; OUT must be new. No debug encounter bypass.
Use a bounded process/log quota for a known-broken baseline (illegal opcode loop).
"""
import json
import struct
import sys
from pathlib import Path
sys.path.insert(0, 'tools/ashfall_devkit/runner')
import save_patch as sp
from ashfall_runner import Run

kit, out = map(Path, sys.argv[1:3]); world = sys.argv[3]
assert world in ('lower', 'surface')
out.mkdir(parents=True, exist_ok=False)
rom = Path('out/tbs-en/tbs-en.gba'); elf = Path('out/tbs-en/tbs-en.elf')
sav = sp.Sav((kit/'qa/pass247/original.sav').read_bytes())
b = sav.buffer(0)
struct.pack_into('<hh', b, sp.SAVEBLOCK_OFF+452, sp.symbol(elf,'SceneId_TimberRoomsB'),12)
sav.store(0,b); fixture = out/'surface-restart-fixture.sav'; fixture.write_bytes(sav.d)
p = json.loads(Path(__file__).with_name('scenario.json').read_text())
if world == 'surface':
    p['start'].update(scene='SceneId_WorldMap',flags=[],xz=[4708,2596])
    p['start']['clear'] += ['0xea0','0xea1','0xea4']
# Controller is driven explicitly below, not by the legacy scenario's single-direction steps.
r = Run(p,rom,elf,Path('/tmp'),out,fixture,'headless',host=str(kit/'mgba-headless/mgba_host'))
try:
    r.make_save(); r.start_session(r.save); r.continue_game()
    ids=[0x160,0x161,0x15f,0xea0]
    states=[r.snap(ids)]; r.s.shot(out/'initial.png')
    for i in range(20):
        r.s.hold(['LEFT' if i%2 else 'RIGHT'],100);r.s.run(15)
        states.append(r.snap(ids))
        if states[-1]['scene'] != (314 if world=='lower' else 2): break
    (out/'states.json').write_text(json.dumps(states,indent=2))
    assert states[-1]['scene']==510
    r.s.run(180); r.s.shot(out/'battle.png')
    r.step(0,{'fight':{'ending':'defeat','max_seconds':90,'settle':5,'plan':['defend']}})
    final=r.snap([0xea0,0xea1,0xea4,0xb13,0xb14,0xb15]);r.s.shot(out/'defeat.png')
    (out/'defeat.json').write_text(json.dumps(final,indent=2))
    assert final['sequence_result']==-1
    r.rep.update(ok=True,status='passed');r.write_report()
except Exception as exc:
    r.rep.update(ok=False,status='failed',error=repr(exc));r.write_report();raise
finally: r.s.stop()
