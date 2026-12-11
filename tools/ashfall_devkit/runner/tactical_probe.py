#!/usr/bin/env python3
"""Opt-in Ashfall headless tactical probe; no changes to the shared runner.

Reads the native BattleMenuWork and action array, never writes game memory.
Plans are indexed by actual unit ID (Isaac/Garet/Ivan/Mia), not by remaining
living members. Supports Attack, Defend and Psynergy list rows. Stops on a
selection mismatch rather than silently reverting to Attack. A queued command
is not proof that its effect executed (e.g. actor killed before acting).
"""
import struct
import time
from collections import Counter
from unittest.mock import patch
from battle_controller import game_clock, game_wait

KINDS = {'attack': 0, 'psy': 1, 'defend': 3}


def decode_menu(raw):
    if len(raw) != 0x104:
        raise ValueError('BattleMenuWork size mismatch')
    icons = tuple(raw[0x24:0x27])
    actor = struct.unpack_from('<i', raw, 0xe0)[0]
    if any(v not in (0, 1) for v in icons) or not -1 <= actor <= 7:
        return {'phase': 'initializing', 'actor': actor}
    phase = ('party' if actor == -1 and not icons[2] else
             'member' if actor >= 0 and icons == (0, 0, 1) else
             'submenu' if actor >= 0 and icons[0] and icons[2] else 'initializing')
    return dict(phase=phase, actor=actor, icons=icons,
                abilities=list(struct.unpack_from('<33H', raw, 0x96)))


def menu(reader):
    reader.g.halt()
    try:
        ptr = reader._ptr('gBattleMenuWork')
        if not ptr:
            return {'phase': 'none', 'actor': -1}
        if not (0x02000000 <= ptr <= 0x02040000 - 0x104):
            raise ValueError('BattleMenuWork pointer out of range')
        return decode_menu(reader.g.read(ptr, 0x104))
    finally:
        reader.g.resume()


def actions(reader):
    reader.g.halt()
    try:
        ptr = reader._ptr('gBattleWork')
        if not (0x02000000 <= ptr <= 0x02040000 - 0x82c):
            return []
        raw = reader.g.read(ptr + 0x2ec, 20 * 16)
        return [dict(unit=u, kind=k, parameter=p, target=t, range=r)
                for u, _, _, k, p, t, r, _ in struct.iter_unpack('<hHHhhhhh', raw)
                if 0 <= u <= 7]
    finally:
        reader.g.resume()


def signature(a):
    return (a['unit'], a['kind'], a['parameter'] if a['kind'] == 1 else None)


def committed(before, after, actor, kind, ability=None):
    """The native action array is cleared at the start of every round."""
    prior = Counter(map(signature, before))
    now = Counter(map(signature, after))
    expected = (actor, kind, ability if kind == 1 else None)
    return now[expected] > prior[expected]


def tap(s, key, wait=.4):
    s.press(key, wait, hold=.05)


def select(s, reader, request, out, index):
    m = menu(reader)
    if m['phase'] != 'member':
        raise RuntimeError(f'not a member row: {m}')
    actor = m['actor']
    name, _, row = request.partition(':')
    if name not in KINDS or (name == 'psy' and not row.isdecimal()) or (name != 'psy' and row):
        raise ValueError(f'unsupported request: {request}')
    before = actions(reader)
    ability = None
    if name == 'psy':
        tap(s, 'RIGHT'); tap(s, 'A', .65)
        m = menu(reader)
        if m['phase'] != 'submenu' or m['actor'] != actor:
            raise RuntimeError(f'Psynergy list not reached for unit {actor}')
        available = m['abilities']; count = available.index(0) if 0 in available else len(available)
        n = int(row)
        if n >= count:
            raise RuntimeError(f'unit {actor} has only {count} battle Psynergy rows')
        ability = available[n]
        for _ in range(n): tap(s, 'DOWN', .15)
        s.frame(out / f'tactical-{index:03}-list.png')
        tap(s, 'A', .5)
    elif name == 'defend':
        tap(s, 'LEFT'); tap(s, 'A', .5)
    else:
        tap(s, 'A', .5)
    # Attack and most Psynergy choices need a separate target confirmation.
    # Do not let a confirmation leak into the next actor's command row.
    for _ in range(5):
        m = menu(reader)
        if committed(before, actions(reader), actor, KINDS[name], ability):
            return dict(unit=actor, requested=request, kind=KINDS[name], ability=ability,
                        queued=True, actions=actions(reader))
        if m['phase'] == 'submenu' and m['actor'] == actor:
            s.frame(out / f'tactical-{index:03}-target.png')
            tap(s, 'A', .5)
        elif m['phase'] == 'initializing':
            game_wait(s, .2)
        else:
            break
    raise RuntimeError(f'command not confirmed: unit {actor}, {request}, ability {ability}, menu {m}, actions {actions(reader)}')


