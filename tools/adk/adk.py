#!/usr/bin/env python3
"""Ashfall Development Kit: generate original Psynergy, summons and their
canvas animations from a spec, with no hand-written engine code.

    python3 tools/adk/adk.py abilities generate tools/adk/specs/demo.json [--dry-run]
    python3 tools/adk/adk.py abilities preview  tools/adk/specs/demo.json KEY --out preview.gif
    python3 tools/adk/adk.py abilities list

What `generate` writes (and nothing else):
  games/tbs/include/adk_generated.h            ability ids, summon count, diag macro
  games/tbs/src/battle_anim/canvas_fx_data.inc effect rows for battle_anim/canvas_fx.c
  games/tbs/src/game/abilities.c               one row per ability (marked // ADK:key)
  games/tbs/src/battle/ability_staging.c       staging and animation rows, same ids
  games/tbs/src/game/summons.c                 rows between the ADK BEGIN/END markers
  games/tbs/text/en.po                         each ability's name and description

Ids are stable: an ability keeps the id its `// ADK:key` row already has; a
new one takes a free placeholder row (below 0x100 when a class must teach it),
never a vanilla or approved row. Saves store ability ids, so ids are never
reused or renumbered. Every file is validated first and written together; on
any error nothing is written. `preview` is an editor preview, never native
evidence: native playback goes through the diagnostic ROM (tools/qa).
"""
import argparse, json, os, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
G = ROOT / 'games/tbs'
P = dict(
    header=G / 'include/adk_generated.h',
    fx=G / 'src/battle_anim/canvas_fx_data.inc',
    abilities=G / 'src/game/abilities.c',
    staging=G / 'src/battle/ability_staging.c',
    summons=G / 'src/game/summons.c',
    po=G / 'text/en.po',
)
ELEMENTS = ('VENUS', 'MERCURY', 'MARS', 'JUPITER')
TARGETS = {'foes': 'ABILITY_TARGET_FOES', 'one': 'ABILITY_TARGET_ONE',
           'allies': 'ABILITY_TARGET_ALLIES', 'self': 'ABILITY_TARGET_SELF'}
PATHS = ('spiral', 'converge', 'sweep', 'burst', 'fall')
ANCHORS = ('each_target', 'centre', 'left', 'right')
FX_KIND_FIRST = 0x800
MAX_SUMMONS, VANILLA_SUMMONS = 32, 16
GLOW_MAX, PARTICLES = 10, 48


class SpecError(Exception):
    pass


# ---------- C initializer parsing ----------
def array_span(text, name):
    """(start, end) of the body between the braces of `name[] = { ... };`."""
    m = re.search(r'\b' + re.escape(name) + r'\s*\[[^\]]*\]\s*=\s*\{', text)
    if not m: raise SpecError(f'array {name} not found')
    i, depth = m.end(), 1
    while depth:
        c = text[i]
        if text.startswith('//', i): i = text.index('\n', i); continue
        if text.startswith('/*', i): i = text.index('*/', i) + 2; continue
        depth += (c == '{') - (c == '}'); i += 1
    return m.end(), i - 1


def elements(text, start, end):
    """Spans (s, e) of each top-level element of an initializer body."""
    out, depth, i, s = [], 0, start, None
    while i < end:
        if text.startswith('//', i): i = text.index('\n', i); continue
        if text.startswith('/*', i): i = text.index('*/', i) + 2; continue
        c = text[i]
        if s is None and not c.isspace() and c != ',': s = i
        if c in '{(': depth += 1
        elif c in '})': depth -= 1
        elif c == ',' and depth == 0:
            if s is not None: out.append((s, i)); s = None
        i += 1
    if s is not None and text[s:end].strip(): out.append((s, s + len(text[s:end].rstrip())))
    return out


def line_comment_above(text, s):
    """Span of a `//` comment line directly above position s, or None."""
    ls = text.rfind('\n', 0, s) + 1
    prev_end = ls - 1
    prev_start = text.rfind('\n', 0, prev_end) + 1
    line = text[prev_start:prev_end]
    return (prev_start, prev_end) if line.strip().startswith('//') else None


