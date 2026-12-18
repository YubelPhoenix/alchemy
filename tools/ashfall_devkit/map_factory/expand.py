#!/usr/bin/env python3
"""Safe expansion of existing maps: add rooms or areas in a map's unused void without moving anything.

    python3 expand.py plan  SPEC.json [--preview PNG] [--json FILE]     impact report + before/after; writes nothing
    python3 expand.py apply SPEC.json                                   writes map.txt/metatiles/shapes, journaled
    python3 expand.py undo  JOURNAL.json

SPEC: {"map": "map_editor_kalaysurveyexcavationoriginal",
       "place": [{"copy": [x, y, w, h], "at": [x, y]}            a rectangle of the same map (same art), or
                 {"library": "vale_interior", "prefab": "room_study", "at": [x, y]}],   a Map Factory prefab
       "door": {"from": 7, "to": 8}?,                  optional: give the placed copy's trigger 7 the new id 8
       "allow_touching": false}

Nothing existing moves: the map keeps its bounds and layer windows, so every entrance, actor, camera box,
trigger and script coordinate stays valid. The plan refuses (status `blocked`) when:
  - a target cell is not void (the map's commonest ground-layer picture, a wall, nothing drawn above);
  - an entrance, actor or scripted waypoint of any scene on this map, a treasure spot, or a numeric
    MapGrid_AnimateCells/SetCell call in those scenes' code falls inside the target (in cells, or in
    8-pixel tiles, both read conservatively);
  - the map writes `fff` placeholder cells (an edit would renumber every later placeholder) or has a
    packing patch;
  - the placed walkable ground would touch existing walkable ground (a hole between areas) unless
    allow_touching; a new trigger id would collide with one the map already uses;
  - a prefab's tileset differs from the map's.
The metatile and shape tables only grow (rows appended, deduplicated by content). Scene wiring for the new
area (its entrance and exit rows) is printed as a suggestion, not written: the scene is approved content.
Evidence is STATIC; enter the new area in the emulator before accepting it.
"""
import argparse, hashlib, json, os, re, sys, time  # noqa: E401
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mapfab  # noqa: E402

ROOT = mapfab.ROOT
sys.path.insert(0, str(ROOT / 'tools/qa/collision'))


def target(spec, root=None):
    if root is not None:
        mapfab.ROOT = Path(root); mapfab._PROJECT = None; mapfab.Source._cache.clear()
    return mapfab.Source.get(spec['map'])


def void_map(s):
    dom = Counter(s.cell(0, x, y)[0] & 4095 for y in range(s.H) for x in range(s.W)).most_common(1)[0][0]
    def void(x, y):
        c = s.cell(0, x, y)
        return (c[0] & 4095) == dom and c[1] == mapfab.MB_WALL and all(s.transparent(li, s.cell(li, x, y)[0] & 4095) for li in (1, 2))
    return void


def walkable(c, shapes):
    return c[1] != mapfab.MB_WALL and ((shapes[c[2]][0] & 15) in (0, 14, 15))


ARG = r'(?:[^,()]|\((?:[^()]|\([^()]*\))*\))+'     # one macro argument, parentheses allowed (IF_FLAG_SET(...))


def parse_actor_rows(body):
    """(sprite, x, z) of every row of an ActorTemplate table, whatever its condition or movement macro."""
    pat = r'\{\s*(SPRITE_\w+)\s*,\s*' + ARG + r'\s*,\s*' + ARG + r'\s*,\s*PIXELS\((-?\d+)\)\s*,\s*' + ARG + r'\s*,\s*PIXELS\((-?\d+)\)'
    return [(m[1], int(m[2]), int(m[3])) for m in re.finditer(pat, body)]


def guarded_table_names(text, scene, ctype):
    """Resolve simple scene-specific helpers with a negative scene guard.

    Do not infer a table from a general dispatcher or a function that can
    return multiple tables. Unsupported dispatch still fails closed.
    """
    guard = (r'\bif\s*\(\s*scene\s*!=\s*\(s32\)\s*&\s*SceneId_'
             + re.escape(scene) + r'\s*\)\s*return\s+NULL\s*;')
    signature = (r'\bstruct\s+' + re.escape(ctype)
                 + r'\s*\*\s*\w+\s*\(\s*s32\s+scene\s*\)\s*\{([^{}]*)\}')
    names = set()
    for body in re.findall(signature, text):
        if not re.match(r'\s*' + guard, body):
            continue
        returns = re.findall(r'\breturn\s+([^;]+);', body)
        if len(returns) == 2 and returns[0].strip() == 'NULL' and re.fullmatch(r's[A-Z]\w+', returns[1].strip()):
            names.add(returns[1].strip())
    return names


