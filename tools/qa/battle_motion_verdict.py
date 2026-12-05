#!/usr/bin/env python3
"""Pass or fail Aja's captured battle motion against Heart's.

    python3 battle_motion_verdict.py evidence

Reads evidence/<label>/summary.json written by battle_motion_capture.py
(heart-reference, aja and, when present, aja-baseline-main) and writes
evidence/verdict.md. Exits 1 unless every check on the aja capture passes.
Collecting evidence and passing it are separate: a capture that ran but
whose motion fails is a failure here.

Aja's eight places run in order, one a round (the diagnostic ROM's cycle). The
cycle starts on her last place: round 1 Stand Ready, 2 Attack, 3 Terra Strike,
4 Cyclone Slash, 5 Barrage, 6 Brute Force, 7 Onslaught, 8 Swift Strike (each
confirmed by its battle message in the pass-398 capture).
"""
import json, statistics, sys
from pathlib import Path

TECHNIQUES = ['Attack', 'Terra Strike', 'Cyclone Slash', 'Barrage', 'Brute Force', 'Onslaught', 'Swift Strike',
              'Stand Ready']
IDLE = {0, 10, 12, 14, 16, 18, 20, 22, 24, 26}


def load(root, label):
    p = root / label / 'summary.json'
    return json.loads(p.read_text()) if p.exists() else None


def by_round(summary):
    rounds = {}
    for a in summary.get('actions', []):
        rounds.setdefault(int(a['name'][5:7]), []).append(a)
    return rounds


def main():
    root = Path(sys.argv[1])
    heart, aja, base = (load(root, l) for l in ('heart-reference', 'aja', 'aja-baseline-main'))
    checks, notes = [], []

    def check(name, ok, detail):
        checks.append((name, bool(ok), detail))

    check('heart capture complete', heart and heart.get('actions'), 'heart-reference/summary.json')
    # Stand Ready (round 1) leaves no motion span; the seven moving techniques must each have one.
    check('aja capture complete', aja and all(r in by_round(aja) for r in range(2, 9)), f"{len(by_round(aja)) if aja else 0} of 7 moving rounds")
    if not (heart and aja):
        return finish(root, checks, notes)

    moving_heart = [a for a in heart['actions'] if 'approach_frames' in a]
    ref = statistics.median(a['approach_frames'] for a in moving_heart) if moving_heart else None
    ref_frac = statistics.median(a['travelled_fraction'] for a in moving_heart) if moving_heart else None
    notes.append(f'Heart: {len(moving_heart)} attacks, approach {ref} frames, travels {ref_frac} of the way')

    e = aja.get('entry', {})
    check('entry: idle, no rear frame', not e.get('rear_frames') and all(p[1] == 1 and p[2] in IDLE for p in e.get('poses', [])),
          f"poses {[p[2] for p in e.get('poses', [])][:12]}..., rear {e.get('rear_frames')}")
    check('entry: party sprites intact', not e.get('party_frames_missing'), str(e.get('party_frames_missing')))

    rounds = by_round(aja)
    for r in range(1, 9):
        name = TECHNIQUES[(r - 2) % 8]
        acts = rounds.get(r, [])
        moving = [a for a in acts if 'approach_frames' in a]
        if name == 'Stand Ready':
            check(f'{name}: stays in place', not moving, f'{len(acts)} spans, {len(moving)} moving')
            continue
        if not moving:
            check(f'{name}: approaches', False, f'{len(acts)} spans, none moving')
            continue
        a = moving[0]
        check(f'{name}: no overshoot', not a['overshoot'] and a['travelled_fraction'] < 0.95,
              f"travelled {a['travelled_fraction']} of the way, {a['stop_to_target_px']} px short")
        check(f'{name}: back on her spot, idle', a['final']['at_anchor'] and a['final']['pose'] == 1
              and a['final']['frame'] in IDLE, str(a['final']))
        check(f'{name}: party sprites intact', not a['party_frames_missing'], str(a['party_frames_missing']))
        bad_rear = [p for p in a.get('poses', []) if p[2] == 5 and p[3] != 4]
        check(f'{name}: rear frame only as the back of the strike', not bad_rear, str(bad_rear))
        if name == 'Attack':
            check('Attack: approach length like Heart', ref is not None and abs(a['approach_frames'] - ref) <= 2,
                  f"{a['approach_frames']} frames (Heart {ref}), peak {a['peak_speed']} px/frame")
            check('Attack: stops like Heart', ref_frac is not None and abs(a['travelled_fraction'] - ref_frac) <= 0.05,
                  f"{a['travelled_fraction']} (Heart {ref_frac})")
            check('Attack: grounded', a['max_lift'] <= 1, f"lift {a['max_lift']} px")
            check('Attack: strike frame shown at contact', a.get('frame_at_contact') in (4, 5),
                  f"frame {a.get('frame_at_contact')} at contact, {a.get('contact_after_arrive')} frames after arrival")
            check('Attack: returns standing', all(p == 1 for p, _ in a['return_poses']), str(a['return_poses']))
    if base:
        b = base.get('entry', {})
        notes.append(f"Baseline main at battle entry: rear frame 5 on {len(b.get('rear_frames', []))} frames")
        ba = [x for x in base.get('actions', []) if 'approach_frames' in x and x['name'].startswith('round02')]
        if ba:
            notes.append(f"Baseline main Attack: approach {ba[0]['approach_frames']} frames, travelled "
                         f"{ba[0]['travelled_fraction']} of the way, overshoot {ba[0]['overshoot']}")
    return finish(root, checks, notes)


def finish(root, checks, notes):
    ok = all(c[1] for c in checks)
    lines = ['# Battle motion verdict', '', f"**{'PASS' if ok else 'FAIL'}**: {sum(c[1] for c in checks)} of {len(checks)} checks", '',
             '| check | result | measured |', '|---|---|---|']
    lines += [f"| {n} | {'pass' if r else 'FAIL'} | {d} |" for n, r, d in checks]
    lines += ['', *[f'- {n}' for n in notes]]
    (root / 'verdict.md').write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