def fight(s, reader, out, strategy='attack', max_seconds=300, log=print, plan=None):
    if not hasattr(s, 'frames') or not plan:
        raise ValueError('tactical probe requires headless and explicit unit-indexed plan')
    start = game_clock(s); wall = time.monotonic()
    rep = dict(evidence='diagnostic native gameplay; queued action readback', strategy='tactical-probe',
               plan=plan, commands=[], snapshots=[])
    first = None; round_no = 0
    try:
        while game_clock(s) - start < max_seconds:
            scene = reader.scene()
            if first is not None and scene != 0x1fe:
                r = reader.sequence_result()
                rep.update(return_scene=scene, sequence_result=r,
                           ending='defeat' if r == -1 else 'fled' if r == 999 else 'victory' if 0 < r <= 6 else 'unknown')
                break
            snap = reader.snapshot()
            if snap.get('active'):
                if first is None:
                    first = snap; rep.update(initial=snap, formation=snap['formation'], result_before=snap['sequence_result'])
                rep['last'] = snap
                if all(e['hp'] <= 0 for e in snap['enemies']) or all(p['hp'] <= 0 for p in snap['party']):
                    rep['final'] = snap
            m = menu(reader) if snap.get('active') else {'phase': 'none'}
            if m['phase'] == 'party':
                game_wait(s, .2)
                if menu(reader)['phase'] != 'party': continue
                round_no += 1
                tap(s, 'A', .45)
            elif m['phase'] == 'member':
                game_wait(s, .15); m = menu(reader)
                if m['phase'] != 'member': continue
                actor = m['actor']; idx = len(rep['commands'])
                if actor >= len(plan): raise RuntimeError(f'no plan for unit {actor}')
                s.frame(out / f'tactical-{idx:03}-before.png')
                record = select(s, reader, plan[actor], out, idx)
                record.update(round=round_no, before=snap, after=reader.snapshot())
                rep['commands'].append(record)
                s.frame(out / f'tactical-{idx:03}-after.png')
            elif m['phase'] == 'none':
                # Outside command entry, A only advances battle playback.
                tap(s, 'A', .3)
            elif m['phase'] == 'initializing':
                game_wait(s, .15)
            else:
                raise RuntimeError(f'unexpected submenu outside selection: {m}')
        else:
            rep.update(ending='timeout', sequence_result=reader.sequence_result())
    except (RuntimeError, ValueError) as e:
        rep.update(ending='command_error', error=str(e), sequence_result=reader.sequence_result())
    s.frame(out / 'tactical-end.png')
    rep.update(seconds=round(time.monotonic()-wall,3), game_seconds=round(game_clock(s)-start,3))
    return rep


def main():
    import battle_controller
    import ashfall_runner
    # Scoped adapter: historical scenario runner and attack-only tests untouched.
    with patch.object(battle_controller, 'fight', fight):
        ashfall_runner.main()


if __name__ == '__main__':
    main()