def scene_refs(s):
    """Coordinates other code depends on, for every scene drawn on this map row."""
    import sim
    P = mapfab.project(); scenes = P.scenes.get(s.row, []); refs = []
    files = sorted((mapfab.ROOT / 'games/tbs/src/scene').glob('*.inc')) + sorted((mapfab.ROOT / 'games/tbs/src/scene').glob('*.c'))
    texts = {f: f.read_text(errors='replace') for f in files}
    for sc in scenes:
        for kind, ctype, parse, guess in (('entrance', 'SceneEntrance', sim.parse_entrances, f's{sc}Entrances'),
                                          ('actor', 'ActorTemplate', sim.parse_actors, f's{sc}Actors')):
            # The scene's dispatch names its tables on the line that tests its id (SceneId_X or X_SCENE_IS(X)).
            names = {guess}
            for t in texts.values():
                names |= guarded_table_names(t, sc, ctype)
                for line in t.splitlines():
                    if re.search(r'\b(?:SceneId_)?' + re.escape(sc) + r'\b', line):
                        names |= set(re.findall(r'\b(s[A-Z]\w+)\b', line))
            found = []
            for f, t in texts.items():
                for n in names:
                    m = re.search(r'struct\s+' + ctype + r'\s+' + re.escape(n) + r'\[\]\s*=\s*\{(.*?)\n\};', t, re.S)
                    if m:
                        found.append((f, n, m[1]))
            if not found:
                refs.append(dict(kind=f'{kind}-table-not-found', scene=sc, array=guess)); continue
            for f, n, body in found:
                try:
                    rows = parse(mapfab.ROOT, f.relative_to(mapfab.ROOT), n)
                except SystemExit:
                    rows = []
                if kind == 'actor':                   # rows the shared parser misses (conditions with parentheses)
                    seen = {(e['sprite'], e['pixel'][0], e['pixel'][1]) for e in rows}
                    rows += [dict(name=sp, sprite=sp, pixel=[x, z]) for sp, x, z in parse_actor_rows(body) if (sp, x, z) not in seen]
                expected = len(re.findall(r'SPRITE_\w+', body)) if kind == 'actor' else body.count('CONDITION_') - body.count('SCENE_TABLE_END')
                if len(rows) < expected:
                    refs.append(dict(kind=f'{kind}-table-not-parsed', scene=sc, array=n, parsed=len(rows), expected=expected))
                for e in rows:
                    refs.append(dict(kind=kind, scene=sc, name=e['name'], cell=[e['pixel'][0] // 16, e['pixel'][1] // 16]))
                    for wx, wz in e.get('waypoints', []):
                        refs.append(dict(kind='waypoint', scene=sc, name=e['name'], cell=[wx // 16, wz // 16]))
        # numeric cell edits in the scene's own code (units unknown: read as cells and as 8-pixel tiles)
        stem = re.sub(r'(?<!^)(?=[A-Z])', '_', sc).lower()
        for f, t in texts.items():
            if f.stem.startswith(stem.split('_')[0]):
                for m in re.finditer(r'MapGrid_(?:AnimateCells|SetCell\w*|CopyCells\w*)\s*\([^,]+,\s*(\d+),\s*(\d+)', t):
                    x, y = int(m[1]), int(m[2])
                    refs.append(dict(kind='script-cell', scene=sc, file=f.name, cell=[x, y], alt_cell=[x // 2, y // 2]))
    hdr = P.headers[s.labels[0]][1]
    for m in re.finditer(r'^\s*treasure_spot\s+(.+)$', hdr, re.M):
        a = [int(v, 0) for v in re.findall(r'-?(?:0x[0-9a-fA-F]+|\d+)', m[1])]
        if len(a) >= 2:
            refs.append(dict(kind='treasure-spot', cell=[a[0], a[1]], alt_cell=[a[0] // 16, a[1] // 16]))
    return refs


def placements(spec, s):
    """[(dx, dy, layer, (word, behavior, shape row), source)] for every placed cell, in target coordinates."""
    out = []
    for p in spec['place']:
        ax, ay = p['at']
        if 'copy' in p:
            x0, y0, w, h = p['copy']
            for dy in range(h):
                for dx in range(w):
                    for li in range(3):
                        c = s.cell(li, x0 + dx, y0 + dy)
                        out.append((ax + dx, ay + dy, li, (c[0], c[1], tuple(s.d['shapes'][c[2]])), s))
        else:
            lib = mapfab.Library(p['library'])
            src, cells = lib.prefab_cells(p['prefab'])
            mapfab.need(src.key == s.key, f'{p["prefab"]}: its tileset differs from {spec["map"]}')
            for dx, dy, li, c in cells:
                out.append((ax + dx, ay + dy, li, c, src))
    return out


def plan(spec, root=None):
    s = target(spec, root); P = mapfab.project(); void = void_map(s); blocks, notes = [], []
    txt_rel = P.source(re.search(r'^\.L' + re.escape(s.labels[0]) + r'_GRID:\s*\n\s*\.incbin\s+"([^"]+)"',
                                 P.headers[s.labels[0]][1], re.M)[1], 'GRID')
    text = (mapfab.ROOT / txt_rel).read_text()
    if re.search(r'(^|\s)fff', text):
        blocks.append('the map writes fff placeholder cells: an edit would renumber every later placeholder')
    if (mapfab.ROOT / txt_rel.replace('.txt', '_patch.tsv')).is_file():
        blocks.append('the map has a packing patch')
    cells = placements(spec, s)
    region = {(x, y) for x, y, li, c, src in cells if li == 0}
    for x, y in sorted(region):
        if not (0 <= x < s.W and 0 <= y < s.H):
            blocks.append(f'cell ({x},{y}) is outside the map ({s.W}x{s.H}): expansion never moves bounds'); break
        if not void(x, y):
            blocks.append(f'cell ({x},{y}) is not void'); break
    for r in scene_refs(s):
        if r['kind'].endswith(('not-found', 'not-parsed')):
            blocks.append(f'{r["kind"]}: {r["array"]} ({r.get("parsed", 0)} of {r.get("expected", "?")} rows read); '
                          'its coordinates cannot be checked, so the expansion is refused')
        elif tuple(r['cell']) in region or ('alt_cell' in r and tuple(r['alt_cell']) in region):
            blocks.append(f'{r["kind"]} {r.get("name", "")} of {r.get("scene", "the map")} at {r["cell"]} is inside the target')
    used = {c[1] for c in s.d['cells'] if 1 <= c[1] <= 239}
    remap = {spec['door']['from']: spec['door']['to']} if spec.get('door') else {}
    for new in remap.values():
        if new in used:
            blocks.append(f'trigger id {new} is already used by this map')
    placed_walk = {(x, y) for x, y, li, c, src in cells if li == 0 and c[1] != mapfab.MB_WALL and (c[2][0] & 15) in (0, 14, 15)}
    if not spec.get('allow_touching'):
        for x, y in sorted(placed_walk):
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if (nx, ny) not in region and 0 <= nx < s.W and 0 <= ny < s.H:
                    c = s.cell(0, nx, ny)
                    if walkable(c, s.d['shapes']):
                        blocks.append(f'new walkable cell ({x},{y}) touches existing walkable ground at ({nx},{ny})'); break
            else:
                continue
            break
    trig = sorted({c[1] for x, y, li, c, src in cells if li == 0 and 1 <= c[1] <= 239})
    suggestion = None
    if remap:
        dx = [(x, y) for x, y, li, c, src in cells if li == 0 and c[1] in remap]
        if dx:
            x, y = dx[0]
            suggestion = dict(exit=f'SCENE_EXIT({list(remap.values())[0]}, <TargetScene>, <entrance>)',
                              entrance=f'{{ <id>, CONDITION_ALWAYS, {x * 16 + 8}, 0, {(y - 1) * 16 + 8}, FACING_NORTH, 0, -1, -1, -1, -1, 0 }}',
                              trigger=f'{{ TRIGGER_EXIT, {list(remap.values())[0]}, CONDITION_ALWAYS, {list(remap.values())[0]} }}')
    return s, dict(map=spec['map'], row=s.row, scenes=P.scenes.get(s.row, []), status='blocked' if blocks else 'safe',
                   blocks=blocks, notes=notes, cells=len(region), triggers_in_placement=trig, door_remap=remap,
                   scene_wiring_suggestion=suggestion, map_txt=txt_rel, evidence='STATIC'), cells, text


def build(s, cells, text, remap):
    """New map.txt and tables: only placed cells change; tables only grow."""
    mt = [tuple(r) for r in s.d['mt']]; sh = [tuple(r) for r in s.d['shapes']]
    mt_i = {}; [mt_i.setdefault(r, i) for i, r in enumerate(mt)]
    sh_i = {}; [sh_i.setdefault(r, i) for i, r in enumerate(sh)]
    lines = text.splitlines(keepends=True)
    h = re.fullmatch(r'grid:(\d+)x(\d+)\tat:(\d+),(\d+)\tfill:(\S+)', lines[0].rstrip('\n'))
    w, _, left, top = map(int, h.groups()[:4])
    rows = {}
    for x, y, li, c, src in cells:
        word, beh, shape = c
        row = tuple(src.d['mt'][word & 4095]); n = mt_i.get(row)
        if n is None:
            n = len(mt); mapfab.need(n < 4095, 'metatile table full'); mt.append(row); mt_i[row] = n
        z = sh_i.get(shape)
        if z is None:
            z = len(sh); mapfab.need(z < 256, 'shape table full'); sh.append(shape); sh_i[shape] = z
        if 1 <= beh <= 239:
            beh = remap.get(beh, 0)                         # a copied room's own triggers mean nothing here
        ox, oy = s.offs[li]; gx, gy = ox + x, oy + y
        r = gy - top
        if r not in rows:
            rows[r] = lines[1 + r].rstrip('\n').split(' ')
        mapfab.need(0 <= gx - left < len(rows[r]), f'cell ({gx},{gy}) is not written in map.txt')
        rows[r][gx - left] = f'{(word & 0xf000) | n:x}:{beh:x}:{z:x}'
    for r, toks in rows.items():
        lines[1 + r] = ' '.join(toks) + '\n'
    return ''.join(lines), mt, sh


def files_of(s):
    base = (mapfab.ROOT / mapfab.project().headers[s.labels[0]][0]).parent
    return base / 'map.txt', base / 'metatiles.tsv', base / 'shapes.tsv'


def apply(spec, root=None):
    s, rep, cells, text = plan(spec, root)
    if rep['status'] != 'safe':
        return dict(rep, applied=False)
    new_txt, mt, sh = build(s, cells, text, rep['door_remap'])
    ftxt, fmt, fsh = files_of(s)
    jdir = mapfab.ROOT / 'out/expand_journal'; jdir.mkdir(parents=True, exist_ok=True)
    stamp = int(time.time() * 1000); j = dict(map=spec['map'], files={})
    for f, new in ((ftxt, new_txt), (fmt, mapfab.table_text(fmt.read_text().splitlines()[0], mt, True)),
                   (fsh, mapfab.table_text(fsh.read_text().splitlines()[0], sh, False))):
        old = f.read_text(); bak = jdir / f'{spec["map"]}-{f.name}-{stamp}'; bak.write_text(old)
        tmp = f.with_name(f.name + '.expand-tmp'); tmp.write_text(new); os.replace(tmp, f)
        j['files'][str(f)] = dict(backup=str(bak), after=hashlib.sha256(new.encode()).hexdigest())
    jp = jdir / f'expand-{spec["map"]}-{stamp}.json'; jp.write_text(json.dumps(j, indent=1))
    return dict(rep, applied=True, journal=str(jp))


def undo(jpath):
    j = json.loads(Path(jpath).read_text())
    for f, e in j['files'].items():
        if hashlib.sha256(Path(f).read_bytes()).hexdigest() != e['after']:
            return dict(status='refused', reason=f'{f} changed since the expansion')
    for f, e in j['files'].items():
        Path(f).write_text(Path(e['backup']).read_text())
    return dict(status='undone', files=sorted(j['files']))


def preview(s, cells, text, remap, path):
    from PIL import Image, ImageDraw
    P = mapfab.project(); before, _, _ = P.render_detailed(s.row, scene_data=s.d, blend_report=mapfab.blend_report(s.d))
    new_txt, mt, sh = build(s, cells, text, remap)
    import viewer
    _, resolved, _ = viewer.grid(new_txt)
    d2 = dict(s.d, cells=resolved, mt=[list(r) for r in mt], shapes=[list(r) for r in sh])
    after, _, _ = P.render_detailed(s.row, scene_data=d2, blend_report=mapfab.blend_report(d2))
    xs = [x for x, y, li, c, src in cells if li == 0]; ys = [y for x, y, li, c, src in cells if li == 0]
    out = Image.new('RGB', (before.width * 2 + 8, before.height), (24, 24, 24))
    for k, im in enumerate((before, after)):
        im = im.convert('RGB'); dr = ImageDraw.Draw(im)
        dr.rectangle([min(xs) * 16, min(ys) * 16, (max(xs) + 1) * 16 - 1, (max(ys) + 1) * 16 - 1], outline=(255, 255, 0))
        out.paste(im, (k * (before.width + 8), 0))
    out.save(path)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('mode', choices=('plan', 'apply', 'undo')); ap.add_argument('path')
    ap.add_argument('--preview'); ap.add_argument('--json')
    a = ap.parse_args(argv)
    try:
        if a.mode == 'undo':
            r = undo(a.path)
        else:
            spec = json.loads(Path(a.path).read_text())
            if a.mode == 'plan':
                s, r, cells, text = plan(spec)
                if a.preview and r['status'] == 'safe':
                    preview(s, cells, text, r['door_remap'], a.preview); r['preview'] = a.preview
            else:
                r = apply(spec)
        if a.json:
            Path(a.json).write_text(json.dumps(r, indent=1))
    except mapfab.FabError as e:
        r = dict(status='failed', error=str(e))
    print(json.dumps(r, indent=1))
    return 0 if r.get('status') in ('safe', 'undone') else 1


if __name__ == '__main__':
    sys.exit(main())
