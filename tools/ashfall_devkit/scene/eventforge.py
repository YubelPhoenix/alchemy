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
       {"camera": "leader"},                           back to the leader (Event_End also does this)
       {"ask": "ACTOR_KEEPER", "msg": "MsgX",           a yes/no question; each answer is its own beat list
        "yes": [...beats...], "no": [...beats...]},
       {"together": [                                  several walks at once, then wait for all of them
         {"walk": "ACTOR_A", "to": [100, 200]}, {"walk": "ACTOR_B", "to": [140, 200]}]}
     ]}

Movement. A plan with "movement": "routed" walks through games/tbs/src/field/eventforge_walk.c (its scene file
includes "eventforge_walk.h"): any distance, exact landings, no swing at corners, one unbroken walking animation
over a run of walks, and walkers in a "together" each stop when they arrive. Use it
for every new event. "positions" ({actor: [x, z]}) tells `check` where walkers start. A plan without it keeps the older calls, so that accepted scenes still match
their plans, and `check` refuses any walk the engine would turn into a teleport (ENGINE_LEG_LIMIT).

What Eventforge guarantees (fail-closed): the event is wrapped in Event_Start/Event_End, so the player gets
control back and the camera returns to the leader on every path; every actor a beat uses is declared; facings,
emotes, animations and songs are names the game defines, and no beat carries an option it does not know; messages exist in text/en.po; a flag exists in flags.h; walk
targets lie on walkable cells of the map when one is given (QA collision model, STATIC evidence). It never edits
games/: the C goes into a scene file by hand or through scene_gen, and an event is accepted only after a native
run. Not covered yet: screen transitions, battles, loops; see
docs/forges-handoff.md.
"""
import argparse
import functools
import json
import math
import re
import sys
from pathlib import Path

from shot_review import review_shots

ROOT = Path(__file__).resolve().parents[3]
TBS = ROOT / 'games' / 'tbs'
FPS = 60
DEFAULT_SPEED = 1.0          # pixels a frame when a beat gives none (Actor_SetSpeed PIXELS(1))
# The engine measures a ground walk as the root of a squared 16.16 distance. From 181.02 pixels the square passes 2^31,
# the root reads 0 and the actor is put on its target in one frame; from 256 it barely moves at all.
ENGINE_LEG_LIMIT = 181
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


def songs():
    return set(re.findall(r'^#define ((?:MUS|SE|SONG)_\w+)\s', (TBS / 'include' / 'songs.h').read_text(), re.M)) | set(re.findall(r'^\s*(SONG_\w+) =', (TBS / 'include' / 'audio_engine_symbols.h').read_text(), re.M))


@functools.lru_cache(maxsize=None)
def defined_names():
    """Every name a #define or enum in the game gives a value: an actor of a plan must be one of them."""
    out = set()
    for p in [*(TBS / 'include').rglob('*.h'), *(TBS / 'src').rglob('*.h'), *(TBS / 'src').rglob('*.c'), *(TBS / 'src').rglob('*.inc')]:
        text = p.read_text(errors='replace')
        out.update(re.findall(r'^\s*#\s*define\s+([A-Z]\w+)', text, re.M))
        for body in re.findall(r'\benum\b[^{;]*\{(.*?)\}', text, re.S):
            out.update(re.findall(r'\b([A-Z][A-Z0-9_]+)\b\s*(?:=|,|$)', re.sub(r'/\*.*?\*/|//[^\n]*', '', body, flags=re.S), re.M))
    return frozenset(out)


class EventError(Exception):
    pass


# What each beat may say besides its operation. Anything else is a spelling mistake that would be silently ignored.
OPTIONS = dict(wait=(), field_message=(), say=('msg', 'window', 'portrait', 'to', 'away'), face=('toward', 'dir', 'frames'), emote=('kind',),
               walk=('to', 'speed'), anim=('name',), jump=('height', 'frames'), song=(), camera=(),
               ask=('msg', 'window', 'portrait', 'yes', 'no', 'to'), together=(), when=('then', 'else'), set=(), call=())


# Scene-local, reviewed runtime adapters. Never accept arbitrary C identifiers
# from a plan. The outer event owns a cue across all branches, then releases it.
ENVIRONMENT_CUES = {
    'hall_relay_focus': ('SceneId_ObservatoryHall', 'Field_FabObservatoryDesertHall', 'Observatory_SetRelayCue'),
    'summit_heat_clear': ('SceneId_ObservatorySummit', 'Field_FabObservatoryDesertSummit', 'Observatory_SetHeatCue'),
}


