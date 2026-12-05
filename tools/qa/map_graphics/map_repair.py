#!/usr/bin/env python3
"""Conservative repair proposals for existing maps, built on map_quality's learned neighbour rules.

    python3 map_repair.py propose ROOT --maps alderwatch/exterior map_editor_parishexterior [--out DIR]
    python3 map_repair.py apply   ROOT --proposals DIR/repairs.json --ids 0,3 [--allow probable]
    python3 map_repair.py undo    ROOT JOURNAL.json

A broken object is a picture whose partner (a canopy over its trunk, a roof over its wall, an edge beside its
edge) follows it in at least 95% of the places the same art is used, across every map that shares the tileset,
in both directions, and is missing here. The proposal puts the partner picture into the neighbouring cell: the
cell's metatile number changes; its behavior and shape (collision) never do. Checked in all four directions,
so a lost canopy is found from its trunk as well as a lost trunk from its canopy.

Confidence (only `high` applies without --allow):
  high      the pair is unanimous both ways (seen 4+ times, never once different), the cell being replaced
            shows its layer's commonest picture (open ground or nothing), and the repaired cell agrees with
            all of its other neighbours' rules
  probable  the rule holds but one of those conditions does not
  review    cannot be applied here: the cell is an `fff` placeholder (renumbering would shift every later
            placeholder), the map has a packing patch, or the map has no metatile with the partner picture
Cells listed in --protect FILE (lines `map x y layer`, `#` comments) are intentional and never proposed.
Every apply verifies each other token of map.txt is unchanged, writes atomically, and journals for undo.
Evidence is STATIC; look at the before/after sheet, then confirm in the emulator for anything walkable.
"""
import argparse, copy, hashlib, json, os, re, sys, time
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import viewer, map_quality as mq  # noqa: E402

UNANIMOUS_MIN = 4   # a pair never once broken across 4+ uses counts; looser pairs need map_quality's 10 at 95%
DIRS = {'below': (0, 1), 'above': (0, -1), 'right': (1, 0), 'left': (-1, 0)}
OPP = {'below': 'above', 'above': 'below', 'right': 'left', 'left': 'right'}


def share(counter):
    total = sum(counter.values())
    if not total:
        return None, 0, 0.0
    k, n = counter.most_common(1)[0]
    return k, total, n / total


def learn(project, rows):
    maps, _, (below, above), (right, left) = mq.analyse(project, rows)
    return maps, dict(below=below, above=above, right=right, left=left)


def layer_origin(d, li):
    ox, oy = d['layers'][li][:2]
    return (ox + d['header'][0]) // 2, (oy + d['header'][1]) // 2


def grid_index(d, li, x, y):
    sx, sy = layer_origin(d, li)
    return ((sy + y) % 128) * 128 + (sx + x) % 128


def map_text_path(project, i):
    label = project.rows[i][0]; _, s = project.headers[label]
    m = re.search(r'^\.L' + re.escape(label) + r'_GRID:\s*\n\s*\.incbin\s+"([^"]+)"', s, re.M)
    return project.source(m[1], 'GRID')


def raw_tokens(text):
    """{grid index: token text} for every written cell of map.txt (placeholders stay 'fff...')."""
    lines = text.splitlines(); h = re.fullmatch(r'grid:(\d+)x(\d+)\tat:(\d+),(\d+)\tfill:(\S+)', lines[0])
    w, _, left, top = map(int, h.groups()[:4]); out = {}
    for y, line in enumerate(lines[1:], top):
        for x, t in enumerate(line.split(), left):
            out[y * w + x] = t
    return out