def trailing_comment(text, e):
    """Span of a `// ...` after element end e on the same line, or None."""
    le = text.find('\n', e)
    seg = text[e:le]
    k = seg.find('//')
    return (e + k, le) if k >= 0 else None


# ---------- spec ----------
def load_spec(path):
    spec = json.loads(Path(path).read_text(encoding='utf-8'))
    for key in ('abilities', 'summons', 'animations'):
        spec.setdefault(key, [] if key != 'animations' else {})
    return spec


def check_text(kind, s, limit):
    if not s or len(s) > limit or any(ord(c) > 126 for c in s) or '"' in s or '\\' in s:
        raise SpecError(f'{kind} {s!r}: 1-{limit} plain ASCII characters, no quotes')


def fx_row(key, a):
    def need(d, k, lo, hi, default=None):
        v = d.get(k, default)
        if not isinstance(v, int) or not lo <= v <= hi: raise SpecError(f'animation {key}: {k}={v!r} not in {lo}..{hi}')
        return v
    rgb = lambda k: [need({'v': c}, 'v', 0, 31) for c in a[k]] if len(a.get(k, [])) == 3 else (_ for _ in ()).throw(SpecError(f'animation {key}: {k} needs 3 values 0-31'))
    low, high = rgb('low'), rgb('high')
    frames = need(a, 'frames', 8, 250)
    hits = a.get('hits', [])
    if len(hits) > 3 or any(not 0 < h < frames for h in hits): raise SpecError(f'animation {key}: up to 3 hits inside the frames')
    em = a.get('emitters', [])
    if not 1 <= len(em) <= 3: raise SpecError(f'animation {key}: 1-3 emitters')
    budget, rows = 0, []
    for j, e in enumerate(em):
        if e.get('path') not in PATHS: raise SpecError(f'animation {key}: emitter {j} path one of {PATHS}')
        if e.get('anchor', 'each_target') not in ANCHORS: raise SpecError(f'animation {key}: emitter {j} anchor one of {ANCHORS}')
        r = dict(path=PATHS.index(e['path']), anchor=ANCHORS.index(e.get('anchor', 'each_target')),
                 spawnStart=need(e, 'spawn_start', 0, frames, 0), spawnEnd=need(e, 'spawn_end', 1, frames, frames),
                 perFrame=need(e, 'per_frame', 1, 4, 1), life=need(e, 'life', 4, 120, 40),
                 sizeYoung=need(e, 'size_young', 2, GLOW_MAX, 4), sizeOld=need(e, 'size_old', 2, GLOW_MAX, 8),
                 offsetX=need(e, 'offset_x', -127, 127, 0), offsetY=need(e, 'offset_y', -127, 127, 0),
                 radius=need(e, 'radius', 0, 120, 16), speed=need(e, 'speed', 0, 40, 6), spin=need(e, 'spin', 0, 32, 2),
                 leanStart=need(e, 'lean_start', 0, frames, 0), leanEnd=need(e, 'lean_end', 1, frames, frames),
                 peak=need(e, 'peak', 8, 63, 60))
        if r['spawnEnd'] <= r['spawnStart']: raise SpecError(f'animation {key}: emitter {j} spawn_end must follow spawn_start')
        budget += r['perFrame'] * min(r['life'], r['spawnEnd'] - r['spawnStart'])
        rows.append(r)
    if budget > PARTICLES * 3:
        raise SpecError(f'animation {key}: about {budget} particles requested; the pool holds {PARTICLES} at once')
    snd = (a.get('sounds', [0]) + [0, 0])[:2]
    return dict(key=key, low=low, high=high, frames=frames, fade=need(a, 'fade', 0, 60, 12),
                hits=(hits + [0, 0, 0])[:3], sounds=snd, emitters=rows,
                seed=int(a.get('seed', 0x2c1d9e37)) & 0xffffffff)