def side_stage_problem(ev, walkable=None):
    """A bounded temporary NPC blocking move, away from the leader's X.

    This checks the declared corridor, not dynamic actor clearance or actual
    anchor identity. Native evidence must cover both branches and return.
    """
    c=ev.get('side_stage')
    if c is None and 'side_stage' not in ev:return None
    if not isinstance(c,dict) or set(c)!={'actor','anchor','offset'}:
        return 'side_stage requires actor, anchor, offset'
    a,p,d=c['actor'],c['anchor'],c['offset']
    if (not isinstance(a,str) or not re.fullmatch(r'ACTOR_[A-Z0-9_]+',a) or
            a=='ACTOR_PARTY_LEADER' or a not in ev.get('actors',[])):
        return 'side_stage requires a declared nonleader actor'
    if (not isinstance(p,list) or len(p)!=2 or any(type(v) is not int or not 0<=v<=4095 for v in p)
            or type(d) is not int or not 24<=d<=32 or not d<=p[0]<=4095-d):
        return 'side_stage requires integer anchor and 24..32px offset'
    # Only the source-reviewed northern square corridor is registered.  New
    # scenes need an explicit native anchor/route review, not arbitrary moves.
    if (ev.get('scene'),ev.get('map'),a,p,d)!=('SceneId_NorthroadCaerVareth','Field_FabCaerVareth','ACTOR_CAER_CANDLEKEEPER',[136,120],24):
        return 'side_stage requires its registered scene/map/actor/anchor/offset'
    if 'staging' in ev or 'shots' in ev:
        return 'side_stage is not yet supported by static staging/shot models; native proof required'
    if walkable is not None and not all(walkable(x,p[1]) for x in range(p[0]-d,p[0]+d+1)):
        return 'side_stage corridor crosses blocked terrain'
    return None


def check(ev, vocab=None, msgs=None, flagset=None, walkable=None):
    """Problems with an event, [] when it is sound. `walkable(x, y)` (pixels) is the map's collision."""
    vocab = vocab or vocabulary()
    msgs = msgs if msgs is not None else messages()
    flagset = flagset if flagset is not None else flags()
    out = []
    if not re.fullmatch(r'[A-Z][A-Za-z0-9]*_[A-Za-z0-9_]+', ev.get('name', '')):
        out.append('name must be Scene_Event (a C identifier with the scene prefix)')
    actors = set(ev.get('actors', [])) | {'ACTOR_PARTY_LEADER'}
    for a in sorted(actors, key=str):
        if not isinstance(a, str) or a not in defined_names():
            out.append(f'actor {a} is not defined in the game sources')
    if ev.get('flag') and ev['flag'] not in flagset:
        out.append(f'flag {ev["flag"]} is not in flags.h (add it in your agreed range first)')
    out += _check_beats(ev.get('beats', []), actors, vocab, msgs, walkable, 'beat ')
    if problem := side_stage_problem(ev,walkable):
        out.append(problem)
    if 'environment_cue' in ev:
        cue = ev['environment_cue']
        binding = ENVIRONMENT_CUES.get(cue) if isinstance(cue, str) else None
        if not binding or (ev.get('scene'), ev.get('map')) != binding[:2]:
            out.append('environment cue requires its exact registered scene/map binding')
    if ev.get('scene'):
        if not ev.get('map'):
            out.append('scene binding requires map')
        elif problem := scene_map_problem(ev['map'], ev['scene']):
            out.append(problem)
    if ev.get('movement', 'engine') not in ('engine', 'routed'):
        out.append('movement must be "routed" (or left out for an accepted older plan)')
    if not out:
        legs, unknown = long_legs(ev)
        if not routed(ev):
            out += [f'beat {w}: {a} walks {d:.0f} pixels in one call; from {ENGINE_LEG_LIMIT} the engine teleports it '
                    '(set "movement": "routed")' for w, a, d in legs]
        elif any(len(g) > 8 for g in walk_groups(ev)):
            out.append('at most eight actors walk at once')
    if 'staging' in ev and not out:
        review = review_staging(ev, walkable)
        out += review['problems']
        out += ['staging unverified: ' + x for x in review['unknown']]
    if 'shots' in ev and not out:
        shot = review_shots(ev)
        out += shot['problems']
        out += ['shot unverified: ' + x for x in shot['unknown']]
    for name,c in ev.get('native_motion',{}).items():
        if name not in actors or not isinstance(c,dict) or type(c.get('resource')) is not int or c['resource']<0 or not isinstance(c.get('walk_animations'),list) or not c['walk_animations'] or any(type(i)!=int or not 0<=i<256 for i in c['walk_animations']) or type(c.get('min_distinct_poses')) is not int or not 2<=c['min_distinct_poses']<=32 or type(c.get('min_cycle_frames',60)) is not int or not 24<=c.get('min_cycle_frames',60)<=600:
            out.append(f'invalid native motion contract: {name}')
    if 'native_cuts' in ev:
        from native_continuity import cut_problems
        out += cut_problems(ev['native_cuts'], actors)
    if any(n not in actors for n in ev.get('native_visible',[])):
        out.append('native visible actors must be declared')
    if 'native_stage_intervals' in ev:
        from native_obj_pixels import stage_contract_problems
        out += stage_contract_problems(ev['native_stage_intervals'], set(ev.get('actors', [])))
    if not ev.get('beats'):
        out.append('an event needs at least one beat')
    return out


def routed(ev):
    return ev.get('movement') == 'routed'


def walk_groups(ev):
    def run(beats):
        for b in beats:
            if 'together' in b:
                yield b['together']
            for k in ('yes', 'no') if 'ask' in b else ('then', 'else') if 'when' in b else ():
                yield from run(b.get(k, []))
    return run(ev.get('beats', []))


