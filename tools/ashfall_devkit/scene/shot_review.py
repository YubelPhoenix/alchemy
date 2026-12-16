"""Conservative, authored camera-relative staging model, not an engine renderer.

Each reviewed beat supplies a safe rectangle and optional obscuring rectangles
relative to its settled camera target. Actor bounds include the whole authored
sprite extent, including any known elevation offset. No inferred viewport,
engine clamping, textbox dimensions, sprite priority or timing is claimed.
Opt-in swept walk reviews use conservative world-space envelopes; they do not
assume simultaneous actors move at the same speed or that a following camera
settles instantly. Camera pans themselves still require native footage.
"""
import math

LEADER = 'ACTOR_PARTY_LEADER'
MAX_STATES = 256


def point(v):
    return isinstance(v, (list, tuple)) and len(v) == 2 and all(type(x) is int for x in v)


def rect(v):
    return (isinstance(v, list) and len(v) == 4 and all(type(x) is int for x in v)
            and v[0] < v[2] and v[1] < v[3])


def camera(v, actors):
    if v == 'leader':
        return LEADER
    if point(v):
        return tuple(v)
    if isinstance(v, dict) and set(v) == {'follow'} and isinstance(v['follow'], str) and v['follow'] in actors:
        return v['follow']
    raise ValueError('invalid camera target')