# ---------- generation ----------
def placeholder_rows(abil_text):
    s, e = array_span(abil_text, 'gAbilityDefinitions')
    els = elements(abil_text, s, e)
    free, owned = [], {}
    for idx, (a, b) in enumerate(els):
        c = line_comment_above(abil_text, a)
        com = abil_text[c[0]:c[1]].strip() if c else ''
        m = re.match(r'// ADK:(\w+)', com)
        if m: owned[m.group(1)] = idx; continue
        fields = set(re.findall(r'\.(\w+)\s*=', abil_text[a:b]))
        if com == '// ?' and fields <= {'targetMode', 'element'}: free.append(idx)
    return els, free, owned


def message_ids(po, ctx):
    m = re.search(r'msgctxt "%s"\nmsgid "(\d+)"' % ctx, po)
    if not m: raise SpecError(f'{ctx} not in en.po')
    return int(m.group(1))


def set_po(po, num, text):
    pat = re.compile(r'(msgctxt "[^"]*"\nmsgid "%05d"\nmsgstr )((?:".*"\n)+)' % num)
    m = pat.search(po)
    if not m: raise SpecError(f'message {num:05d} missing from en.po')
    return po[:m.start(2)] + f'"{text}"\n' + po[m.end(2):]


def generate(spec, files):
    out = dict(files)
    abil = out['abilities']
    els, free, owned = placeholder_rows(abil)
    fx_keys = list(spec['animations'])
    fx = [fx_row(k, spec['animations'][k]) for k in fx_keys]
    entries = []  # (key, ability dict, is_summon)
    for a in spec['abilities']: entries.append((a['key'], a, False))
    for sm in spec['summons']: entries.append((sm['key'], sm, True))
    keys = [k for k, _, _ in entries]
    if len(set(keys)) != len(keys): raise SpecError('duplicate keys')
    for k in keys:
        if not re.fullmatch(r'[a-z][a-z0-9_]{1,30}', k): raise SpecError(f'key {k!r}: lowercase words and _')
    stale = sorted(set(owned) - set(keys))
    if stale: raise SpecError(f'abilities {stale} exist in the source but not in the spec; ids are never released')
    ids = {}
    for k, a, summon in entries:
        if k in owned: ids[k] = owned[k]; continue
        teach = a.get('class_teachable', not summon)
        # Ashfall's own region first (0x98 on), then other vanilla gaps.
        pool = sorted((i for i in free if (i < 0x100 or not teach) and i not in ids.values()),
                      key=lambda i: (i < 0x98, i))
        if not pool: raise SpecError(f'{k}: no free placeholder row{" below 0x100" if teach else ""}')
        ids[k] = pool[0]
    if len(spec['summons']) + VANILLA_SUMMONS > MAX_SUMMONS: raise SpecError('more than 32 summons')
    po = out['po']
    name0, desc0 = message_ids(po, 'MsgAbilityName'), message_ids(po, 'MsgAbilityDescription')
    # Rewrite ability rows, from the last element back so spans stay valid.
    rows = {}
    for k, a, summon in entries:
        el = a.get('element', 'MARS').upper()
        if el not in ELEMENTS: raise SpecError(f'{k}: element one of {ELEMENTS}')
        anim = a.get('animation')
        if anim not in fx_keys: raise SpecError(f'{k}: animation {anim!r} not defined')
        check_text(f'{k} name', a['name'], 15); check_text(f'{k} description', a['description'], 34)
        tgt = TARGETS.get(a.get('target', 'foes'))
        if not tgt: raise SpecError(f'{k}: target one of {list(TARGETS)}')
        num = lambda f, lo, hi, d: (lambda v: v if isinstance(v, int) and lo <= v <= hi else (_ for _ in ()).throw(SpecError(f'{k}: {f}={v!r} not in {lo}..{hi}')))(a.get(f, d))
        body = [f'        .targetMode = {tgt},',
                f'        .flags = ABILITY_USABLE_IN_BATTLE | {"ABILITY_FORMULA_SUMMON" if summon else "ABILITY_FORMULA_DAMAGE"},',
                f'        .element = ELEMENT_{el},', f'        .icon = {num("icon", 0, 255, 31)},',
                f'        .range = {num("range", 1, 6, 6 if summon else 2)},']
        if not summon: body.append(f'        .ppCost = {num("pp", 1, 99, 10)},')
        body.append(f'        .power = {num("power", 1, 999, 50)},')
        rows[ids[k]] = (f'// ADK:{k} {a["name"]} (generated; edit tools/adk spec)', '{\n' + '\n'.join(body) + '\n    }')
        po = set_po(po, name0 + ids[k], a['name']); po = set_po(po, desc0 + ids[k], a['description'])
    for idx in sorted(rows, reverse=True):
        a, b = els[idx]; c = line_comment_above(abil, a)
        com, body = rows[idx]
        abil = abil[:a] + body + abil[b:]
        if c:
            line = abil[c[0]:c[1]]
            abil = abil[:c[0]] + line[:len(line) - len(line.lstrip())] + com + abil[c[1]:]
    out['abilities'], out['po'] = abil, po
    # Staging and animation rows.
    st = out['staging']
    for table, value in (('gAbilityAnimations', lambda k, a, sm: f'0x{FX_KIND_FIRST + fx_keys.index(a["animation"]):x}' + (' | ANIM_SUMMON' if sm else '')),
                         ('gAbilityStaging', lambda k, a, sm: 'STAGING_SUMMON' if sm else '0')):
        s, e = array_span(st, table); tel = elements(st, s, e)
        for k, a, sm in sorted(entries, key=lambda x: -ids[x[0]]):
            i = ids[k]
            if i >= len(tel): raise SpecError(f'{table} has no row {i:#x}')
            a0, b0 = tel[i]; tc = trailing_comment(st, b0); newv = value(k, a, sm)
            if tc: st = st[:a0] + newv + st[b0:tc[0]] + f'// ADK:{k}' + st[tc[1]:]
            else: st = st[:a0] + newv + st[b0:]
    out['staging'] = st
    # Summon rows between the markers.
    sm_text = out['summons']
    b0 = sm_text.index('    // ADK BEGIN summons'); b1 = sm_text.index('    // ADK END summons')
    head = sm_text[b0:sm_text.index('\n', b0) + 1]
    body = ''
    for sm in spec['summons']:
        d = sm.get('djinn', {})
        cost = [d.get(e.lower(), 0) for e in ELEMENTS]
        if any(not isinstance(c, int) or not 0 <= c <= 9 for c in cost) or sum(cost) == 0:
            raise SpecError(f'{sm["key"]}: djinn needs 1-9 of at least one element')
        flag = sm.get('tablet_flag')
        if flag is not None and not re.fullmatch(r'FLAG_\w+', flag): raise SpecError(f'{sm["key"]}: tablet_flag must be a FLAG_ name')
        body += (f'    // ADK:{sm["key"]} {sm["name"]}\n    {{\n        .abilityId = ABILITY_ADK_{sm["key"].upper()},\n'
                 + (f'        .tabletFlag = {flag},\n' if flag else '')
                 + f'        .djinnRequired = {{{", ".join(map(str, cost))}}},\n    }},\n')
    out['summons'] = sm_text[:b0] + head + body + sm_text[b1:]
    # Generated header and effect rows.
    n = len(spec['summons'])
    diag = spec.get('diagnostic_psynergy')
    if diag and diag not in [a['key'] for a in spec['abilities']]: raise SpecError('diagnostic_psynergy must name an ability')
    h = ['/// @file', '/// Generated by tools/adk/adk.py from its spec; do not edit by hand.', '',
         '#ifndef ALCHEMY_ADK_GENERATED_H', '#define ALCHEMY_ADK_GENERATED_H', '']
    for k, a, sm in entries:
        h.append(f'#define ABILITY_ADK_{k.upper()} 0x{ids[k]:x} ///< {a["name"]}')
    h += ['', f'/// Summons defined: the 16 vanilla summons and {n} generated.',
          f'#define SUMMON_DEFINED_COUNT {VANILLA_SUMMONS + n}',
          '#define ADK_SUMMON_ORDER_TAIL ' + ''.join(f', {VANILLA_SUMMONS + i}' for i in range(n))]
    if diag: h += ['/// The Psynergy the diagnostic ROM puts first in Garet\'s list.', f'#define ADK_DIAG_PSYNERGY ABILITY_ADK_{diag.upper()}']
    h += ['', '#endif', '']
    out['header'] = '\n'.join(h)
    lines = ['// Generated by tools/adk/adk.py from its spec; do not edit by hand.',
             '// One row per effect: kind CANVAS_FX_KIND_FIRST + row (canvas_fx.h).', '',
             'const struct CanvasFxDefinition gCanvasFx_Definitions[] = {']
    for r in fx:
        lines.append(f'    // {r["key"]}')
        lines.append('    {')
        lines.append(f'        .low = {{{", ".join(map(str, r["low"]))}}}, .high = {{{", ".join(map(str, r["high"]))}}},')
        lines.append(f'        .frames = {r["frames"]}, .fadeFrames = {r["fade"]},')
        lines.append(f'        .hitFrames = {{{", ".join(map(str, r["hits"]))}}}, .soundFrames = {{{", ".join(map(str, r["sounds"]))}}},')
        lines.append(f'        .emitterCount = {len(r["emitters"])}, .seed = 0x{r["seed"]:08x},')
        lines.append('        .emitters = {')
        for e in r['emitters']:
            lines.append('            {' + ', '.join(f'.{k} = {v}' for k, v in e.items()) + '},')
        lines.append('        },')
        lines.append('    },')
    lines += ['};', f'const u16 gCanvasFx_Count = {len(fx)};', '']
    out['fx'] = '\n'.join(lines)
    return out, ids