def long_legs(ev):
    """(legs, unknown): every walk of ENGINE_LEG_LIMIT pixels or more on any branch, and the walks whose start no
    plan position or earlier walk gives. "positions" ({actor: [x, z]}, or staging.positions) supplies the starts."""
    start = {**(ev.get('staging') or {}).get('positions', {}), **ev.get('positions', {})}
    legs, unknown = [], []

    def run(beats, states, where):
        for i, b in enumerate(beats):
            if 'ask' in b or 'when' in b:
                states = [s for k in (('yes', 'no') if 'ask' in b else ('then', 'else')) for s in run(b.get(k, []), [dict(x) for x in states], f'{where}{i}.{k}.')]
            for g in b.get('together', [b] if 'walk' in b else []):
                for pos in states:
                    at, p = pos.get(g['walk']), g['to']
                    if at is None:
                        unknown.append((f'{where}{i}', g['walk']))
                    elif math.dist(at, p) >= ENGINE_LEG_LIMIT:
                        legs.append((f'{where}{i}', g['walk'], math.dist(at, p)))
                    pos[g['walk']] = p
        return states
    run(ev.get('beats', []), [{k: list(v) for k, v in start.items()}], '')
    return sorted(set(legs)), sorted(set(unknown))


def _check_beats(beats, actors, vocab, msgs, walkable, where, depth=0):
    out = []
    for i, b in enumerate(beats):
        if not isinstance(b, dict):
            out.append(f'{where}{i}: beat must be an object'); continue
        kinds = [k for k in BEATS if k in b]
        if not kinds:
            out.append(f'{where}{i}: unknown beat {sorted(b)}'); continue
        if len(kinds) != 1:
            out.append(f'{where}{i}: exactly one beat operation required, got {kinds}'); continue
        kind = kinds[0]
        extra = sorted(set(b) - {kind} - set(OPTIONS[kind]))
        if extra:
            out.append(f'{where}{i}: {kind} has no option {", ".join(map(repr, extra))}; it takes {list(OPTIONS[kind]) or "none"}')
        if kind in ('when', 'set') and b[kind] not in flags():
            out.append(f'{where}{i}: flag {b[kind]!r} is not in flags.h')
        if kind == 'when':
            for k in ('then', 'else'):
                out += _check_beats(b.get(k, []), actors, vocab, msgs, walkable, f'{where}{i}.{k}.', depth+1)
        if kind == 'call' and not re.search(r'^static void '+re.escape(str(b['call']))+r'\(void\)', STORY.read_text(), re.M):
            out.append(f'{where}{i}: {b["call"]!r} is not a function of story_scenes.c')
        if kind == 'song' and b['song'] not in songs():
            out.append(f'{where}{i}: song {b["song"]!r} is not in songs.h')
        if kind == 'jump' and not all(type(b.get(k, 1)) is int and lo <= b.get(k, 1) <= hi for k, lo, hi in (('height', 1, 64), ('frames', 0, 600))):
            out.append(f'{where}{i}: jump height must be 1..64 and frames 0..600')
        for k in ('say', 'face', 'emote', 'walk', 'anim', 'jump'):
            if k in b and b[k] not in actors:
                out.append(f'{where}{i}: actor {b[k]} is not declared in "actors"')
        if 'toward' in b and b['toward'] not in actors:
            out.append(f'{where}{i}: actor {b["toward"]} is not declared in "actors"')
        if kind == 'face' and 'toward' not in b and b.get('dir') not in vocab['facing']:
            out.append(f'{where}{i}: facing {b.get("dir")!r} is not one of {sorted(vocab["facing"])}')
        if kind == 'face' and (type(b.get('frames', 0)) is not int or not 0 <= b.get('frames', 0) <= 600):
            out.append(f'{where}{i}: face frames must be 0..600')
        if kind == 'emote' and b.get('kind') not in vocab['emote']:
            out.append(f'{where}{i}: emote {b.get("kind")!r} is not one of {sorted(vocab["emote"])}')
        if kind == 'anim' and b.get('name') not in vocab['anim']:
            out.append(f'{where}{i}: animation {b.get("name")!r} is not one of {sorted(vocab["anim"])[:12]}...')
        if kind in ('say', 'ask'):
            if not isinstance(b.get('window', 'auto'), str) or b.get('window', 'auto') not in WINDOWS:
                out.append(f'{where}{i}: invalid dialogue window placement')
            if not isinstance(b.get('portrait', 'auto'), str) or b.get('portrait', 'auto') not in PORTRAITS:
                out.append(f'{where}{i}: invalid portrait placement')
        if kind == 'field_message':
            if set(b) != {'field_message'} or not isinstance(b['field_message'], str) or not re.fullmatch(r'Msg\w+', b['field_message']) or (msgs and b['field_message'] not in msgs):
                out.append(f'{where}{i}: field_message requires one existing message identifier (native flags 1)')
        if kind == 'say' and msgs and b.get('msg') not in msgs:
            out.append(f'{where}{i}: message {b.get("msg")} is not in text/en.po (write the line first; dialogue is the author\'s)')
        if kind == 'wait' and not (type(b['wait']) is int and 0 < b['wait'] <= 600):
            out.append(f'{where}{i}: wait must be 1..600 frames')
        if kind == 'walk':
            speed = b.get('speed', 1)
            if type(speed) is not int or not 1 <= speed <= 127:
                out.append(f'{where}{i}: walk speed must be a positive integer in 1..127')
            to = b.get('to')
            if not (isinstance(to, list) and len(to) == 2 and all(type(v) is int for v in to)):
                out.append(f'{where}{i}: walk needs "to": [x, z] in pixels')
            elif walkable and not walkable(*to):
                out.append(f'{where}{i}: {b["walk"]} would end on a blocked cell at {to}')
        if kind == 'camera':
            cam = b['camera']
            if isinstance(cam, dict):
                if set(cam) != {'follow'} or not isinstance(cam['follow'], str) or cam['follow'] not in actors:
                    out.append(f'{where}{i}: camera follow requires one declared actor')
            elif not (cam == 'leader' or (isinstance(cam, list) and len(cam) == 2 and all(type(v) is int for v in cam))):
                out.append(f'{where}{i}: camera is [x, z], "leader", or {{"follow": "ACTOR"}}')
            elif isinstance(cam, list) and (size := getattr(walkable, 'size', None)) and not (0 <= cam[0] <= size[0] and 0 <= cam[1] <= size[1]):
                out.append(f'{where}{i}: camera {cam} is outside the map, {size[0]} x {size[1]} pixels')
        if kind == 'ask':
            if b['ask'] not in actors:
                out.append(f'{where}{i}: actor {b["ask"]} is not declared in "actors"')
            if msgs and b.get('msg') not in msgs:
                out.append(f'{where}{i}: message {b.get("msg")} is not in text/en.po')
            if depth >= 3:
                out.append(f'{where}{i}: questions nest at most three deep'); continue
            for ans in ('yes', 'no'):
                if not isinstance(b.get(ans, []), list):
                    out.append(f'{where}{i}: "{ans}" must be a list of beats')
                else:
                    out += _check_beats(b.get(ans, []), actors, vocab, msgs, walkable, f'{where}{i}.{ans}.', depth + 1)
        if kind == 'together':
            group = b['together']
            if not (isinstance(group, list) and len(group) >= 2 and all(isinstance(g, dict) and 'walk' in g for g in group)):
                out.append(f'{where}{i}: "together" takes two or more walk beats')
            else:
                movers = [g['walk'] for g in group]
                if len(set(movers)) != len(movers):
                    out.append(f'{where}{i}: an actor walks twice in one "together"')
                out += _check_beats(group, actors, vocab, msgs, walkable, f'{where}{i}.together.', depth)
    return out


