#!/usr/bin/env python3
"""Mechanism pieces for Dunforge puzzles: switches, gauges, wheels, sluices. Each piece is one step: a trigger cell
the party examines, the steps it needs first, the map change it makes (a state strip packed by statepack.py),
the flag that remembers it and its messages. This is the pattern the Sunken Aqueduct uses (gaol.c AqueductWest,
AqueductOutlet, AqueductEast, AqueductGauge, AqueductDrain), written once.

    python3 mechanism.py check MECH.json          the step graph: every step reachable, no cycles, names known
    python3 mechanism.py c MECH.json              the scene C: one event per step, trigger rows, re-apply on entry
    python3 mechanism.py solve MECH.json          the puzzles block for quest/solve.py

MECH.json:
  {"scene": "AqueductRegulator", "prefix": "Aqueduct", "sound": "SE_SWITCH",
   "steps": [{"name": "Gauge", "trigger": 50, "flag": "FLAG_AQUEDUCT_GAUGE", "requires": [],
              "strip": null, "done": "MsgWeyardAqueductGauge"},
             {"name": "Drain", "trigger": 51, "flag": "FLAG_AQUEDUCT_DRAINED", "requires": ["Gauge"],
              "strip": "sAqueductRegulator", "done": "MsgWeyardAqueductDrain",
              "need": "MsgWeyardAqueductNeedGauge", "repeat": "MsgWeyardAqueductRepeat",
              "at": [10, 6], "opens": [[16, 6, 13, 13]], "closes": []}]}

A step may name its own "scene" (default the mechanism's), so one file can hold a whole dungeon's chain across
its rooms; `c` then groups the re-apply by scene. A step with "kind": "battle" or "reward" is checked in the
order but written by hand (a guardian battle, a chest): `c` leaves it out and says so.

A step with a strip changes the map; on entering the scene again every strip whose step (and all the steps it
needs) is done is applied in step order, so the room is as the party left it after Save/Continue. `opens` and
`closes` ([x, y, w, h] cells) are what the strip does to walking, for the solvability check; `at` is the cell
the party examines. Messages must already exist in text/en.po (dialogue is the author's), flags in flags.h.
Nothing under games/ is edited: the C is reviewed and placed by hand. Static evidence only.
"""
import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TBS = ROOT / 'games' / 'tbs'


class MechError(Exception):
    pass


def _known(kind):
    if kind == 'flags':
        return set(re.findall(r'^#define (FLAG_\w+)\s', (TBS / 'include/flags.h').read_text(), re.M))
    return set(re.findall(r'^msgctxt "(Msg\w+)"', (TBS / 'text/en.po').read_text(), re.M))


def order(mech):
    """The steps in an order the party can do them (each after all it needs); raises on a cycle or unknown step."""
    steps = {s['name']: s for s in mech['steps']}
    out, done, visiting = [], set(), set()

    def visit(n, path):
        if n in done:
            return
        if n not in steps:
            raise MechError(f'{path[-1] if path else "?"} needs unknown step {n}')
        if n in visiting:
            raise MechError('steps need each other in a circle: ' + ' -> '.join(path + [n]))
        visiting.add(n)
        for r in steps[n].get('requires', []):
            visit(r, path + [n])
        visiting.discard(n); done.add(n); out.append(steps[n])
    for s in mech['steps']:
        visit(s['name'], [])
    return out


def closure(mech, name):
    """Every step `name` needs, directly or not."""
    steps = {s['name']: s for s in mech['steps']}
    out, todo = [], list(steps[name].get('requires', []))
    while todo:
        n = todo.pop(0)
        if n not in out:
            out.append(n); todo += steps[n].get('requires', [])
    return out


def check(mech, flags=None, msgs=None):
    flags = _known('flags') if flags is None else flags
    msgs = _known('msgs') if msgs is None else msgs
    out = []
    names = [s.get('name') for s in mech.get('steps', [])]
    if not names:
        out.append('a mechanism needs at least one step')
    if len(set(names)) != len(names):
        out.append('step names must be unique')
    trig = [(s.get('scene', mech.get('scene')), s.get('trigger')) for s in mech.get('steps', [])]
    if len(set(trig)) != len(trig) or not all(isinstance(t, int) and 1 <= t <= 239 for _, t in trig):
        out.append('each step needs its own trigger subject 1..239 in its scene')
    if not re.fullmatch(r'[A-Z][A-Za-z0-9]*', mech.get('prefix', '')) or not re.fullmatch(r'[A-Z][A-Za-z0-9]*', mech.get('scene', '')):
        out.append('scene and prefix are PascalCase C names')
    for s in mech.get('steps', []):
        if s.get('scene') and not re.fullmatch(r'[A-Z][A-Za-z0-9]*', s['scene']):
            out.append(f'step {s.get("name")}: scene is a PascalCase scene name')
        if s.get('kind', 'switch') not in ('switch', 'battle', 'reward'):
            out.append(f'step {s.get("name")}: kind is switch, battle or reward')
        if not re.fullmatch(r'[A-Z][A-Za-z0-9]*', s.get('name', '')):
            out.append(f'step {s.get("name")!r}: name is PascalCase (it becomes {mech.get("prefix")}<Name>)')
        if s.get('flag') not in flags:
            out.append(f'step {s.get("name")}: flag {s.get("flag")} is not in flags.h')
        for k in ('done', 'need', 'repeat'):
            if s.get(k) and msgs and s[k] not in msgs:
                out.append(f'step {s["name"]}: message {s[k]} is not in text/en.po (dialogue is the author\'s)')
        if s.get('requires') and not s.get('need') and s.get('kind', 'switch') == 'switch':
            out.append(f'step {s["name"]}: needs other steps, so it needs a "need" message for when they are not done')
        if s.get('strip') and not re.fullmatch(r's[A-Z]\w*', s['strip']):
            out.append(f'step {s["name"]}: strip is a statepack table name such as sAqueductWest')
    try:
        order(mech)
    except MechError as e:
        out.append(str(e))
    return out