def propose(project, rows, wanted, protect, learned=None):
    maps, tables = learned or learn(project, rows)
    folder = {i: Path(project.headers[project.rows[i][0]][0]).parent.relative_to('games/tbs/src/map').as_posix()
              for i in rows if project.rows[i][0] in project.headers}
    out = []
    for i in rows:
        if folder.get(i) not in wanted or 'd' not in maps[i]:
            continue
        m = maps[i]; d = m['d']; grid = m['grid']
        txt_path = map_text_path(project, i); tokens = raw_tokens(project.read(txt_path))
        patch = project.path(txt_path.removesuffix('.txt') + '_patch.tsv').is_file()
        # pictures this map can show, by layer (its own metatile table)
        by_key = {}
        for li in range(3):
            for n in range(len(d['mt'])):
                by_key.setdefault((li, mq.metatile_key(d, li, n)), n)
        common = {li: Counter(k for (l, _, _), k in grid.items() if l == li).most_common(1)[0][0] for li in range(3)
                  if any(l == li for (l, _, _) in grid)}
        seen = set()
        for (li, x, y), k in grid.items():
            for name, (dx, dy) in DIRS.items():
                want, total, frac = share(tables[name][k])
                if want is None or want == k:
                    continue
                back, btotal, bfrac = share(tables[OPP[name]][want])
                if back != k:                                              # a two-part object pairs both ways
                    continue
                unanimous = frac == 1.0 and bfrac == 1.0 and min(total, btotal) >= UNANIMOUS_MIN
                if not unanimous and (total < mq.MIN_SEEN or frac < mq.MIN_SHARE or bfrac < mq.MIN_SHARE):
                    continue
                tx, ty = x + dx, y + dy; got = grid.get((li, tx, ty))
                if got is None or got == want or (li, tx, ty) in seen:
                    continue
                if (folder[i], tx, ty, li) in protect:
                    continue
                seen.add((li, tx, ty))
                gi = grid_index(d, li, tx, ty); tok = tokens.get(gi)
                n_new = by_key.get((li, want)); old = d['cells'][gi]
                why = []
                if tok is None or tok.split(':')[0].lower().startswith('fff'):
                    why.append('placeholder or unwritten cell')
                if patch:
                    why.append('map has a packing patch')
                if n_new is None:
                    why.append('no metatile with the partner picture in this map')
                conf = 'review' if why else 'high'
                if conf == 'high':
                    if not unanimous:
                        conf = 'probable'; why.append(f'rule {frac:.0%} of {total} (not unanimous)')
                    if got != common.get(li):
                        conf = 'probable'; why.append('replaces a picture that is not open ground')
                    for n2, (ex, ey) in DIRS.items():                      # repaired cell vs its other neighbours
                        if (ex, ey) == (-dx, -dy):
                            continue
                        nb = grid.get((li, tx + ex, ty + ey)); r, t2, f2 = share(tables[n2][want])
                        if nb is not None and r is not None and t2 >= mq.MIN_SEEN and f2 >= mq.MIN_SHARE and nb != r:
                            conf = 'probable'; why.append(f'repaired cell would disagree with its {n2} neighbour'); break
                out.append(dict(id=len(out), map=folder[i], row=i, layer=li, cell=[tx, ty], from_cell=[x, y], side=name,
                                confidence=conf, why=why, rule=dict(seen=total, share=round(frac, 3)),
                                old_metatile=old[0] & 4095, new_metatile=n_new, grid_index=gi, token=tok,
                                map_txt=txt_path))
    return out, maps


def with_fix(d, props):
    d2 = dict(d); cells = list(d['cells'])
    for p in props:
        if p['new_metatile'] is not None:
            pw, b, z = cells[p['grid_index']]; cells[p['grid_index']] = ((pw & 0xf000) | p['new_metatile'], b, z)
    d2['cells'] = cells
    return d2


