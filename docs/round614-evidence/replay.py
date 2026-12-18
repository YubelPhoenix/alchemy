#!/usr/bin/env python3
"""Seeded Campaignforge native controller gate checks, not natural playthroughs."""
import json
import sys
from pathlib import Path
sys.path.insert(0, 'tools/ashfall_devkit/runner')
from ashfall_runner import Run

kit, out = map(Path, sys.argv[1:3])
case = sys.argv[3]
flags = [0x110, 0x9a7, 0xea0, 0xea1, 0xea2, 0xea3, 0xea4, 0xb13, 0xb14, 0xb15]
sets = {
    'early': [], 'beacon-only': [0x110], 'returned-only': [0x9a7],
    'old-open': [0xea4, 0xea1], 'post-venus': [0x110, 0x9a7],
    'legacy-wall': [0xea4, 0xea1],
    'legacy-below': [0xea0, 0xea1, 0xea4],
}
active = sets[case]
legacy = case == 'legacy-below'
allowed = case in ('post-venus', 'returned-only')
start = dict(mode='diagnostic', scene='SceneId_LowerWorld' if legacy else 'SceneId_TunnelRuinsGreatStatue',
             entrance=200 if legacy else 14, xz=[6132, 3004] if legacy else [808, 408] if case == 'legacy-wall' else [808, 448],
             flags=[hex(f) for f in active], clear=[hex(f) for f in flags if f not in active])
out.mkdir(parents=True, exist_ok=False)
r = Run(dict(name='R614 ' + case, start=start, steps=[]), Path('out/tbs-en/tbs-en.gba'),
        Path('out/tbs-en/tbs-en.elf'), Path('/tmp'), out, kit/'qa/pass247/original.sav',
        'headless', host=str(kit/'mgba-headless/mgba_host'))
r.rep['observations'] = []
def state(label):
    st = r.snap(flags); st['label'] = label
    r.rep['observations'].append(st); r.s.shot(out/(label+'.png')); r.write_report()
    return st

def try_door(label='after-approach'):
    for _ in range(10):
        r.s.hold(['UP'], 12); r.s.run(140)
        if r.snap()['scene'] != 172:
            break
    return state(label)

try:
    r.make_save(); r.start_session(r.save); r.continue_game(); r.s.run(60)
    a = state('initial'); assert a['scene'] == (314 if legacy else 172), a
    if case == 'legacy-wall':
        assert abs(a['z'] - 448) < 1, a
    if legacy:
        r.s.hold(['UP'],40); r.s.run(160)
        a = state('legacy-exit'); assert a['scene']==172 and a['flags']['0xea0']==0 and a['flags']['0xea1']==1 and abs(a['z'] - 448) < 1, a
        # First walk away from the restored wall into the corridor.
        r.s.hold(['DOWN'],24); r.s.run(20); a = state('clear-of-wall'); assert a['z']>448, a
    b = try_door()
    if allowed:
        assert b['scene']==314 and all(b['flags'][hex(f)]==1 for f in [0x9a7,0xea0,0xea1,0xea4]), b
        r.step(0,{'native_save':{'flags':[hex(f) for f in flags]}})
        r.step(1,{'reload':True}); r.s.run(60); c=state('continued'); assert c['scene']==314 and c['flags']==b['flags'], c
        r.s.hold(['UP'],40); r.s.run(160); c=state('returned'); assert c['scene']==172 and c['flags']['0xea0']==0 and c['flags']['0xea1']==1, c
        d=try_door('reentered'); assert d['scene']==314 and d['flags']['0xea0']==1, d
    else:
        assert b['scene']==172 and b['flags']['0xea0']==0 and b['flags']['0xea4']==int(0xea4 in active), b
        assert b['flags']['0xea1']==int(0xea1 in active), b
        r.s.hold(['DOWN'],24); r.s.run(20); c=state('retreat'); assert c['z']>b['z'], c
    r.rep.update(ok=True,status='passed');r.write_report()
except Exception as exc:
    r.rep.update(ok=False,status='failed',error=repr(exc));r.write_report();raise
finally: r.s.stop()
