#!/usr/bin/env python3
"""Eventforge: cutscenes and scripted events from a beat list, written as the game's own event-layer C.

    python3 eventforge.py check EVENT.json            validate, print the beat sheet and estimated length
    python3 eventforge.py c EVENT.json                the event function as C (event_layer.h calls)

An event file:

    {"name": "AqueductGallery_KeeperRecord", "doc": "Gallery, trigger 52: ...",
     "map": "aqueductgallery",                       optional: walk targets are checked against its collision
     "actors": ["ACTOR_PARTY_LEADER", "ACTOR_KEEPER"],
     "flag": "FLAG_AQUEDUCT_RECORD_TWO",               optional: set once, and the event skips if already set
     "beats": [
       {"wait": 10},
       {"camera": [120, 96]},                          pan to a point (pixels) and wait for it
       {"face": "ACTOR_PARTY_LEADER", "dir": "NORTH"}, or "toward": "ACTOR_KEEPER"
       {"emote": "ACTOR_PARTY_LEADER", "kind": "QUESTION"},
       {"say": "ACTOR_KEEPER", "msg": "MsgAqueductKeeperRecordTwo"},
       {"walk": "ACTOR_KEEPER", "to": [152, 200], "speed": 1},
       {"anim": "ACTOR_PARTY_LEADER", "name": "NOD"},
       {"jump": "ACTOR_PARTY_LEADER"},
       {"song": "SONG_X"},
       {"camera": "leader"}                            back to the leader (Event_End also does this)
     ]}

What Eventforge guarantees (fail-closed): the event is wrapped in Event_Start/Event_End, so the player gets
control back and the camera returns to the leader on every path; every actor a beat uses is declared; facings,
emotes and animations are names the game defines; messages exist in text/en.po; a flag exists in flags.h; walk
targets lie on walkable cells of the map when one is given (QA collision model, STATIC evidence). It never edits
games/: the C goes into a scene file by hand or through scene_gen, and an event is accepted only after a native
run. Not covered yet: branching (yes/no), several actors moving at once, screen transitions, battles; see
docs/forges-handoff.md.
"""
import argparse
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TBS = ROOT / 'games' / 'tbs'
FPS = 60
DEFAULT_SPEED = 1.0          # pixels a frame when a beat gives none (Actor_SetSpeed PIXELS(1))
SAY_FRAMES = 150             # a message box read at a normal pace, for the length estimate only


def _enum(path, prefix):
    text = Path(path).read_text()
    return {m.group(1)[len(prefix):]: m.group(1) for m in re.finditer(r'\b(' + prefix + r'[A-Z0-9_]+)\s*=', text)}


def vocabulary():
    v = dict(facing=_enum(TBS / 'include' / 'scene_tables.h', 'FACING_'),
             emote=_enum(TBS / 'include' / 'unit' / 'overworld' / 'event_commands.h', 'EMOTE_'),
             anim=_enum(TBS / 'include' / 'event_layer.h', 'ANIM_'))
    v['facing'].pop('STEP', None)
    v['emote'].pop('IN_FRONT', None)
    return v


def messages():
    po = TBS / 'text' / 'en.po'
    return set(re.findall(r'^msgctxt "(Msg\w+)"', po.read_text(), re.M)) if po.is_file() else set()


def flags():
    return set(re.findall(r'^#define (FLAG_\w+)\s', (TBS / 'include' / 'flags.h').read_text(), re.M))


class EventError(Exception):
    pass


def check(ev, vocab=None, msgs=None, flagset=None, walkable=None):
    """Problems with an event, [] when it is sound. `walkable(x, y)` (pixels) is the map's collision."""
    vocab = vocab or vocabulary()
    msgs = msgs if msgs is not None else messages()
    flagset = flagset if flagset is not None else flags()
    out = []
    if not re.fullmatch(r'[A-Z][A-Za-z0-9]*_[A-Za-z0-9_]+', ev.get('name', '')):
        out.append('name must be Scene_Event (a C identifier with the scene prefix)')
    actors = set(ev.get('actors', [])) | {'ACTOR_PARTY_LEADER'}
    if ev.get('flag') and ev['flag'] not in flagset:
        out.append(f'flag {ev["flag"]} is not in flags.h (add it in your agreed range first)')
    for i, b in enumerate(ev.get('beats', [])):
        kind = next((k for k in BEATS if k in b), None)
        if kind is None:
            out.append(f'beat {i}: unknown beat {sorted(b)}'); continue
        for k in ('say', 'face', 'emote', 'walk', 'anim', 'jump'):
            if k in b and b[k] not in actors:
                out.append(f'beat {i}: actor {b[k]} is not declared in "actors"')
        if 'toward' in b and b['toward'] not in actors:
            out.append(f'beat {i}: actor {b["toward"]} is not declared in "actors"')
        if kind == 'face' and 'toward' not in b and b.get('dir') not in vocab['facing']:
            out.append(f'beat {i}: facing {b.get("dir")!r} is not one of {sorted(vocab["facing"])}')
        if kind == 'emote' and b.get('kind') not in vocab['emote']:
            out.append(f'beat {i}: emote {b.get("kind")!r} is not one of {sorted(vocab["emote"])}')
        if kind == 'anim' and b.get('name') not in vocab['anim']:
            out.append(f'beat {i}: animation {b.get("name")!r} is not one of {sorted(vocab["anim"])[:12]}...')
        if kind == 'say' and msgs and b.get('msg') not in msgs:
            out.append(f'beat {i}: message {b.get("msg")} is not in text/en.po (write the line first; dialogue is the author\'s)')
        if kind == 'wait' and not (isinstance(b['wait'], int) and 0 < b['wait'] <= 600):
            out.append(f'beat {i}: wait must be 1..600 frames')
        if kind == 'walk':
            to = b.get('to')
            if not (isinstance(to, list) and len(to) == 2 and all(isinstance(v, int) for v in to)):
                out.append(f'beat {i}: walk needs "to": [x, z] in pixels')
            elif walkable and not walkable(*to):
                out.append(f'beat {i}: {b["walk"]} would end on a blocked cell at {to}')
        if kind == 'camera' and not (b['camera'] == 'leader' or (isinstance(b['camera'], list) and len(b['camera']) == 2)):
            out.append(f'beat {i}: camera is [x, z] in pixels or "leader"')
    if not ev.get('beats'):
        out.append('an event needs at least one beat')
    return out


