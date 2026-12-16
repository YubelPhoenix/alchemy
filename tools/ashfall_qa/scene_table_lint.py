#!/usr/bin/env python3
"""Source-level lint of native scene tables (exits, entrances, triggers, dispatch).

Reads the REAL C/ASM source the engine compiles (not an editor-side model) and
checks the contracts that Scene_TakeExit / Scene_ApplyEntrance / Scene_Get*
rely on.  Static only: it proves table consistency, not gameplay.

Usage: scene_table_lint.py <source-root> [--overlay 0x3d5] [--json]
Exit status 1 when any ERROR is found.
"""
import argparse, json, re, sys
from pathlib import Path

SCENE_LIMIT = 0x1fb      # SEQUENCE_NONE (scene_tables.h)
EXIT_TABLE_END = 0x1ff   # sequence_manager.c
MAX_ENTRANCE = 0xff      # 8 bits: ENTRANCE(word) mask 0xff000
MAX_KIND = 0xfe          # 0xff is EXIT_ID_ANY, 0 is the "fallback" kind

def strip(t):
    t = re.sub(r'/\*.*?\*/', '', t, flags=re.S)
    return re.sub(r'//[^\n]*', '', t)

def load_consts(files):
    c = {}
    txt = '\n'.join(strip(f.read_text(errors='replace')) for f in files)
    for body in re.findall(r'enum\s*\w*\s*\{(.*?)\}', txt, flags=re.S):
        nxt = 0
        for item in body.split(','):
            item = item.strip()
            if not item: continue
            m = re.fullmatch(r'(\w+)\s*(?:=\s*(.+))?', item, flags=re.S)
            if not m: continue
            if m[2] is not None:
                v = ev(m[2].strip(), c)
                if v is None: nxt = None; continue
                nxt = v
            if nxt is None: continue
            c[m[1]] = nxt; nxt += 1
    for n, v in re.findall(r'#define\s+(\w+)\s+(-?(?:0x[0-9a-fA-F]+|\d+))\b\s*$', txt, flags=re.M):
        c.setdefault(n, int(v, 0))
    return c

def ev(expr, c):
    expr = expr.strip()
    if re.fullmatch(r'-?(0x[0-9a-fA-F]+|\d+)', expr): return int(expr, 0)
    if expr in c: return c[expr]
    return None

def split_top(body):
    out, depth, cur = [], 0, ''
    for ch in body:
        if ch in '({': depth += 1
        if ch in ')}': depth -= 1
        if ch == ',' and depth == 0: out.append(cur.strip()); cur = ''
        else: cur += ch
    if cur.strip(): out.append(cur.strip())
    return out

def array_body(txt, name):
    m = re.search(r'\b' + re.escape(name) + r'\s*\[\s*\]\s*=\s*\{', txt)
    if not m: return None
    i = m.end(); depth = 1
    while depth:
        depth += {'{': 1, '}': -1}.get(txt[i], 0); i += 1
    return txt[m.end():i - 1]

def rows(body):
    """Top-level {...} rows of an initializer."""
    r, depth, cur = [], 0, ''
    for ch in body:
        if ch == '{':
            depth += 1
            if depth == 1: cur = ''; continue
        if ch == '}':
            depth -= 1
            if depth == 0: r.append(cur); continue
        if depth >= 1: cur += ch
    return [split_top(x) for x in r]

def scenes_from_asm(root):
    p = root / 'games/tbs/src/field/scenes.s'
    out = []
    for line in p.read_text().splitlines():
        m = re.match(r'\s*scene\s+(\w*)\s*,\s*(0x[0-9a-f]+|\d+)\s*,\s*(\S+)\s*,\s*(\S+)\s*,\s*(\S+)', line.split('@')[0])
        if m: out.append(dict(id=len(out), name=m[1], overlay=int(m[2], 0)))
    return out