def review_staging(ev, walkable=None):
    """Opt-in static staging contract: authored pixel anchors, conservative straight-line route samples,
    branch-specific positions, actor clearance, and explicit camera/textbox review rectangles.
    Not an engine pathfinder, sprite extent simulation or native camera proof.
    """
    cfg = ev['staging']; problems = []; unknown = []; npaths = 0
    if not isinstance(cfg, dict):
        return dict(problems=['staging must be an object'], unknown=[], paths=0)
    positions = cfg.get('positions', {})
    actors = set(ev.get('actors', [])) | {'ACTOR_PARTY_LEADER'}
    def point(p):
        return isinstance(p, (list, tuple)) and len(p) == 2 and all(type(x) is int for x in p)
    if not isinstance(positions, dict) or any(a not in actors or not point(p) for a,p in positions.items()):
        return dict(problems=['staging positions must map declared actors to integer pixel pairs'], unknown=[], paths=0)
    clearance = cfg.get('clearance_px', 8)
    if type(clearance) is not int or not 1 <= clearance <= 32:
        return dict(problems=['staging clearance_px must be 1..32'], unknown=[], paths=0)
    if walkable is None:
        unknown.append('no map collision supplied')
    # Explicit safe speaker rectangles (world pixel coordinates) per beat label. No guessed engine projection.
    rects = cfg.get('speaker_safe_rects', {})
    if not isinstance(rects, dict) or any(not isinstance(r,list) or len(r)!=4 or not all(type(v) is int for v in r) or r[0]>=r[2] or r[1]>=r[3] for r in rects.values()):
        return dict(problems=['speaker_safe_rects must be nonempty ordered world-pixel rectangles'], unknown=[], paths=0)
    def motion(g, pos, label):
        a, end = g['walk'], tuple(g['to']); start = pos.get(a)
        if start is None:
            unknown.append(f'{label}: unknown start for {a}'); return None
        steps = max(1, math.ceil(math.dist(start, end)))
        route = [(round(start[0]+(end[0]-start[0])*i/steps), round(start[1]+(end[1]-start[1])*i/steps)) for i in range(steps+1)]
        if walkable:
            bad = next((p for p in route if not walkable(*p)), None)
            if bad is not None: problems.append(f'{label}: {a} route crosses blocked terrain at {bad}')
        return route
    def run(beats, states, prefix=''):
        for i,b in enumerate(beats):
            label = f'{prefix}{i}'; next_states=[]
            for pos in states:
                if 'ask' in b or 'say' in b:
                    actor=b.get('ask',b.get('say')); p=pos.get(actor); r=rects.get(label)
                    if p is None or r is None:
                        unknown.append(f'{label}: missing speaker anchor or reviewed safe rectangle for {actor}')
                    elif not (r[0] <= p[0] < r[2] and r[1] <= p[1] < r[3]):
                        problems.append(f'{label}: speaker {actor} outside declared safe rectangle at {p}')
                if 'ask' in b or 'when' in b:
                    for answer in ('yes','no') if 'ask' in b else ('then','else'):
                        next_states.extend(run(b.get(answer,[]),[dict(pos)],label+'.'+answer+'.'))
                    continue
                if 'walk' in b or 'together' in b:
                    group = b.get('together',[b]); movers={g['walk'] for g in group}; routes={}
                    for g in group:
                        a=g['walk']; route=motion(g,pos,label); routes[a]=route
                        if route is not None:
                            for other, anchor in pos.items():
                                if other not in movers and min(math.dist(p,anchor) for p in route)<clearance:
                                    problems.append(f'{label}: {a} route overlaps stationary {other}'); break
                    # Swept paths crossing is a review failure, even if timing might separate the actors.
                    for a,ar in routes.items():
                        for c,cr in routes.items():
                            if a<c and ar and cr and any(math.dist(p,q)<clearance for p in ar for q in cr):
                                problems.append(f'{label}: parallel routes for {a} and {c} overlap')
                    pos=dict(pos); pos.update({g['walk']:tuple(g['to']) for g in group})
                next_states.append(pos)
            states=list({tuple(sorted(p.items())):p for p in next_states}.values())
        return states
    initial = {a:tuple(p) for a,p in positions.items()}
    for a,p in initial.items():
        if walkable and not walkable(*p): problems.append(f'initial anchor for {a} is blocked at {p}')
    npaths=len(run(ev['beats'],[initial]))
    return dict(problems=sorted(set(problems)),unknown=sorted(set(unknown)),paths=npaths,
                evidence='STATIC authored route/anchor/rectangle checks; native visual and movement review required')


