#!/usr/bin/env python3
"""Check every mechanism state of a map, not only its default.

    python3 tools/qa/collision/mechanism_states.py [--out DIR] [--scene AqueductGallery ...]

Ashfall's map mechanisms (drained channels, opened gates, released wards)
copy rows of staging cells into the visible map: a scene source includes a
`*_strips.inc` of `{x, y, width, dx, dy}` runs and, when the scene loads,
re-applies each run whose flags are set (`if (X_IS(Scene) && GameFlag_Get(F))
Apply(sRun)`). This tool reads both from source (no hand-kept list),
enumerates every combination of the flags a scene tests, applies the runs in
source order exactly as MapGrid_CopyMetatileCellsRect does (metatile,
behavior and shape), and for each state reports:

ERRORS (exit 1): a run outside the 128x128 grid, copied onto cells outside the
  map's visible bounds, or from a cell with no valid metatile or shape.
WARNINGS: an entrance unreachable from the first entrance in that state
  (static terrain model: sim.reach), and cells whose picture changed but not
  their collision, or their collision but not their picture (a drained
  channel still blocking, a wall drawn over a walkable cell).
It also renders each state side by side for review. Static only: it cannot
see event-driven actor changes, and a reachable cell is not an emulator pass
(traverse and the runner give that evidence).
"""
import argparse, itertools, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / 'map_graphics'))
import core, sim  # noqa: E402

SCENE_DIR = 'games/tbs/src/scene'


def strip_arrays(text):
    out = {}
    for name, body in re.findall(r'struct\s+\w+\s+(s\w+)\[\]\s*=\s*\{(.*?)\n\};', text, re.S):
        runs = [tuple(map(int, r)) for r in re.findall(r'\{\s*(-?\d+),\s*(-?\d+),\s*(-?\d+),\s*(-?\d+),\s*(-?\d+)\s*\}', body)]
        out[name] = [r for r in runs if r[0] >= 0]
    return out


def restore_rules(text, arrays):
    """[(scene, [(flag, wanted)], array)] from the scene-load restore code, in source order."""
    rules = []
    for line in text.splitlines():
        scenes = re.findall(r'\b\w+_IS\((\w+)\)', line)
        if not scenes or 'Apply(' not in line:
            continue
        scene = scenes[0]
        for cond, name in re.findall(r'if\s*\(([^{};]*?)\)\s*Apply\((s\w+)\)', line):
            if name in arrays:
                flags = [(f, neg != '!') for neg, f in re.findall(r'(!?)\s*GameFlag_Get\((FLAG_\w+)\)', cond)]
                rules.append((scene, flags, name))
        if re.search(r'_IS\(' + scene + r'\)\s*\)\s*\{', line):
            pass
    return rules


def states(rules):
    flags = sorted({f for _, fl, _ in rules for f, _ in fl})
    seen = {}
    for values in itertools.product((False, True), repeat=len(flags)):
        env = dict(zip(flags, values))
        applied = tuple(name for _, fl, name in rules if all(env[f] == want for f, want in fl))
        seen.setdefault(applied, {f: v for f, v in env.items()})
    return [dict(flags=env, runs=list(applied)) for applied, env in seen.items()]


def apply_runs(cells, arrays, names):
    cells = list(cells); errors = []
    for name in names:
        for sx, sy, n, dx, dy in arrays[name]:
            if not (0 <= sx and sx + n <= 128 and 0 <= sy < 128 and 0 <= dx and dx + n <= 128 and 0 <= dy < 128):
                errors.append(f'{name}: run {sx},{sy} x{n} -> {dx},{dy} leaves the 128x128 grid'); continue
            cells[dy * 128 + dx:dy * 128 + dx + n] = cells[sy * 128 + sx:sy * 128 + sx + n]
    return cells, errors


def map_for(root, scene):
    folder = root / 'games/tbs/src/map' / ('map_editor_' + scene.lower())
    return folder.name if folder.is_dir() else None


def label_for(project, folder):
    """The map row label whose assembly lives in the folder (labels need not match folder names)."""
    hits = {label for label, (rel, _) in project.headers.items() if Path(rel).parent.name == folder}
    rows = [project.rows[i][0] for i in range(len(project.rows)) if project.rows[i][0] in hits]
    return rows[0] if rows else None


