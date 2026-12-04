#!/usr/bin/env python3
"""Report the required-route progress recorded in an mGBA save, read-only.

    python3 tools/qa/route_status.py GAME.sav [--file 0|1|2] [--json]

For each save file it prints the scene the party stands in and, for each
required-route step changed since the genuine base, whether the save shows it
done, pending (armed but not yet won) or not reached. Flag values are read
from games/tbs/include/flags.h by name at run time, so the report cannot
drift from the source. The save is never written.

A step marked "proxy" has no flag of its own; it reports a later flag that
can only be set once the step has been passed.
"""
import argparse, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/ashfall_devkit/runner'))
from save_patch import Sav, flag_get, sb_get  # noqa: E402

# label, done flag, pending flag (or None), note
STEPS = (
    ('Goma Cave bridge guard', 'FLAG_WEYARD_GOMA_BRIDGE_CLEARED', 'FLAG_WEYARD_GOMA_BRIDGE_PENDING', ''),
    ('Bilibin Barricade ambush', 'FLAG_WEYARD_ASH_AMBUSH_DONE', 'FLAG_WEYARD_ASH_AMBUSH_PENDING', ''),
    ('Tret beaten', 'FLAG_TRET_DEFEATED', None, ''),
    ('Tret root defense', 'FLAG_KOLIMA_CURSE_LIFTED', 'FLAG_WEYARD_TRET_ROOTS_PENDING', 'done = curse lifted'),
    ('Mercury Lighthouse channels', 'FLAG_MERCURY_LIGHTHOUSE_CHANNELS_OPEN', None, ''),
    ('Mercury Lighthouse lit', 'FLAG_MERCURY_LIGHTHOUSE_LIT', None, ''),
    ('Altin Hydros statues', 'FLAG_HYDROS_STATUES_DEFEATED', None, ''),
    ('Altin Remnants', 'FLAG_WEYARD_ALTIN_REMNANTS_CLEARED', 'FLAG_WEYARD_ALTIN_REMNANTS_PENDING', ''),
    ('Altin Peak (all water beasts)', 'FLAG_ALTIN_PEAK_LIFTING_GEM', None, 'proxy: Lifting Gem'),
    ('Lamakan trail guard', None, 'FLAG_WEYARD_LAMAKAN_TRAIL_GUARD', 'no done flag; clear after a win'),
    ('Altmiller Cave', 'FLAG_ALTMILLER_CAVE_MYSTIC_DRAUGHT', None, 'proxy: Mystic Draught'),
    ('Gondowan dispatch', 'FLAG_WEYARD_GONDOWAN_DISPATCH_SENT', 'FLAG_WEYARD_GONDOWAN_DISPATCH_PENDING', ''),
)
# Author-retired flags: a save showing any of these set is suspect.
RETIRED = (0x884, 0x885, 0x886)


def flag_values(root=ROOT):
    text = (root / 'games/tbs/include/flags.h').read_text(encoding='utf-8')
    return {n: int(v, 16) for n, v in re.findall(r'^#define\s+(FLAG_\w+)\s+(0x[0-9a-fA-F]+)\b', text, re.M)}


def scene_names(root=ROOT):
    text = (root / 'games/tbs/src/field/scenes.s').read_text(encoding='utf-8')
    start = text.index('gScenes:') if 'gScenes:' in text else 0
    return re.findall(r'^\s*scene\s+(\w*)\s*,', text[start:], re.M)


def report(buf, flags, scenes):
    def get(name):
        if name is None: return None
        if name not in flags: raise KeyError(f'{name} is not defined in flags.h')
        return flag_get(buf, flags[name])
    steps = []
    for label, done, pending, note in STEPS:
        d, p = get(done), get(pending)
        if d: state = 'done'
        elif p: state = 'pending'
        elif done is None: state = 'not armed'
        else: state = 'not reached'
        steps.append(dict(step=label, state=state, note=note))
    sid = sb_get(buf, 'sceneId')
    scene = scenes[sid] if 0 <= sid < len(scenes) and scenes[sid] else f'scene {sid}'
    retired = [hex(f) for f in RETIRED if flag_get(buf, f)]
    return dict(scene=scene, entrance=sb_get(buf, 'entrance'), steps=steps, retiredFlagsSet=retired)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('sav'); ap.add_argument('--file', type=int, choices=(0, 1, 2))
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args(argv)
    sav = Sav(Path(a.sav).read_bytes())
    flags, scenes = flag_values(), scene_names()
    out = {}
    for f in ([a.file] if a.file is not None else (0, 1, 2)):
        try: out[f] = report(sav.buffer(f), flags, scenes)
        except KeyError as e:
            if a.file is not None or 'record' not in str(e): raise
    if not out: print('No save file found in this image.', file=sys.stderr); return 1
    if a.json: print(json.dumps(out, indent=2)); return 0
    for f, r in out.items():
        print(f'File {f + 1}: {r["scene"]} (entrance {r["entrance"]})')
        for s in r['steps']:
            print(f'  {s["state"]:<12} {s["step"]}' + (f'  [{s["note"]}]' if s['note'] else ''))
        if r['retiredFlagsSet']: print(f'  WARNING retired flags set: {", ".join(r["retiredFlagsSet"])}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