def production_staging_problems(ev):
    """Fail-closed authoring admission for new or reworked moving cutscenes.

    Existing receipts remain historical; this contract cannot certify native
    playback or detect an undeclared character outside the authored cast.
    """
    problems = []
    if not ev.get('scene') or not ev.get('map'):
        problems.append('production staging requires scene and map binding')
    def all_beats(beats):
        for b in beats:
            if not isinstance(b, dict):
                continue
            yield b
            for k in ('yes', 'no', 'then', 'else', 'together'):
                if isinstance(b.get(k), list):
                    yield from all_beats(b[k])
    beats = list(all_beats(ev.get('beats', [])))
    if not any('walk' in b or 'together' in b for b in beats):
        return problems
    if not routed(ev):
        problems.append('production movement requires routed walks')
    cfg = ev.get('staging')
    if not isinstance(cfg, dict):
        return problems + ['production movement requires full-path staging']
    positions = cfg.get('positions')
    if not isinstance(positions, dict):
        return problems + ['production movement requires actor anchors']
    for a in sorted(set(ev.get('actors', [])) | {'ACTOR_PARTY_LEADER'}):
        if a not in positions:
            problems.append('production staging missing actor anchor: ' + a)
    if type(cfg.get('clearance_px')) is not int or not 8 <= cfg['clearance_px'] <= 32:
        problems.append('production staging requires explicit 8..32px actor clearance')
    if any('call' in b for b in beats):
        problems.append('production staging cannot prove positions across opaque calls; audit the called event separately')
    return problems


WINDOWS = {'auto': '', 'above': 'SPEAKER_WINDOW_ABOVE', 'below': 'SPEAKER_WINDOW_BELOW',
           'bottom': 'SPEAKER_WINDOW_BOTTOM_BAND'}
PORTRAITS = {'auto': '', 'left': 'SPEAKER_PORTRAIT_LEFT', 'right': 'SPEAKER_PORTRAIT_RIGHT'}


def speaker(b, kind):
    return ' | '.join(v for v in (b[kind], WINDOWS[b.get('window', 'auto')],
                                 PORTRAITS[b.get('portrait', 'auto')]) if v)


def _c_beat(b, vocab):
    if 'wait' in b:
        return [f'Event_WaitFrames({b["wait"]});']
    if 'field_message' in b:
        return [f'FieldMessage_Show({b["field_message"]}, 1);']
    if 'say' in b:
        return [f'Event_SetMessageId({b["msg"]});', f'Event_ShowMessageAndWait({speaker(b, "say")}, 0);']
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
    if 'ask' in b:
        out = [f'Event_SetMessageId({b["msg"]});', f'Event_OpenMessage({speaker(b, "ask")}, 0);',
               # 0 is Yes (timber_rooms_a.c and every other scene that asks)
               'if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER, 0) == 0) {']
        out += ['  ' + ln for x in b.get('yes', []) for ln in _c_beat(x, vocab)]
        out.append('} else {')
        out += ['  ' + ln for x in b.get('no', []) for ln in _c_beat(x, vocab)]
        out.append('}')
        return out
    if 'together' in b:
        out = []
        for g in b['together']:
            if 'speed' in g:
                out.append(f'Actor_SetSpeed({g["walk"]}, PIXELS({g["speed"]}), PIXELS({g["speed"]}) / 2);')
            out.append(f'Actor_WalkTo({g["walk"]}, {g["to"][0]}, {g["to"][1]});')
        out += [f'Actor_WaitForMoveById({g["walk"]});' for g in b['together']]
        return out
    if 'camera' in b:
        if b['camera'] == 'leader':
            return ['FieldCamera_FollowActor(ACTOR_PARTY_LEADER, 1);']
        if isinstance(b['camera'], dict):
            return [f'FieldCamera_FollowActor({b["camera"]["follow"]}, 1);']
        x, z = b['camera']
        return [f'FieldCamera_MoveWithinMapBounds(PIXELS({x}), -1, PIXELS({z}), 1);', 'FieldCamera_WaitForArrival();']
    raise EventError(f'unknown beat {b}')