def lint(root, overlay):
    root = Path(root); f = []
    def add(sev, code, msg, **kw): f.append(dict(severity=sev, code=code, message=msg, **kw))
    scenes = scenes_from_asm(root)
    byname = {s['name']: s for s in scenes if s['name']}
    if len(scenes) > SCENE_LIMIT: add('ERROR', 'SCENE_LIMIT', f'{len(scenes)} scenes >= 0x{SCENE_LIMIT:x}')
    inov = [s for s in scenes if s['overlay'] == overlay]
    # locate the overlay's dispatch source: the file defining Scene_GetExits and scenes of this overlay
    cands = [p for p in (root / 'games/tbs/src/scene').glob('*.c') if 'Scene_GetEntrances' in p.read_text(errors='replace')]
    src = None
    for p in cands:
        t = p.read_text(errors='replace')
        if all(re.search(r'SceneId_' + s['name'] + r'\b', t) for s in inov[:1]): src = p
    if src is None: add('ERROR', 'NO_DISPATCH', f'No Scene_GetEntrances source references overlay 0x{overlay:x}'); return f, {}
    # The scene's own includes: editor exports and scene-local .inc tables (forbidden_sanctum.inc holds its tables).
    local = re.findall(r'#include\s+"([^"]*editor_[^"]*|[^"]+\.inc)"', src.read_text())
    hdrs = [src] + [src.parent / h for h in dict.fromkeys(local) if (src.parent / h).exists()]
    hdrs += list((root / 'games/tbs/include').glob('scene_exits.h'))
    txt = '\n'.join(strip(h.read_text(errors='replace')) for h in hdrs)
    consts = load_consts(hdrs); consts.setdefault('ENTRANCE_DEFAULT', 0)

    # ---- dispatch: which table does each scene reach in each Scene_Get* ----
    macro = {}
    for m, s in re.findall(r'#define\s+(UMBRAL_IN_\w+)\(\)\s*\\?\s*\(\(s16\)gSaveBlock\.sceneId\s*==\s*\(s32\)&SceneId_(\w+)\)', txt):
        macro[m + '()'] = s
    alternates = {}
    def chain(fn):
        m = re.search(r'\b' + fn + r'\(void\)\s*\{(.*?)\n\}', txt, flags=re.S)
        if not m: return None
        body = m[1]; out = {}; order = []
        for sc, tb in re.findall(r'UMBRAL_SCENE_IS\((\w+)\)\)\s*return\s+(\w+)', body):
            out[sc] = tb; order.append(sc)
        tern = re.search(r'return\s+(.*?);', body[body.rfind('UMBRAL_SCENE_IS') if 'UMBRAL_SCENE_IS' in body else 0:], flags=re.S)
        # An explicit scene test inside the conditional chain, as `UMBRAL_SCENE_IS(UmbralArchive) ? sUmbralArchiveX`.
        for sc, tb in re.findall(r'UMBRAL_SCENE_IS\((\w+)\)\s*\?\s*(\w+)', body):
            out[sc] = tb; order.append(sc)
        for cond, tb in re.findall(r'(UMBRAL_IN_\w+\(\))\s*\?\s*(\w+)', body):
            out[macro.get(cond, cond)] = tb; order.append(macro.get(cond, cond))
        # A branch may choose between two tables by state, as
        # `UMBRAL_IN_X() ? (Pred() ? sA : sB)`; both tables are checked.
        for cond, ta, tb in re.findall(r'(UMBRAL_IN_\w+\(\))\s*\?\s*\(\s*\w+\(\)\s*\?\s*(\w+)\s*:\s*(\w+)\s*\)', body):
            sc = macro.get(cond, cond)
            out[sc] = ta; alternates.setdefault(fn, []).append((sc, tb)); order.append(sc)
        last = re.findall(r':\s*(\w+);', body)
        return out, (last[-1] if last else None)
    disp = {}
    for fn in ('Scene_GetEntrances', 'Scene_GetActorTemplates', 'Scene_GetTriggers'):
        r = chain(fn)
        if r is None: add('ERROR', 'DISPATCH_PARSE', f'Cannot parse {fn} in {src.name}'); continue
        disp[fn] = r
    names = [s['name'] for s in inov]
    for fn, (m, default) in disp.items():
        for n in names:
            if n not in m:
                add('ERROR' if n != 'UmbralThrone' else 'INFO', 'DISPATCH_FALLTHROUGH',
                    f'{fn}: scene {n} (id {byname[n]["id"]}) has no explicit branch; it silently receives the default table {default}', scene=n, function=fn)
        for n in m:
            if n not in names: add('ERROR', 'DISPATCH_FOREIGN', f'{fn} branches on {n}, which is not an overlay 0x{overlay:x} scene', scene=n)
    # The intended Throne default must still have the expected table; include it
    # in the table checks instead of silently dropping its entrance/trigger IDs.
    fallback_tables = {'Scene_GetEntrances':'sUmbralThroneEntrances',
                       'Scene_GetActorTemplates':'sUmbralThroneActorTemplates',
                       'Scene_GetTriggers':'sUmbralThroneTriggers'}
    for fn, (mapping, default) in disp.items():
        if 'UmbralThrone' in names and 'UmbralThrone' not in mapping:
            if default != fallback_tables[fn]:
                add('ERROR', 'WRONG_DEFAULT_TABLE', f'{fn}: unexpected Throne default {default}', scene='UmbralThrone')
            else:
                mapping['UmbralThrone'] = default
    # all three Scene_Get* chains must agree on which scenes exist
    if len({frozenset(v[0]) for v in disp.values()}) > 1:
        add('ERROR', 'DISPATCH_INCONSISTENT', 'Entrances/Actors/Triggers dispatch chains cover different scene sets')

    # ---- per-scene tables ----
    ent = {}; trg = {}
    for sc, tb in [*disp.get('Scene_GetEntrances', ({}, None))[0].items(), *alternates.get('Scene_GetEntrances', [])]:
        b = array_body(txt, tb)
        if b is None: add('ERROR', 'TABLE_MISSING', f'Entrance table {tb} not found', scene=sc); continue
        rs = rows(b); ids = []; sentinel = False
        for r in rs:
            if r and r[0].strip() == 'SCENE_TABLE_END': sentinel = True; continue
            v = ev(r[0], consts)
            if v is None: add('ERROR', 'ENTRANCE_UNRESOLVED', f'{tb}: cannot resolve entrance id {r[0]!r}', scene=sc); continue
            if not 0 <= v <= MAX_ENTRANCE: add('ERROR', 'ENTRANCE_RANGE', f'{tb}: entrance {v} outside 0..255', scene=sc)
            if v in ids: add('ERROR', 'ENTRANCE_DUPLICATE', f'{tb}: entrance {v} defined twice; only the first is reachable', scene=sc)
            ids.append(v)
        if not sentinel: add('ERROR', 'NO_SENTINEL', f'{tb}: missing SCENE_TABLE_END', scene=sc)
        if not ids: add('ERROR', 'NO_ENTRANCE', f'{tb}: no entrances', scene=sc)
        elif ids[0] != 0: add('WARN', 'FIRST_NOT_DEFAULT', f'{tb}: first entrance is {ids[0]}, not ENTRANCE_DEFAULT(0); the fallback target is the first row', scene=sc)
        ent[sc] = ent.get(sc, []) + [e for e in ids if e not in ent.get(sc, [])]
    for sc, tb in [*disp.get('Scene_GetTriggers', ({}, None))[0].items(), *alternates.get('Scene_GetTriggers', [])]:
        b = array_body(txt, tb)
        if b is None: add('ERROR', 'TABLE_MISSING', f'Trigger table {tb} not found', scene=sc); continue
        kinds = []
        for r in rows(b):
            if r and r[0].strip() == 'TRIGGER_EXIT':
                v = ev(r[1], consts)
                if v is None: add('ERROR', 'TRIGGER_UNRESOLVED', f'{tb}: cannot resolve exit trigger {r[1]!r}', scene=sc)
                else: kinds.append(v)
                if len(r) > 3 and ev(r[3], consts) not in (None, v):
                    add('WARN', 'TRIGGER_KIND_MISMATCH', f'{tb}: exit trigger {r[1]} reports exit kind {r[3]}', scene=sc)
        trg[sc] = trg.get(sc, []) + [k for k in kinds if k not in trg.get(sc, [])]

    # ---- exit table ----
    body = array_body(txt, 'sUmbralThroneExits')
    if body is None:
        m = re.search(r'Scene_GetExits\(void\)\s*\{\s*return\s+(\w+)', txt); body = array_body(txt, m[1]) if m else None
    groups = {}; cur = None
    if body is None: add('ERROR', 'NO_EXIT_TABLE', 'Exit table not found')
    else:
        words = split_top(body); i = 0; ended = False
        while i < len(words):
            w = words[i]; i += 1
            if w == 'SCENE_EXITS_END': ended = True; break
            m = re.fullmatch(r'SCENE_EXITS\((\w+)\)', w)
            if m:
                cur = m[1]
                if cur in groups: add('ERROR', 'EXIT_GROUP_DUPLICATE', f'Exit group for {cur} appears twice; the second is unreachable', scene=cur)
                if cur not in byname: add('ERROR', 'EXIT_SCENE_UNKNOWN', f'Exit header names unknown scene {cur}')
                groups[cur] = []; continue
            m = re.fullmatch(r'(SCENE_EXIT(?:_UNLESS)?)\((.*)\)', w, flags=re.S)
            if not m or cur is None: add('ERROR', 'EXIT_PARSE', f'Unparseable exit word {w!r}'); continue
            a = split_top(m[2]); kind = ev(a[0], consts); dst = a[1].strip(); en = ev(a[2], consts)
            if m[1].endswith('UNLESS'): i += 1  # flag word follows
            if kind is None or en is None: add('ERROR', 'EXIT_UNRESOLVED', f'{cur}: cannot resolve {w!r}', scene=cur); continue
            if kind == 0: add('ERROR', 'EXIT_KIND_ZERO', f'{cur}: exit kind 0 is read as a header/fallback by Scene_TakeExit', scene=cur)
            if kind > MAX_KIND and kind != 0xff: add('ERROR', 'EXIT_KIND_RANGE', f'{cur}: exit kind {kind} exceeds 8 bits', scene=cur)
            if en > MAX_ENTRANCE: add('ERROR', 'ENTRANCE_RANGE', f'{cur}: entrance {en} exceeds 8 bits', scene=cur)
            groups[cur].append((kind, dst, en))
        if not ended: add('ERROR', 'EXIT_NO_END', 'Exit table lacks SCENE_EXITS_END')
    # ---- cross-checks ----
    for sc in names:
        if sc not in groups: add('ERROR', 'NO_EXIT_GROUP', f'Scene {sc} has no exit group; Scene_TakeExit leaves the destination unchanged (softlock risk)', scene=sc)
    for sc, ex in groups.items():
        kinds = [k for k, _, _ in ex]
        for k, dst, en in ex:
            if dst not in byname: add('ERROR', 'EXIT_DEST_UNKNOWN', f'{sc}: exit {k} -> unknown scene {dst}', scene=sc); continue
            if byname[dst]['overlay'] == overlay and dst in ent:
                if en not in ent[dst]:
                    add('ERROR', 'EXIT_ENTRANCE_MISSING', f'{sc}: exit {k} -> {dst} entrance {en} is not in {dst}\'s entrance table; Scene_ApplyEntrance silently uses the FIRST entrance', scene=sc, destination=dst)
            if dst not in groups and byname[dst]['overlay'] == overlay:
                add('ERROR', 'DEST_NO_EXITS', f'{sc}: exit {k} -> {dst}, which has no exit group', scene=sc)
        for k in trg.get(sc, []):
            if k not in kinds and 0xff not in kinds: add('ERROR', 'TRIGGER_WITHOUT_EXIT', f'{sc}: exit trigger {k} has no exit row; the party is sent to the FIRST exit\'s scene at entrance 0', scene=sc)
        for k in kinds:
            if k not in trg.get(sc, []) and k != 0xff: add('WARN', 'EXIT_WITHOUT_TRIGGER', f'{sc}: exit kind {k} is never raised by a TRIGGER_EXIT in this scene (may be raised by an event)', scene=sc)
        for k, dst, en in ex:
            if dst in groups and not any(d == sc for _, d, _ in groups[dst]) and dst != sc:
                add('WARN', 'ONE_WAY', f'{sc} -> {dst} has no exit back to {sc}', scene=sc, destination=dst)
    for sc, ids in ent.items():
        targeted = {en for g in groups.values() for _, d, en in g if d == sc}
        for e in ids:
            if e != 0 and e not in targeted: add('INFO', 'ENTRANCE_UNTARGETED', f'{sc}: entrance {e} is not the target of any exit (may be used by events)', scene=sc)
    summary = dict(scenes=len(scenes), overlayScenes=names, exitGroups=list(groups), entranceTables=len(ent), tableSymbols={fn: v[0] for fn,v in disp.items()})
    return f, summary

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('root'); ap.add_argument('--overlay', default='0x3d5'); ap.add_argument('--json', action='store_true')
    a = ap.parse_args()
    f, s = lint(a.root, int(a.overlay, 0))
    if a.json: print(json.dumps(dict(summary=s, findings=f), indent=1))
    else:
        for x in f: print(f"{x['severity']:5} {x['code']:24} {x['message']}")
        print(f"-- {sum(x['severity']=='ERROR' for x in f)} error(s), {sum(x['severity']=='WARN' for x in f)} warning(s)")
    return 1 if any(x['severity'] == 'ERROR' for x in f) else 0
if __name__ == '__main__': sys.exit(main())