def intersects(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def contains(a, b):
    return a[0] <= b[0] and a[1] <= b[1] and a[2] >= b[2] and a[3] >= b[3]


def swept_box(bounds, start, end):
    """Union of translated sprite rectangles along an authored straight segment."""
    return [bounds[0]+min(start[0],end[0]), bounds[1]+min(start[1],end[1]),
            bounds[2]+max(start[0],end[0]), bounds[3]+max(start[1],end[1])]


def relative_envelope(box, start, end):
    # Independent extremes: conservative even for asynchronous camera following.
    return [box[0]-max(start[0],end[0]), box[1]-max(start[1],end[1]),
            box[2]-min(start[0],end[0]), box[3]-min(start[1],end[1])]


def review_shots(ev):
    problems, unknown, reviewed, paths = [], [], [], []
    def result():
        return dict(problems=sorted(set(problems)), unknown=sorted(set(unknown)),
                    reviewed=reviewed, paths=paths,
                    evidence='STATIC authored settled and opt-in swept camera-relative geometry; native footage required')
    cfg = ev.get('shots'); staging = ev.get('staging', {})
    actors = set(ev.get('actors', [])) | {LEADER}
    try:
        if not isinstance(cfg, dict) or not isinstance(staging, dict):
            raise ValueError('shots requires an object and staging positions')
        positions = staging.get('positions', {})
        bounds = cfg.get('actor_bounds', {})
        shots = cfg.get('beats', {})
        require_motion = cfg.get('require_motion', False)
        if type(require_motion) is not bool:
            raise ValueError('shots.require_motion must be boolean')
        if not isinstance(positions, dict) or any(a not in actors or not point(p) for a,p in positions.items()):
            raise ValueError('invalid shot actor positions')
        if not isinstance(bounds, dict) or any(a not in actors or not rect(r) for a,r in bounds.items()):
            raise ValueError('invalid actor bounds')
        if not isinstance(shots, dict):
            raise ValueError('shots.beats must be an object')
        for label, spec in shots.items():
            if not isinstance(spec, dict) or not rect(spec.get('safe_rect')):
                raise ValueError(f'{label}: invalid shot safe_rect')
            if type(spec.get('swept', False)) is not bool:
                raise ValueError(f'{label}: swept must be boolean')
            required = spec.get('visible', [])
            occluders = spec.get('occluders', [])
            if not isinstance(required, list) or not all(isinstance(a, str) and a in actors for a in required):
                raise ValueError(f'{label}: invalid visible actors')
            if not isinstance(occluders, list) or not all(rect(r) for r in occluders):
                raise ValueError(f'{label}: invalid occluders')
            if not isinstance(spec.get('window'), str) or spec['window'] not in ('none','auto','above','below','bottom'):
                raise ValueError(f'{label}: explicit reviewed window placement required')
        cam = camera(cfg.get('initial_camera', 'leader'), actors)
    except (ValueError, TypeError) as e:
        problems.append(str(e)); return result()
    seen = set()
    def run(beats, states, prefix=''):
        for i,b in enumerate(beats):
            label = f'{prefix}{i}'; next_states=[]
            for pos, target, route, speeds, frames, missing in states:
                pos, speeds = dict(pos), dict(speeds)
                start_pos = dict(pos)
                moving = {g['walk'] for g in b.get('together',[b])} if 'walk' in b or 'together' in b else set()
                missing = set(missing)
                if 'camera' in b:
                    target = camera(b['camera'], actors); missing.add('camera settling')
                if 'walk' in b or 'together' in b:
                    durations=[]
                    for g in b.get('together',[b]):
                        a = g['walk']; dest=tuple(g['to'])
                        if 'speed' in g: speeds[a]=g['speed']
                        if a not in pos or a not in speeds:
                            missing.add(f'{label}: unknown movement start/speed for {a}')
                        else: durations.append(math.ceil(math.dist(pos[a],dest)/speeds[a]))
                        pos[a]=dest
                    frames += max(durations, default=0)
                if 'wait' in b: frames += b['wait']
                if 'face' in b: frames += b.get('frames',0)
                if 'anim' in b or 'emote' in b or 'jump' in b: missing.add(f'{label}: animation duration')
                dialogue = 'say' in b or 'ask' in b or 'field_message' in b
                if dialogue: missing.add(f'{label}: player dialogue time')
                spec = shots.get(label)
                if require_motion and moving and (spec is None or not spec.get('swept')):
                    unknown.append(f'{label}: missing swept movement shot review')
                if dialogue and spec is None:
                    unknown.append(f'{label}: missing dialogue shot review')
                if spec is not None:
                    seen.add(label)
                    expected=b.get('window','auto') if dialogue else 'none'
                    if spec['window'] != expected: problems.append(f'{label}: reviewed window differs from authored beat')
                    required=set(spec.get('visible',[]))
                    if dialogue: required.add(b.get('say', b.get('ask')))
                    swept = spec.get('swept', False)
                    if swept and not moving:
                        problems.append(f'{label}: swept review requires a walk beat')
                    if swept and not moving <= required:
                        problems.append(f'{label}: swept review must include all moving actors')
                    if not required: problems.append(f'{label}: shot must name at least one visible actor')
                    center = pos.get(target) if isinstance(target,str) else target
                    boxes={}; world_boxes={}
                    start_center = start_pos.get(target) if isinstance(target,str) else target
                    for a in sorted(required):
                        if center is None or a not in pos or a not in bounds:
                            unknown.append(f'{label}: unknown camera, anchor or full bounds for {a}'); continue
                        x,z=pos[a]; dx=x-center[0]; dz=z-center[1]; r=bounds[a]
                        box=[r[0]+dx,r[1]+dz,r[2]+dx,r[3]+dz]
                        if swept:
                            if a not in start_pos or start_center is None:
                                unknown.append(f'{label}: unknown swept start for {a}'); continue
                            world_boxes[a]=swept_box(r,start_pos[a],pos[a])
                            box=relative_envelope(world_boxes[a],start_center,center)
                        boxes[a]=box
                        if not contains(spec['safe_rect'],box): problems.append(f'{label}: full bounds of {a} outside safe shot')
                        if any(intersects(box,o) for o in spec.get('occluders',[])):
                            problems.append(f'{label}: {a} intersects reviewed occluder')
                    collision_boxes = world_boxes if swept else boxes
                    for a in collision_boxes:
                        for c in collision_boxes:
                            if a<c and intersects(collision_boxes[a],collision_boxes[c]): problems.append(f'{label}: visible actors {a} and {c} overlap')
                    receipt=dict(beat=label, branch=route, camera=center, boxes=boxes)
                    if swept: receipt.update(swept=True, start_camera=start_center, world_envelopes=world_boxes)
                    reviewed.append(receipt)
                state=(pos,target,route,speeds,frames,missing)
                if 'ask' in b:
                    for answer in ('yes','no'):
                        next_states.extend(run(b.get(answer,[]),[(pos,target,route+[label+'.'+answer],speeds,frames,missing)],label+'.'+answer+'.'))
                else: next_states.append(state)
                if len(next_states)>MAX_STATES: raise ValueError('shot branch budget exceeded; split scene review')
            states=next_states
        return states
    try:
        for pos,target,route,speeds,frames,missing in run(ev['beats'],[(positions,cam,[],{},0,set())]):
            paths.append(dict(branch=route, modeled_frames=frames, unmodeled=sorted(missing),
                              final_camera=target, final_positions=pos))
    except (ValueError, TypeError, KeyError) as e:
        problems.append(str(e))
    for label in sorted(set(shots)-seen): problems.append(f'{label}: unused shot review')
    return result()