BEATS = ('wait', 'field_message', 'say', 'face', 'emote', 'walk', 'anim', 'jump', 'song', 'camera', 'ask', 'together', 'when', 'set', 'call')


def _routes_c(groups):
    """One call for walks that run together; each group is one actor's walks, [(actor, speed, point), ...]."""
    out = ['{', '  static const struct EventforgeWalk walks[] = {']
    for lane in groups:
        out += [f'    {{{a}, {speed}, {int(i + 1 < len(lane))}, 0, {p[0]}, {p[1]}}},' for i, (a, speed, p) in enumerate(lane)]
    return out + ['  };', '  EVENTFORGE_WALK(walks);', '}']


def _routed_beats(beats, vocab):
    """Beats as C with every walk routed. Walks of one actor in a row become one route, so its steps never restart."""
    out, i = [], 0
    while i < len(beats):
        b = beats[i]
        if 'walk' in b:
            lane = []
            while i < len(beats) and beats[i].get('walk') == b['walk']:
                lane.append((b['walk'], beats[i].get('speed', 1), beats[i]['to']))
                i += 1
            out += _routes_c([lane])
            continue
        if 'together' in b:
            out += _routes_c([[(g['walk'], g.get('speed', 1), g['to'])] for g in b['together']])
        elif 'ask' in b:
            ask = _c_beat({**b, 'yes': [], 'no': []}, vocab)
            out += ask[:-2] + ['  ' + ln for ln in _routed_beats(b.get('yes', []), vocab)] + ['} else {']
            out += ['  ' + ln for ln in _routed_beats(b.get('no', []), vocab)] + ['}']
        else:
            out += _c_beat(b, vocab)
        i += 1
    return out


def to_c(ev, vocab=None):
    vocab = vocab or vocabulary()
    if not routed(ev):
        if legs := long_legs(ev)[0]:
            raise EventError(f'beat {legs[0][0]}: a {legs[0][2]:.0f} pixel walk would teleport; set "movement": "routed"')
    lines = []
    if ev.get('doc'):
        lines += [f'/// {ln}' for ln in ev['doc'].splitlines()]
    lines.append('/// Generated by Eventforge (tools/ashfall_devkit/scene/eventforge.py); provisional until a native run.')
    lines.append(f'static void {ev["name"]}(void) {{')
    body = []
    if ev.get('flag'):
        body += [f'if (GameFlag_Get({ev["flag"]}))', '  return;', f'GameFlag_Set({ev["flag"]});']
    body.append('Event_Start();')
    stage=ev.get('side_stage')
    if 'side_stage' in ev:
        if problem := side_stage_problem(ev):raise EventError(problem)
        a=stage['actor']; x,z=stage['anchor']; d=stage['offset']  # at most 32 pixels: within the engine's own reach
        body += [f'Actor_SetSpeed({a}, PIXELS(1), PIXELS(1) / 2);',
                 f'Actor_WalkToAndWait({a}, Actor_GetById(ACTOR_PARTY_LEADER)->x.part.pixel >= {x} ? {x-d} : {x+d}, {z});']
    cue = ev.get('environment_cue')
    if 'environment_cue' in ev:
        binding = ENVIRONMENT_CUES.get(cue) if isinstance(cue, str) else None
        if not binding or (ev.get('scene'), ev.get('map')) != binding[:2]:
            raise EventError('invalid environment cue binding')
        body.append(binding[2] + '(1);')
    if routed(ev):
        body += _routed_beats(ev['beats'], vocab)
    else:
        for b in ev['beats']:
            body += _c_beat(b, vocab)
    if cue is not None:
        body.append(binding[2] + '(0);')
    if stage is not None:
        body.append(f'Actor_WalkToAndWait({a}, {x}, {z});')
        body.append(f'Actor_FaceActor({a}, ACTOR_PARTY_LEADER, 0);')
    body.append('Event_End();      // control and the camera return to the leader')
    lines += ['  ' + ln for ln in body]
    lines.append('}')
    return '\n'.join(lines)