def sheets(project, props, maps, out):
    """Per map: every proposal as a before | after crop pair, labelled id and confidence."""
    from PIL import Image, ImageDraw
    files = {}
    for row in sorted({p['row'] for p in props}):
        ps = [p for p in props if p['row'] == row]; d = maps[row]['d']
        blend = (lambda dd: {} if dd.get('blendExpected') and dd.get('blendInventory') is not None else None)
        before, _, _ = project.render_detailed(row, scene_data=d, blend_report=blend(d))
        tiles = []
        for p in ps[:60]:
            fixed = with_fix(d, [p]); after, _, _ = project.render_detailed(row, scene_data=fixed, blend_report=blend(fixed))   # this proposal alone
            x, y = p['cell'][0] * 16, p['cell'][1] * 16
            box = (max(0, x - 40), max(0, y - 40), min(before.width, x + 56), min(before.height, y + 56))
            pair = Image.new('RGB', ((box[2] - box[0]) * 4 + 8, (box[3] - box[1]) * 2), (30, 30, 30))
            for k, im in enumerate((before, after)):
                c = im.crop(box).convert('RGB'); dr = ImageDraw.Draw(c)
                dr.rectangle((x - box[0], y - box[1], x - box[0] + 15, y - box[1] + 15), outline=(255, 0, 40))
                pair.paste(c.resize((c.width * 2, c.height * 2)), (k * (c.width * 2 + 8), 0))
            tiles.append((pair, f"#{p['id']} {p['confidence']} {p['cell']} L{p['layer']}"))
        cols = 3; cw = max(t.width for t, _ in tiles) + 8; ch = max(t.height for t, _ in tiles) + 16
        sheet = Image.new('RGB', (cols * cw, ((len(tiles) + cols - 1) // cols) * ch), (18, 18, 18)); dr = ImageDraw.Draw(sheet)
        for n, (t, lab) in enumerate(tiles):
            X, Y = (n % cols) * cw, (n // cols) * ch
            sheet.paste(t, (X + 4, Y + 14)); dr.text((X + 4, Y + 1), lab + '   before | after', fill=(255, 230, 0))
        name = f"{ps[0]['map'].replace('/', '_')}-repairs.png"; sheet.save(out / name, optimize=True); files[ps[0]['map']] = name
    return files


def apply(root, props, ids, allow):
    chosen = [p for p in props if p['id'] in ids]
    if len(chosen) != len(ids):
        raise SystemExit(f'unknown proposal ids {sorted(set(ids) - {p["id"] for p in chosen})}')
    for p in chosen:
        if p['confidence'] == 'review' or (p['confidence'] == 'probable' and 'probable' not in allow):
            raise SystemExit(f'proposal {p["id"]} is {p["confidence"]}: {p["why"]} (use --allow probable for probable ones)')
    journal = dict(time=time.strftime('%Y-%m-%dT%H:%M:%S'), files={})
    jdir = Path(root) / 'out/map_repair_journal'; jdir.mkdir(parents=True, exist_ok=True)
    for path in sorted({p['map_txt'] for p in chosen}):
        full = Path(root) / path; text = full.read_text(); lines = text.splitlines(keepends=True)
        h = re.fullmatch(r'grid:(\d+)x(\d+)\tat:(\d+),(\d+)\tfill:(\S+)', lines[0].rstrip('\n'))
        w, _, left, top = map(int, h.groups()[:4])
        for p in [c for c in chosen if c['map_txt'] == path]:
            y, x = divmod(p['grid_index'], w); row = lines[1 + y - top].rstrip('\n').split(' ')
            tok = row[x - left]
            if tok != p['token']:
                raise SystemExit(f'proposal {p["id"]}: cell changed since proposing ({tok} != {p["token"]}); propose again')
            parts = tok.split(':'); parts[0] = f'{p["new_metatile"]:x}'
            row[x - left] = ':'.join(parts); lines[1 + y - top] = ' '.join(row) + '\n'
        new = ''.join(lines)
        old_t, new_t = raw_tokens(text), raw_tokens(new)                   # nothing else may change
        changed = {k for k in old_t if old_t[k] != new_t.get(k)}
        expect = {p['grid_index'] for p in chosen if p['map_txt'] == path}
        if changed != expect or any(old_t[k].split(':')[1:] != new_t[k].split(':')[1:] for k in changed):
            raise SystemExit(f'{path}: verification failed (changed {sorted(changed)})')
        bak = jdir / (hashlib.sha1(path.encode()).hexdigest()[:10] + f'-{int(time.time())}.txt'); bak.write_text(text)
        tmp = full.with_suffix('.txt.repair-tmp'); tmp.write_text(new); os.replace(tmp, full)
        journal['files'][path] = dict(backup=str(bak), after=hashlib.sha256(new.encode()).hexdigest())
    jp = jdir / f'repair-{int(time.time())}.json'; jp.write_text(json.dumps(dict(journal, applied=[p['id'] for p in chosen]), indent=1))
    return dict(status='applied', ids=[p['id'] for p in chosen], journal=str(jp))


def undo(root, jpath):
    j = json.loads(Path(jpath).read_text())
    for path, f in j['files'].items():
        full = Path(root) / path
        if hashlib.sha256(full.read_bytes()).hexdigest() != f['after']:
            return dict(status='refused', reason=f'{path} changed since the repair')
    for path, f in j['files'].items():
        (Path(root) / path).write_text(Path(f['backup']).read_text())
    return dict(status='undone', files=sorted(j['files']))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('propose'); p.add_argument('root'); p.add_argument('--maps', nargs='+', required=True)
    p.add_argument('--out', type=Path); p.add_argument('--protect', type=Path)
    p = sub.add_parser('apply'); p.add_argument('root'); p.add_argument('--proposals', type=Path, required=True)
    p.add_argument('--ids', required=True); p.add_argument('--allow', default='')
    p = sub.add_parser('undo'); p.add_argument('root'); p.add_argument('journal')
    a = ap.parse_args(argv)
    if a.cmd == 'propose':
        project = viewer.Project(a.root); rows = [i for i in range(len(project.rows)) if i != 1]
        protect = set()
        if a.protect:
            for line in a.protect.read_text().splitlines():
                if line.strip() and not line.startswith('#'):
                    m_, x, y, li = line.split(); protect.add((m_, int(x), int(y), int(li)))
        props, maps = propose(project, rows, set(a.maps), protect)
        r = dict(evidence='STATIC', proposals=props, counts=dict(Counter(p['confidence'] for p in props)))
        if a.out:
            a.out.mkdir(parents=True, exist_ok=True); r['sheets'] = sheets(project, props, maps, a.out) if props else {}
            (a.out / 'repairs.json').write_text(json.dumps(r, indent=1))
    elif a.cmd == 'apply':
        r = apply(a.root, json.loads(a.proposals.read_text())['proposals'], [int(v) for v in a.ids.split(',')], a.allow.split(','))
    else:
        r = undo(a.root, a.journal)
    print(json.dumps({k: v for k, v in r.items() if k != 'proposals'} | ({'proposals': len(r['proposals'])} if 'proposals' in r else {}), indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
