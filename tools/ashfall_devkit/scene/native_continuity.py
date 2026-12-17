"""Every-frame continuity of actors and camera through a whole native event.

The older reviews ask whether a walk looks like a walk (gait_review) and where actors stand while a line is read
(review). Neither measures how far an actor moved between two frames, so a teleport passed both: it was one
"moving" sample, too short a run to judge, and the positions before and after it were right.

This asks about every pair of consecutive frames, walks and what lies between them alike. Rejected, when the actor
could be seen before or after: a step longer than its speed allows; a sprite that moves on screen without its actor;
an actor that appears or disappears; a walker that slides without stepping, steps without moving, or has a target and
does not get nearer. A camera step beyond its speed is rejected always. Gaps between samples, or a capture that does
not hold the event from before its start to after its end, leave the result unresolved: unseen frames prove nothing.

A plan may allow a deliberate cut: "native_cuts": [{"actor": NAME or "camera", "first": F, "last": F, "reason": "..."}].
"""
import math

SLACK = 1.0          # pixels a frame over the speed limit: rounding, and the limit changing between two samples
RISE = 8.0           # pixels of height in one frame: half a map cell, more than any walked slope gives
SPRITE_SLACK = 4     # screen pixels: the projection truncates, and shows the camera a frame late
HOLD = 12            # frames of sliding, marking time or standing still with a target before it is a defect
WALK, EVENT_FLAG = 2, 0x104


def cut_problems(cuts, actors):
    if not isinstance(cuts, list):
        return ['native_cuts must be a list']
    return [f'native_cuts {i}: needs a declared actor or "camera", first <= last and a reason' for i, c in enumerate(cuts)
            if not (isinstance(c, dict) and set(c) == {'actor', 'first', 'last', 'reason'} and
                    c['actor'] in set(actors) | {'camera'} and type(c['first']) is int and type(c['last']) is int and
                    c['first'] <= c['last'] and str(c['reason']).strip())]


def in_view(s, a, margin=12):
    """Is the actor drawn? From the camera, 96 pixels down the screen: a sprite's own place goes stale off screen."""
    if not a or a.get('kind', 0) == 0:
        return False
    (x, y, z), (cx, cy, cz) = a['xyz'], s['camera_xyz']
    across, down = x - cx + 120, (z - y) - (cz - cy) + 96
    return -margin < across < 240 + margin and -margin < down < 160 + 2 * margin


def _flat(p, q):
    return math.hypot(p[0] - q[0], p[2] - q[2])