def beat_sheet(ev, pos=None):
    """(lines, frames): a readable timeline and the event's estimated length. Walk time from distance and
    speed; a message counts SAY_FRAMES."""
    pos = {} if pos is None else pos
    t, out = 0, []
    if ev.get('side_stage'):
        stage=ev['side_stage'];out.append(f'   0.0s  {stage["actor"]} stages {stage["offset"]}px away from leader X (native route required)');t+=stage['offset']
    for i, b in enumerate(ev['beats']):
        kind = next(k for k in BEATS if k in b)
        dur = 0
        if kind == 'wait':
            dur = b['wait']; text = f'wait {b["wait"]} frames'
        elif kind == 'field_message':
            dur = SAY_FRAMES; text = f'field message {b["field_message"]}'
        elif kind == 'say':
            dur = SAY_FRAMES; text = f'{b["say"]} says {b["msg"]}'
        elif kind == 'walk':
            a = b['walk']; to = b['to']
            if a in pos:
                dur = math.ceil(math.dist(pos[a], to) / b.get('speed', DEFAULT_SPEED))
            text = f'{a} walks to {to}' + ('' if a in pos else ' (start unknown: not timed)')
            pos[a] = to
        elif kind == 'camera':
            text = ('camera follows ' + b['camera']['follow'] if isinstance(b['camera'], dict) else
                    'camera back to the leader' if b['camera'] == 'leader' else f'camera pans to {b["camera"]}')
        elif kind == 'ask':
            ys, yt = beat_sheet(dict(beats=b.get('yes', [])), dict(pos))
            ns, nt = beat_sheet(dict(beats=b.get('no', [])), dict(pos))
            dur = SAY_FRAMES + max(yt, nt)
            text = f'{b["ask"]} asks {b["msg"]}: yes -> {len(b.get("yes", []))} beats, no -> {len(b.get("no", []))} beats (longer branch timed)'
        elif kind == 'together':
            durs = []
            for g in b['together']:
                a = g['walk']
                durs.append(math.ceil(math.dist(pos[a], g['to']) / g.get('speed', DEFAULT_SPEED)) if a in pos else 0)
                pos[a] = g['to']
            dur = max(durs)
            text = 'together: ' + ', '.join(f'{g["walk"]} to {g["to"]}' for g in b['together'])
        else:
            text = f'{kind} {b[kind]} ' + ' '.join(f'{k}={v}' for k, v in b.items() if k != kind)
        out.append(f'{t / FPS:6.1f}s  {text}')
        t += dur
    if ev.get('side_stage'):
        stage=ev['side_stage'];out.append(f'{t / FPS:6.1f}s  {stage["actor"]} restores original anchor');t+=stage['offset']
    return out, t


def scene_map_problem(label, scene):
    """Bind a plan to the actual gScenes -> gMaps resource, not a guessed map number."""
    sys.path.insert(0, str(ROOT / 'tools' / 'qa' / 'collision'))
    import core
    cm = core.Map(str(ROOT), label)
    name = scene.removeprefix('SceneId_')
    rows = [i for i, names in cm.P.scenes.items() if name in names]
    if len(rows) != 1:
        return f'unknown or ambiguous native scene {scene}'
    if cm.row != rows[0]:
        return f'{scene} uses {cm.P.rows[rows[0]][0]}, not {cm.label}'
    return None


def map_walkable(label):
    sys.path.insert(0, str(ROOT / 'tools' / 'qa' / 'collision'))
    import core
    cm = core.Map(str(ROOT), label)

    def ok(x, z):
        # Off the map the layout buffer still holds cells (state donors, other layers), so the bounds come first.
        if not (cm.x0 <= x < cm.x1 and cm.z0 <= z < cm.z1):
            return False
        g = cm.actor_cell(x, z)
        return g is not None and cm.kind(cm.cell(*g)) != 'blocked'
    ok.size = (cm.x1, cm.z1)
    return ok


STORY = TBS/'src/field/story_scenes.c'
def _story_beats(beats, vocab):
    """Beats for field/story_scenes.c, in the main ROM: the long scenes stand there, not in a room's overlay, and call the event layer from afar."""
    out = []
    for b in beats:
        k = next(x for x in BEATS if x in b)
        if k == 'wait': out.append(f'Event_WaitFramesFar({b["wait"]});')
        elif k == 'say': out.append(f'Story_Say({b["say"]}, {b.get("to", -1)}, {b["msg"]});')
        elif k == 'face': out.append(f'Actor_SetAngleTowardFar({b["face"]}, {b["toward"]}, {b.get("frames", 0)});' if 'toward' in b else f'Actor_ArmCallbackFar({b["face"]}, {vocab["facing"][b["dir"]]}, {b.get("frames", 0)});')
        elif k == 'emote': out.append(f'FieldEffect_SpawnAttachedFar({b["emote"]}, EMOTE_IN_FRONT | {vocab["emote"][b["kind"]]}, 0);')
        elif k == 'walk': out.append(f'Story_Walk({b["walk"]}, {b["to"][0]}, {b["to"][1]});')
        elif k == 'anim': out.append(f'Actor_SetAnimationAndWaitFar({b["anim"]}, {vocab["anim"][b["name"]]});')
        elif k == 'jump': out.append(f'Actor_JumpFar({b["jump"]}, {b.get("height", 6)}, {b.get("frames", 0)});')
        elif k == 'song': out.append(f'Sound_PlaySongFar({b["song"]});')
        elif k == 'set': out.append(f'GameFlag_SetFar({b["set"]});')
        elif k == 'call': out.append(f'{b["call"]}();')
        elif k == 'camera': out += [f'FieldCamera_MoveWithinMapBoundsFar(PIXELS({b["camera"][0]}), -1, PIXELS({b["camera"][1]}), 1);', 'FieldCamera_WaitForArrivalFar();']
        elif k == 'together': out += [f'Actor_ResetAndSetPositionInMode2Far({g["walk"]}, {g["to"][0]}, {g["to"][1]});' for g in b['together']]+[f'Actor_WaitForMoveByIdFar({g["walk"]});' for g in b['together']]
        elif k in ('when', 'ask'):
            yes, no = (('then', 'else') if k == 'when' else ('yes', 'no'))
            if k == 'ask' and 'to' in b: out.append(f'Story_Turn({b["ask"]}, {b["to"]});')
            out.append(f'if (GameFlag_GetFar({b["when"]})) {{' if k == 'when' else f'if (Story_Ask({b["ask"]}, {b["msg"]})) {{')
            out += ['  '+x for x in _story_beats(b.get(yes, []), vocab)]+['} else {']+['  '+x for x in _story_beats(b.get(no, []), vocab)]+['}']
        else: raise EventError(f'{k} is not written for story_scenes.c')
    return out

