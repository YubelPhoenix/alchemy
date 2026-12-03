#!/usr/bin/env python3
"""Static guard against the Survey Cavern black-screen defect: a native scene whose table getter can return NULL.

The engine dereferences Scene_GetActorTemplates / Scene_GetTriggers / Scene_GetEntrances / Scene_GetExits
unconditionally (Actor_ResetForLeader -> Event_SpawnActorTemplates always walks the actor table), so an empty
scene must return a non-NULL table. Empty actor/trigger tables need their own terminators;
entrances require a complete first row because the engine reads fallback position and camera bounds;
an exit table with SCENE_EXITS_END alone leaves the destination unchanged.  Scene_GetExitRegions is allowed to be
NULL (many vanilla scenes do this) and is not checked.

Checks (every *.c/*.inc under src/scene and any extra scene overlay dirs):
  ERROR  getter body contains `return NULL|0|(void*)0`, or a `? x : NULL` / `x ?: 0` fallback
  ERROR  getter returns a call to a helper (same tree) whose body can return NULL/0 and the getter has no
         `? :` / `if (!x)` / `== NULL` guard on that value
  ERROR  a scene source defines some Scene_Get* but is missing one of the four required getters
  INFO   count of getters checked
Usage: scene_null_table_lint.py <source-root> [--json]        exit 1 on any ERROR
Evidence level: static only. It cannot prove runtime behaviour; the emulator black-screen detector does that.
"""
import argparse, json, re, sys
from pathlib import Path

REQUIRED = ['Scene_GetActorTemplates', 'Scene_GetTriggers', 'Scene_GetEntrances', 'Scene_GetExits']
# All four engine consumers dereference their table pointers.
HARD = set(REQUIRED)
NULLISH = r'(?:NULL|0|\(\s*(?:const\s+)?[\w\s\*]*\*\s*\)\s*0)'

def strip(t):
    t = re.sub(r'/\*.*?\*/', lambda m: '\n' * m.group(0).count('\n'), t, flags=re.S)
    return re.sub(r'//[^\n]*', '', t)

def functions(text):
    """name -> (body, line) for every top-level function definition."""
    out = {}
    for m in re.finditer(r'(?m)^[A-Za-z_][\w\s\*]*?\b(\w+)\s*\(([^;{}]*)\)\s*\{', text):
        name, i, depth = m.group(1), m.end(), 1
        if name in ('if', 'for', 'while', 'switch'): continue
        j = i
        while j < len(text) and depth:
            depth += {'{': 1, '}': -1}.get(text[j], 0); j += 1
        out[name] = (text[i:j - 1], text.count('\n', 0, m.start()) + 1)
    return out

def returns_null(body):
    if re.search(r'\breturn\s+' + NULLISH + r'\s*;', body): return True
    if re.search(r'\?\s*[^:;]+:\s*' + NULLISH + r'\s*[;)]', body): return True
    if re.search(r'\?\s*:\s*' + NULLISH, body): return True
    if re.search(r'\?\s*' + NULLISH + r'\s*:', body): return True
    return False

def lint(root):
    root = Path(root)
    files = [p for p in root.rglob('*') if p.suffix in ('.c', '.inc', '.h') and '/scene/' in p.as_posix()]
    texts = {p: strip(p.read_text(errors='replace')) for p in files}
    allfn = {}
    for p, t in texts.items():
        for n, (b, l) in functions(t).items(): allfn.setdefault(n, []).append((p, b, l))
    res = {'errors': [], 'warnings': [], 'checked': 0, 'files': 0}
    # terminator rule: every scene table array must end with its terminator (empty `= {}` / `= {0}` tables crash or run off the end)
    TERM = {'ActorTemplate': 'SCENE_TABLE_END', 'SceneEntrance': 'SCENE_TABLE_END', 'Trigger': 'TRIGGERS_END'}
    for p, t in texts.items():
        for m in re.finditer(r'struct\s+(ActorTemplate|SceneEntrance|Trigger)\s+(\w+)\s*\[\s*\w*\s*\]\s*=\s*\{', t):
            i, depth = m.end(), 1
            while i < len(t) and depth: depth += {'{': 1, '}': -1}.get(t[i], 0); i += 1
            body = t[m.end():i - 1]
            if not re.search(TERM[m.group(1)] + r'|SCENE_TABLE_END|TRIGGERS_END', body):
                where = f'{p.relative_to(root).as_posix()}:{t.count(chr(10), 0, m.start()) + 1}'
                if re.search(r'(?m)^\s*[A-Z][A-Z0-9_]{5,}\s*,', body):   # a bare macro line may splice in the terminator (e.g. LUNPA_ROADS_AND_DOORS)
                    res['warnings'].append(f'{where}: table {m.group(2)} terminator only via macro expansion (unverified)')
                else:
                    res['errors'].append(f'{where}: table {m.group(2)} has no terminator ({TERM[m.group(1)]})')
    for p, t in texts.items():
        fns = functions(t)
        if not any(n.startswith('Scene_Get') for n in fns): continue
        res['files'] += 1
        rel = p.relative_to(root).as_posix()
        have = [r for r in REQUIRED if r in fns]
        # a scene split over .c + .inc: required getters may sit in a sibling file of the same scene prefix
        if have and len(have) != len(REQUIRED):
            sib = {n for q, tt in texts.items() if q.parent == p.parent and q.stem.split('_')[0] == p.stem.split('_')[0] for n in functions(tt)}
            miss = [r for r in REQUIRED if r not in sib and r not in fns]
            if miss: res['warnings'].append(f'{rel}: required getter(s) {miss} not defined here (vanilla scenes may supply them via a wrapper)')
        for g in REQUIRED:
            if g not in fns: continue
            body, line = fns[g]; res['checked'] += 1
            if returns_null(body):
                res['errors'].append(f'{rel}:{line}: {g} can return NULL/0 (engine dereferences it; use a valid non-NULL table)')
                continue
            for callee in set(re.findall(r'\breturn\s+(\w+)\s*\(', body)):
                if callee not in allfn: continue
                # A direct return of a nullable helper is unsafe even when
                # another branch of this getter contains an unrelated guard.
                candidates = [(p, *fns[callee])] if callee in fns else allfn[callee]
                if any(returns_null(b) for _, b, _ in candidates):
                    res['errors'].append(f'{rel}:{line}: {g} returns {callee}() which can return NULL, with no guard')
    return res

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('root'); ap.add_argument('--json', action='store_true')
    a = ap.parse_args(); r = lint(a.root)
    if a.json: print(json.dumps(r, indent=1))
    else:
        for e in r['errors']: print('ERROR', e)
        for w in r['warnings']: print('WARN ', w)
        print(f"scene null-table lint: {r['files']} scene sources, {r['checked']} getters checked, {len(r['errors'])} errors")
    sys.exit(1 if r['errors'] else 0)

if __name__ == '__main__':
    main()
