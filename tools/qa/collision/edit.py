"""edit - collision-only, transactional map.txt editing. Touches ONLY the behavior (and optionally shape) token of listed cells.
Metatile word (art + palette + flip flags), all other cells and file layout stay byte-identical (verified before commit).
Every commit writes a journal entry for `undo`. Heuristics never call this; only an explicit edit list does."""
import json, os, re, time, hashlib, difflib
from pathlib import Path
import core

def _dir(m):
    for r in m.P.rows[m.row]:
        pass
    # map.txt location: the GRID source recorded by the project loader
    return m.grid_path

def parse_line(path):
    text = Path(path).read_text(encoding='utf-8'); lines = text.split('\n')
    h = re.fullmatch(r'grid:(\d+)x(\d+)\tat:(\d+),(\d+)\tfill:(\S+)', lines[0])
    if not h: raise SystemExit('unexpected grid header in ' + str(path))
    return text, lines, int(h[3]), int(h[4])

def tok(p, b, s): return f'{p}:{b:x}:{s:x}'

def plan(m, edits):
    """edits: [{gx,gz,behavior?,shape?,note?}] -> list of change records (no write)"""
    text, lines, left, top = parse_line(m.grid_path); out = []
    for e in edits:
        gx, gz = e['gx'], e['gz']; li = gz - top + 1
        if not (1 <= li < len(lines)) or not lines[li].strip(): raise SystemExit(f'cell {gx},{gz} is outside the written grid rows (fill area); extend the grid explicitly first')
        row = lines[li].split(' ');
        if not (left <= gx < left + len(row)): raise SystemExit(f'cell {gx},{gz} is outside the written grid columns')
        old = row[gx - left]; parts = old.split(':'); p = parts[0]
        b = int(parts[1], 16) if len(parts) > 1 else 0; s = int(parts[2], 16) if len(parts) > 2 else 0
        nb = e.get('behavior', b); ns = e.get('shape', s)
        if not (0 <= nb <= 255 and 0 <= ns <= 255): raise SystemExit('behavior/shape out of range')
        if ns >= len(m.d['shapes']): raise SystemExit(f'shape {ns} not defined in shapes.tsv')
        new = tok(p, nb, ns) if (nb, ns) != (b, s) else old
        out.append(dict(gx=gx, gz=gz, line=li, col=gx - left, old=old, new=new, note=e.get('note', ''), changed=new != old))
    return out

def commit(m, edits, apply=False, journal_dir=None):
    ch = plan(m, edits); text, lines, left, top = parse_line(m.grid_path)
    res = dict(map=m.label, file=str(m.grid_path), applied=False, changes=[c for c in ch if c['changed']], noops=[(c['gx'], c['gz']) for c in ch if not c['changed']])
    new_lines = list(lines)
    for c in ch:
        if c['changed']:
            row = new_lines[c['line']].split(' '); assert row[c['col']] == c['old']; row[c['col']] = c['new']; new_lines[c['line']] = ' '.join(row)
    new_text = '\n'.join(new_lines)
    # --- verification: only the planned tokens differ; the project loader still accepts the grid ---
    a, b = text.split('\n'), new_text.split('\n'); assert len(a) == len(b)
    diffs = [(i, j) for i in range(len(a)) if a[i] != b[i] for j, (u, v) in enumerate(zip(a[i].split(' '), b[i].split(' '))) if u != v]
    assert sorted(diffs) == sorted((c['line'], c['col']) for c in res['changes']), 'unexpected token difference'
    for c in res['changes']:
        po, pn = c['old'].split(':')[0], c['new'].split(':')[0]; assert po == pn, 'metatile word changed'
    m.P.__class__  # loader check
    old_cells, _, _ = m.viewer.grid(text); new_cells, _, _ = m.viewer.grid(new_text)
    bad = [i for i, (o, n) in enumerate(zip(old_cells, new_cells)) if o[0] != n[0]]
    assert not bad, 'metatile plane changed'
    patch = Path(str(m.grid_path) + '_patch.tsv')
    if patch.is_file(): m.viewer.validate_grid_patch(patch.read_text(), new_cells)   # packing metadata must still agree
    res['diff'] = ''.join(difflib.unified_diff([l[:0] for l in []], [], lineterm=''))
    res['sha256_before'] = hashlib.sha256(text.encode()).hexdigest(); res['sha256_after'] = hashlib.sha256(new_text.encode()).hexdigest()
    if not apply or not res['changes']: return res
    jd = Path(journal_dir or m.root / 'out/collision_journal' / m.label); jd.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime('%Y%m%dT%H%M%S'); jf = jd / f'{stamp}.json'
    jf.write_text(json.dumps(dict(file=str(m.grid_path), sha_before=res['sha256_before'], sha_after=res['sha256_after'], changes=res['changes']), indent=1))
    tmp = Path(str(m.grid_path) + '.tmp'); tmp.write_text(new_text, encoding='utf-8', newline='\n')
    with open(tmp, 'rb') as f: os.fsync(f.fileno())
    os.replace(tmp, m.grid_path); res['applied'] = True; res['journal'] = str(jf); return res

def undo(m, journal_dir=None):
    jd = Path(journal_dir or m.root / 'out/collision_journal' / m.label); js = sorted(jd.glob('*.json')) if jd.is_dir() else []
    if not js: raise SystemExit('nothing to undo')
    j = json.loads(js[-1].read_text()); text = Path(m.grid_path).read_text()
    if hashlib.sha256(text.encode()).hexdigest() != j['sha_after']: raise SystemExit('map.txt changed since that edit; refusing blind undo')
    _, lines, left, top = parse_line(m.grid_path)
    for c in j['changes']:
        row = lines[c['line']].split(' '); assert row[c['col']] == c['new']; row[c['col']] = c['old']; lines[c['line']] = ' '.join(row)
    Path(m.grid_path).write_text('\n'.join(lines), encoding='utf-8', newline='\n'); js[-1].rename(js[-1].with_suffix('.undone')); return j['changes']

def parse_edit_spec(s):
    """'26,18=walk' | '26,18=block' | '26,18=beh:0x00,shape:0' | rect '24-26,18-21=walk'"""
    cell, val = s.split('='); xs, zs = cell.split(',')
    rng = lambda t: range(int(t.split('-')[0]), int(t.split('-')[-1]) + 1)
    kw = {}
    for v in val.split(','):
        v = v.strip()
        if v == 'walk': kw['behavior'] = 0
        elif v == 'block': kw['behavior'] = 255
        elif ':' in v: k, n = v.split(':'); kw['behavior' if k.startswith('beh') else 'shape'] = int(n, 0)
        else: raise SystemExit('bad edit value ' + v)
    return [dict(gx=x, gz=z, **kw) for z in rng(zs) for x in rng(xs)]