def acting(ev):
    """What a scene in story_scenes.c must have, found missing in the scene at the gate to Nereth (the author, 24 December 2026): whoever speaks looks at
    whoever is spoken to, who looks back, or the line is marked "away"; and nobody who is there stands through the whole scene like a post."""
    out, speaks, moves = [], set(), {a: 0 for a in ev.get('actors', [])}
    def run(beats, where):
        for i, b in enumerate(beats):
            k = next(x for x in BEATS if x in b)
            if k in ('say', 'ask'): speaks.add(b[k])
            if k in ('say', 'ask') and 'to' not in b and not b.get('away'): out.append(f'{where}{i}: {b[k]} says {b["msg"]} to nobody: give "to", or "away": true')
            for g in b.get('together', [b]):
                for x in ('emote', 'walk', 'anim', 'jump'):
                    if x in g: moves[g[x]] = moves.get(g[x], 0)+1
            for x in ('yes', 'no', 'then', 'else'): run(b.get(x, []), f'{where}{i}.{x}.')
    run(ev.get('beats', []), 'beat '); return out+[f'{a} never moves or shows a feeling' for a, n in moves.items() if not n and a in speaks]

def to_story(ev, source):
    return '\n'.join([f'/* {ev["doc"]} */', f'/* Written by Eventforge from {source}: change the plan and write it again (eventforge.py story PLAN --write). */',
                      f'static void {ev["name"]}(void) {{']+['  '+x for x in _story_beats(ev['beats'], vocabulary())]+['}'])+'\n'

def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv and argv[0] == 'film-dialogue':
        from film_dialogue import main as film_dialogue_main
        return film_dialogue_main(argv[1:])
    if argv and argv[0] == 'flight-continuity':
        from flight_continuity import main as flight_main
        return flight_main(argv[1:])
    if argv and argv[0] == 'acceptance':
        from cinematic_acceptance import main as acceptance_main
        return acceptance_main(argv[1:])
    if argv and argv[0] == 'native':
        from native_cinematic import main as native_main
        return native_main(argv[1:])
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('cmd', choices=['check', 'c', 'shots', 'story']); p.add_argument('event')
    p.add_argument('--write', action='store_true', help='story: write src/field/story_<plan>.inc')
    p.add_argument('--scene',help='Explicit native SceneId binding for historical or production plans')
    p.add_argument('--require-scene-binding',action='store_true',help='Require a native scene and map for production staging')
    p.add_argument('--require-production-staging',action='store_true',help='Require routed movement, all actor anchors and full path clearance for production cutscenes')
    args = p.parse_args(argv)
    ev = json.loads(Path(args.event).read_text())
    if args.scene:
        if ev.get('scene') and ev['scene']!=args.scene:
            print('PROBLEM: explicit scene differs from plan scene');return 1
        ev['scene']=args.scene
    if args.require_scene_binding and not (ev.get('scene') and ev.get('map')):
        print('PROBLEM: production staging requires scene and map binding');return 1
    if args.require_production_staging:
        problems = production_staging_problems(ev)
        if problems:
            print('\n'.join('PROBLEM: ' + x for x in problems)); return 1
    walk = map_walkable(ev['map']) if ev.get('map') else None
    problems = check(ev, walkable=walk)
    if args.cmd == 'story':
        problems += [] if problems else acting(ev)
        if not problems:
            text = to_story(ev, Path(args.event).name); f = STORY.with_name('story_'+Path(args.event).stem.replace('-', '_')+'.inc')
            if args.write: f.write_text(text); print('wrote', f.name)
            else: print(text)
            return 0
    if not problems and not routed(ev):
        for where, a in long_legs(ev)[1]:
            print(f'NOTE: beat {where}: {a} starts from a place this plan does not give ("positions"): '
                  f'{ENGINE_LEG_LIMIT} pixels or more would teleport', file=sys.stderr)
    if problems:
        print('\n'.join('PROBLEM: ' + x for x in problems))
        return 1
    if args.cmd == 'shots':
        if 'shots' not in ev:
            print('PROBLEM: no shot contract'); return 1
        print(json.dumps(review_shots(ev), indent=2)); return 0
    if args.cmd == 'check':
        if 'shots' in ev:
            review = review_shots(ev)
            for path in review['paths']:
                print(f"branch {path['branch']}: {path['modeled_frames']} modeled frames; unmodeled: {path['unmodeled']}")
            print('authored settled-shot geometry ok; native review required')
        else:
            lines, frames = beat_sheet(ev)
            print('\n'.join(lines)); print(f'about {frames / FPS:.1f} s; ok')
    else:
        print(to_c(ev))
    return 0


if __name__ == '__main__':
    sys.exit(main())