def _c_beat(b, vocab):
    if 'wait' in b:
        return [f'Event_WaitFrames({b["wait"]});']
    if 'say' in b:
        return [f'Event_SetMessageId({b["msg"]});', f'Event_ShowMessageAndWait({b["say"]}, 0);']
    if 'face' in b:
        if 'toward' in b:
            return [f'Actor_FaceActor({b["face"]}, {b["toward"]}, {b.get("frames", 0)});']
        return [f'Actor_FaceDirection({b["face"]}, {vocab["facing"][b["dir"]]}, {b.get("frames", 0)});']
    if 'emote' in b:
        return [f'Actor_ShowEmote({b["emote"]}, EMOTE_IN_FRONT | {vocab["emote"][b["kind"]]}, 0);']
    if 'walk' in b:
        out = []
        if 'speed' in b:
            out.append(f'Actor_SetSpeed({b["walk"]}, PIXELS({b["speed"]}), PIXELS({b["speed"]}) / 2);')
        return out + [f'Actor_WalkToAndWait({b["walk"]}, {b["to"][0]}, {b["to"][1]});']
    if 'anim' in b:
        return [f'Actor_SetAnimationAndWait({b["anim"]}, {vocab["anim"][b["name"]]});']
    if 'jump' in b:
        return [f'Actor_Jump({b["jump"]}, {b.get("height", 6)}, {b.get("frames", 0)});']
    if 'song' in b:
        return [f'Event_PlaySong({b["song"]});']
    if 'camera' in b:
        if b['camera'] == 'leader':
            return ['FieldCamera_FollowActor(ACTOR_PARTY_LEADER, 1);']
        x, z = b['camera']
        return [f'FieldCamera_MoveWithinMapBounds(PIXELS({x}), -1, PIXELS({z}), 1);', 'FieldCamera_WaitForArrival();']
    raise EventError(f'unknown beat {b}')


BEATS = ('wait', 'say', 'face', 'emote', 'walk', 'anim', 'jump', 'song', 'camera')


def to_c(ev, vocab=None):
    vocab = vocab or vocabulary()
    lines = []
    if ev.get('doc'):
        lines += [f'/// {ln}' for ln in ev['doc'].splitlines()]
    lines.append('/// Generated by Eventforge (tools/ashfall_devkit/scene/eventforge.py); provisional until a native run.')
    lines.append(f'static void {ev["name"]}(void) {{')
    body = []
    if ev.get('flag'):
        body += [f'if (GameFlag_Get({ev["flag"]}))', '  return;', f'GameFlag_Set({ev["flag"]});']
    body.append('Event_Start();')
    for b in ev['beats']:
        body += _c_beat(b, vocab)
    body.append('Event_End();      // control and the camera return to the leader')
    lines += ['  ' + ln for ln in body]
    lines.append('}')
    return '\n'.join(lines)


def beat_sheet(ev):
    """(lines, frames): a readable timeline and the event's estimated length. Walk time from distance and
    speed; a message counts SAY_FRAMES."""
    pos, t, out = {}, 0, []
    for i, b in enumerate(ev['beats']):
        kind = next(k for k in BEATS if k in b)
        dur = 0
        if kind == 'wait':
            dur = b['wait']; text = f'wait {b["wait"]} frames'
        elif kind == 'say':
            dur = SAY_FRAMES; text = f'{b["say"]} says {b["msg"]}'
        elif kind == 'walk':
            a = b['walk']; to = b['to']
            if a in pos:
                dur = math.ceil(math.dist(pos[a], to) / b.get('speed', DEFAULT_SPEED))
            text = f'{a} walks to {to}' + ('' if a in pos else ' (start unknown: not timed)')
            pos[a] = to
        elif kind == 'camera':
            text = 'camera back to the leader' if b['camera'] == 'leader' else f'camera pans to {b["camera"]}'
        else:
            text = f'{kind} {b[kind]} ' + ' '.join(f'{k}={v}' for k, v in b.items() if k != kind)
        out.append(f'{t / FPS:6.1f}s  {text}')
        t += dur
    return out, t


def map_walkable(label):
    sys.path.insert(0, str(ROOT / 'tools' / 'qa' / 'collision'))
    import core
    cm = core.Map(str(ROOT), label)

    def ok(x, z):
        g = cm.actor_cell(x, z)
        return g is not None and cm.kind(cm.cell(*g)) != 'blocked'
    return ok


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('cmd', choices=['check', 'c']); p.add_argument('event')
    args = p.parse_args(argv)
    ev = json.loads(Path(args.event).read_text())
    walk = map_walkable(ev['map']) if ev.get('map') else None
    problems = check(ev, walkable=walk)
    if problems:
        print('\n'.join('PROBLEM: ' + x for x in problems))
        return 1
    if args.cmd == 'check':
        lines, frames = beat_sheet(ev)
        print('\n'.join(lines)); print(f'about {frames / FPS:.1f} s; ok')
    else:
        print(to_c(ev))
    return 0


if __name__ == '__main__':
    sys.exit(main())