def regions(d):
    """Grid rectangles each visible layer draws: layer 0 holds collision."""
    hd = d['header']; w, h = (hd[2] - hd[0] + 1) // 2, (hd[3] - hd[1] + 1) // 2
    out = []
    for li in range(3):
        if hd[4 + li]:
            ox, oy = d['layers'][li][:2]
            out.append((li, (ox + hd[0]) // 2, (oy + hd[1]) // 2, w, h))
    return out


def check_scene(root, src, scene, rules, arrays, out):
    folder = map_for(root, scene)
    if folder is None:
        return dict(scene=scene, skipped='no map folder found for the scene')
    import viewer
    label = label_for(viewer.Project(root), folder)
    if label is None:
        return dict(scene=scene, skipped=f'no map row for {folder}')
    m = core.Map(root, label)
    base = list(m.d['cells'])
    areas = regions(m.d)
    def layer_of(x, z):
        return next((li for li, x0, z0, w, h in areas if x0 <= x < x0 + w and z0 <= z < z0 + h), None)
    lower = scene[0].lower() + scene[1:]
    try:
        entrances = sim.parse_entrances(root, src.relative_to(root), lower + 'Entrances')
    except SystemExit:
        entrances = []
    starts = [m.actor_cell(*e['pixel']) for e in entrances]
    report = dict(scene=scene, map=folder, source=str(src.relative_to(root)), states=[])
    images = []
    for st in states([r for r in rules if r[0] == scene]):
        cells, errors = apply_runs(base, arrays, st['runs'])
        changed = [i for i in range(len(cells)) if cells[i] != base[i]]
        for i in changed:
            x, z = i % 128, i // 128
            p, b, s = cells[i]
            if layer_of(x, z) is None:
                errors.append(f'cell {x},{z} changed outside every drawn layer')
            if (p & 4095) >= len(m.d['mt']) or s >= len(m.d['shapes']):
                errors.append(f'cell {x},{z} has no valid metatile or shape after the change')
        warnings = []
        for i in changed:
            if layer_of(i % 128, i // 128) != 0:
                continue  # upper layers are pictures only
            (p0, b0, s0), (p1, b1, s1) = base[i], cells[i]
            # The picture at this screen position is every drawn layer's cell there.
            x, z = i % 128, i // 128
            _, cx, cz, _, _ = areas[0]
            stack = [((z - cz + z0) % 128) * 128 + (x - cx + x0) % 128 for _, x0, z0, _, _ in areas]
            art = any((base[j][0] & 4095) != (cells[j][0] & 4095) for j in stack)
            col = (b0, s0) != (b1, s1)
            if art != col:
                warnings.append(f"cell {i % 128},{i // 128}: {'picture' if art else 'collision'} changed without the "
                                f"{'collision' if art else 'picture'}")
        m.cells = m.d['cells'] = cells
        reached = set()
        if starts and starts[0] is not None:
            reached, _ = sim.reach(m, [starts[0]])
            for e, c in zip(entrances, starts):
                if c is not None and c not in reached:
                    warnings.append(f"entrance {e['name']} unreachable from {entrances[0]['name']}")
        name = '+'.join(st['runs']) or 'default'
        report['states'].append(dict(state=name, flags=st['flags'], changed_cells=len(changed),
                                     reachable_cells=len(reached), errors=errors, warnings=warnings[:40],
                                     warning_count=len(warnings)))
        if out:
            im, *_ = m.P.render_detailed(m.row, scene_data=m.d)
            images.append((name, im))
    m.cells = m.d['cells'] = base
    if out and images:
        from PIL import Image, ImageDraw
        w = max(i.width for _, i in images); h = max(i.height for _, i in images)
        sheet = Image.new('RGB', (w * len(images), h + 14), (24, 24, 24)); d = ImageDraw.Draw(sheet)
        for n, (name, im) in enumerate(images):
            sheet.paste(im.convert('RGB'), (n * w, 14)); d.text((n * w + 2, 1), name[:60], fill=(255, 230, 0))
        out.mkdir(parents=True, exist_ok=True)
        sheet.save(out / f'{scene}-states.png', optimize=True)
        report['review_sheet'] = f'{scene}-states.png'
    return report


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', type=Path, default=core._find_root())
    ap.add_argument('--scene', nargs='*'); ap.add_argument('--out', type=Path)
    a = ap.parse_args(argv)
    root = Path(a.root)
    results, errors = [], 0
    for inc in sorted((root / SCENE_DIR).glob('*_strips.inc')):
        users = [p for p in (root / SCENE_DIR).glob('*.c') if f'"{inc.name}"' in p.read_text(errors='replace')]
        for src in users:
            text = src.read_text(errors='replace')
            arrays = {}
            for name in re.findall(r'#include\s+"(\w+_strips\.inc)"', text):
                arrays.update(strip_arrays((root / SCENE_DIR / name).read_text()))
            rules = restore_rules(text, arrays)
            for scene in dict.fromkeys(r[0] for r in rules):
                if a.scene and scene not in a.scene:
                    continue
                if any(r.get('scene') == scene for r in results):
                    continue
                r = check_scene(root, src, scene, rules, arrays, a.out)
                results.append(r)
                for st in r.get('states', []):
                    errors += len(st['errors'])
                    for e in st['errors']: print(f"ERROR {scene} [{st['state']}]: {e}")
                    for w in st['warnings'][:5]: print(f"WARN  {scene} [{st['state']}]: {w}")
                print(f"{scene}: {len(r.get('states', []))} states" + (f" ({r['skipped']})" if 'skipped' in r else ''))
    if a.out:
        a.out.mkdir(parents=True, exist_ok=True)
        (a.out / 'mechanism-states.json').write_text(json.dumps(results, indent=1) + '\n')
    print(f'-- {len(results)} scenes, {errors} errors (static terrain model; not emulator evidence)')
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