def review(samples, names, cuts=()):
    results = {n: dict(problems=[], notes=[], largest_step=0.0, largest_step_frame=None) for n in [*names, 'camera']}
    unresolved = []

    def allowed(name, frame):
        return any(c['actor'] == name and c['first'] <= frame <= c['last'] for c in cuts)

    def bad(name, frame, kind, text):
        row = dict(frame=frame, kind=kind, detail=text)
        results[name]['notes' if allowed(name, frame) else 'problems'].append(row)

    gaps = [(a['frame'], b['frame']) for a, b in zip(samples, samples[1:]) if b['frame'] != a['frame'] + 1]
    if gaps:
        unresolved.append(f'{len(gaps)} gaps between samples, first {gaps[0]}: capture with --stride 1')
    running = [bool(s.get('event_running')) for s in samples]
    if not any(running):
        unresolved.append('no event was running in the capture')
    elif running[0] or running[-1]:
        unresolved.append('the capture must begin before the event and end after it')
    if any('camera_limit' not in s for s in samples):
        unresolved.append('camera speed was not sampled')

    held = {n: dict(slide=0, mark=0, stuck=0) for n in names}
    pairs = [(a, b) for a, b in zip(samples, samples[1:]) if b['frame'] == a['frame'] + 1]
    camera_steps = {}
    settled = {n: 0 for n in names}                      # frames in view so far: a sprite entering is placed late
    for a, b in pairs:
        f = b['frame']
        step = _flat(a['camera_xyz'], b['camera_xyz']); camera_steps[f] = step
        c = results['camera']
        if step > c['largest_step']:
            c.update(largest_step=round(step, 3), largest_step_frame=f)
        if 'camera_limit' in a and step > max(a['camera_limit'], b.get('camera_limit', 0)) + SLACK:
            bad('camera', f, 'camera cut', f'{step:.1f} pixels in one frame')
        for n in names:
            x, y, r, h = a['actors'].get(n), b['actors'].get(n), results[n], held[n]
            both = in_view(a, x), in_view(b, y)
            seen = any(both)
            settled[n] = settled[n] + 1 if all(both) else 0
            shown = [bool(v) and v.get('kind', 0) != 0 for v in (x, y)]
            if shown[0] != shown[1]:
                if both[0 if shown[0] else 1]:
                    bad(n, f, 'disappears' if shown[0] else 'appears', 'in view, between two frames')
                h.update(slide=0, mark=0, stuck=0)
                continue
            if not all(shown):
                continue
            step = _flat(x['xyz'], y['xyz'])
            if step > r['largest_step']:
                r.update(largest_step=round(step, 3), largest_step_frame=f)
            if 'speed_limit' not in x or 'speed_limit' not in y:
                unresolved.append(n + ': speed was not sampled')
                continue
            limit = max(x['speed_limit'], y['speed_limit'], math.hypot(*x['velocity'][::2])) + SLACK
            if step > limit:
                where = f'{step:.1f} pixels in one frame, {x["xyz"][0]:.0f},{x["xyz"][2]:.0f} to {y["xyz"][0]:.0f},{y["xyz"][2]:.0f}'
                if seen:
                    bad(n, f, 'teleport', where)
                else:
                    r['notes'].append(dict(frame=f, kind='moved off screen', detail=where))
            rise = abs(x['xyz'][1] - y['xyz'][1])
            if seen and rise > max(RISE, abs(x['velocity'][1]) + abs(y['velocity'][1]) + SLACK):
                bad(n, f, 'height jump', f'{rise:.1f} pixels in one frame')
            if settled[n] > 3 and x.get('sprite_rect') and y.get('sprite_rect'):
                p, q = x['sprite_rect'], y['sprite_rect']
                # The middle of the sprite: a change of drawn size is not a move.
                sprite = math.hypot((q[0] + q[2] - p[0] - p[2]) / 2, (q[1] + q[3] - p[1] - p[3]) / 2)
                if sprite > step + rise + max(camera_steps[f], camera_steps.get(f - 1, camera_steps[f])) + SPRITE_SLACK:
                    bad(n, f, 'sprite jump', f'{sprite:.1f} pixels on screen while its actor moved {step:.1f}')
            walking = (y.get('animation') or {}).get('number') == WALK
            known = y.get('animation') is not None
            grounded = y['velocity'][1] == 0
            far = y.get('target') and _flat((*y['target'], 0)[:3], y['xyz']) > 2
            for key, now, kind in (('slide', known and seen and grounded and step >= .5 and not walking, 'slides without stepping'),
                                   ('mark', known and seen and walking and step < .05 and not far, 'steps without moving'),
                                   ('stuck', bool(far) and step < .05 and not y.get('paused'), 'has a target and does not move')):
                h[key] = h[key] + 1 if now else 0
                if h[key] == HOLD:
                    bad(n, f, kind, f'for {HOLD} frames or more')
    for r in results.values():
        r['status'] = 'rejected' if r['problems'] else 'unresolved' if unresolved else 'continuous'
    return dict(status='rejected' if any(r['problems'] for r in results.values()) else 'unresolved' if unresolved else 'continuous',
                frames=len(samples), pairs=len(pairs), unresolved=sorted(set(unresolved)), actors=results,
                scope='the sampled route of one native run; art, timing and other branches need their own review')