def write_all(changed):
    """Write every changed file, or none: originals are restored on failure."""
    originals = {p: p.read_text(encoding='utf-8') if p.exists() else None for p in changed}
    try:
        for p, text in changed.items():
            tmp = p.with_suffix(p.suffix + '.adk-tmp'); tmp.write_text(text, encoding='utf-8'); os.replace(tmp, p)
    except Exception:
        for p, text in originals.items():
            if text is None: p.unlink(missing_ok=True)
            else: p.write_text(text, encoding='utf-8')
        raise


def read_files():
    return {k: (p.read_text(encoding='utf-8') if p.exists() else '') for k, p in P.items()}


def cmd_generate(spec_path, dry):
    files = read_files()
    out, ids = generate(load_spec(spec_path), files)
    changed = {P[k]: v for k, v in out.items() if v != files[k]}
    for k, i in ids.items(): print(f'{k}: ability {i:#x}')
    for p in changed: print(('would write ' if dry else 'wrote ') + str(p.relative_to(ROOT)))
    if not dry: write_all(changed)
    return 0


def cmd_list():
    _, free, owned = placeholder_rows(P['abilities'].read_text(encoding='utf-8'))
    for k, i in sorted(owned.items(), key=lambda x: x[1]): print(f'{i:#05x} {k}')
    print(f'free placeholder rows: {len(free)} ({sum(1 for i in free if i < 0x100)} below 0x100)')
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest='area', required=True)
    ab = sub.add_parser('abilities').add_subparsers(dest='cmd', required=True)
    g = ab.add_parser('generate'); g.add_argument('spec'); g.add_argument('--dry-run', action='store_true')
    pv = ab.add_parser('preview'); pv.add_argument('spec'); pv.add_argument('key'); pv.add_argument('--out', required=True)
    ab.add_parser('list')
    a = ap.parse_args(argv)
    try:
        if a.cmd == 'generate': return cmd_generate(a.spec, a.dry_run)
        if a.cmd == 'list': return cmd_list()
        from preview import render
        spec = load_spec(a.spec)
        if a.key not in spec['animations']: raise SpecError(f'no animation {a.key}')
        render(fx_row(a.key, spec['animations'][a.key]), a.out); print(f'wrote {a.out} (editor preview, not native)')
        return 0
    except SpecError as e:
        print(f'ERROR {e}; nothing was written', file=sys.stderr); return 1


if __name__ == '__main__':
    sys.exit(main())