def to_c(mech):
    """The scene's C, to review and place: an event per step, its trigger rows, and the re-apply on entry
    (Apply() is the scene's strip copier, as gaol.c defines it)."""
    p, snd = mech['prefix'], mech.get('sound', 'SE_SWITCH')
    flag = {s['name']: s['flag'] for s in mech['steps']}
    fns, rows, manual = [], [], []
    for s in order(mech):
        if s.get('kind', 'switch') != 'switch':
            manual.append(f'{s["name"]} ({s["kind"]}, {s.get("scene", mech["scene"])}): written by hand')
            continue
        need = closure(mech, s['name'])
        lines = [f'/// {mech["scene"]}, trigger {s["trigger"]}: {s.get("doc", s["name"])} (Dunforge mechanism.py).',
                 f'static void {p}{s["name"]}(void) {{', ' Event_Start();']
        cond = '||'.join(f'!GameFlag_Get({flag[n]})' for n in need)
        act = []
        if s.get('strip'):
            act.append(f'Apply({s["strip"]});')
        act.append(f'GameFlag_Set({s["flag"]});')
        if s.get('strip'):
            act.append(f'Event_PlaySong({snd});')
        act.append(f'FieldMessage_Show({s["done"]},1);')
        body = ' '.join(act)
        if cond:
            lines.append(f' if ({cond}) FieldMessage_Show({s["need"]},1);')
            lines.append(f' else if (GameFlag_Get({s["flag"]})) FieldMessage_Show({s.get("repeat") or s["done"]},1);')
            lines.append(f' else {{ {body} }}')
        else:
            lines.append(f' if (GameFlag_Get({s["flag"]})) FieldMessage_Show({s.get("repeat") or s["done"]},1);')
            lines.append(f' else {{ {body} }}')
        lines += [' Event_End();', '}']
        fns.append('\n'.join(lines))
        rows.append(f' /* {s.get("scene", mech["scene"])} */ {{EXAMINE_TRIGGER(EXAMINE_SILENT),{s["trigger"]},CONDITION_ALWAYS,EVENT({p}{s["name"]})}},'
                    if s.get('scene') else
                    f' {{EXAMINE_TRIGGER(EXAMINE_SILENT),{s["trigger"]},CONDITION_ALWAYS,EVENT({p}{s["name"]})}},')
    reapply = {}
    for s in order(mech):
        if s.get('strip') and s.get('kind', 'switch') == 'switch':
            cond = '&&'.join(f'GameFlag_Get({flag[n]})' for n in closure(mech, s['name']) + [s['name']])
            reapply.setdefault(s.get('scene', mech['scene']), []).append(f'if({cond})Apply({s["strip"]});')
    entry = '\n'.join(f' if(GAOL_IS({sc})){{' + ''.join(r) + '}' for sc, r in reapply.items())
    return dict(functions='\n'.join(fns), trigger_rows='\n'.join(rows), on_entry=entry, by_hand=manual)


def solve_puzzles(mech, floor='f1'):
    """quest/solve.py puzzle entries: each step a key, reached at its `at` cell, opening and closing cells."""
    out = []
    for s in order(mech):
        out.append(dict(key=s['name'], floor=floor, at=s.get('at'), requires=s.get('requires', []),
                        opens={floor: s.get('opens', [])} if s.get('opens') else {},
                        closes={floor: s.get('closes', [])} if s.get('closes') else {}))
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('cmd', choices=['check', 'c', 'solve']); p.add_argument('mech')
    a = p.parse_args(argv)
    mech = json.loads(Path(a.mech).read_text())
    probs = check(mech)
    if probs:
        print('\n'.join('PROBLEM: ' + x for x in probs))
        return 1
    if a.cmd == 'check':
        print('order: ' + ' -> '.join(f'{s["name"]} ({s.get("scene", mech["scene"])})' for s in order(mech)) + '; ok')
        for s in order(mech):
            if s.get('purpose'):
                print(f'  {s["name"]}: {s["purpose"]}')
    elif a.cmd == 'c':
        c = to_c(mech)
        print(c['functions'] + '\n\n/* trigger rows */\n' + c['trigger_rows'] + '\n\n/* scene entry */\n' + c['on_entry'])
    else:
        print(json.dumps(solve_puzzles(mech), indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
