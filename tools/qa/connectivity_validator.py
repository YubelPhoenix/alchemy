#!/usr/bin/env python3
"""World connectivity validator: every way between scenes, and whether the ground lets the party reach it.

    python3 tools/qa/connectivity_validator.py [--json OUT] [--markdown OUT] [--no-terrain]

Static, from source. Reads scenes.s (scenes and their maps), scene_exits.h (each scene's entrance and exit names,
owned by the enum block of that scene), every exit table (SCENE_EXIT / SCENE_EXIT_UNLESS), every entrance table
and every TRIGGER_EXIT row, then checks:

  C1 an exit leads to an entrance its destination's entrance table does not list (the party arrives at the default)
  C2 a trigger takes an exit its scene's exit table does not list (Scene_TakeExit falls back to the first exit)
  C3 an exit is listed but no trigger, code or table takes it
  C4 a way is one-way: A leads to B but nothing in B leads back to A (often intended: falls, warps, cutscenes)
  C5 a scene no chain of exits reaches from the Title (ignoring flags: an upper bound on reachability)
  C6 a conditional exit (SCENE_EXIT_UNLESS) is gated by a flag nothing ever sets (bypass or softlock candidate)
  C7 on the scene's decoded engine terrain (tools/qa/collision: native five-probe movement, elevation, stairs and
     bridges included), an exit trigger no entrance can walk to. Scenes with Psynergy triggers, strip-patched
     mechanisms or moving actors are reported as gated, not blocked: their ground changes in play.
  C8 the maritime routes: Port Veylan and the naval dock icons, from the canon registry and the naval flags.

Findings carry stable ids (CONNECT-<check>-<subject>) and an owning tracker row, and feed pass_gate.py like the
other validators. A native traversal (tools/qa/collision/traverse.py, the runner) settles any finding.
"""
import argparse
import json
import re
import sys
from collections import defaultdict, deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / 'collision'))
import campaign_validator as cv  # noqa: E402

SRC = ROOT / 'games/tbs/src'
EXITS_H = ROOT / 'games/tbs/include/scene_exits.h'
SCENES_S = SRC / 'field/scenes.s'
TOKEN_ROWS = (('PortVeylan', 'maritime-e3'), ('Veylan', 'maritime-e3'), ('Alderwatch', 'alderwatch'),
              ('Northroad', 'waystation'), ('Blackmere', 'blackmere'), ('Mournhollow', 'mournhollow'),
              ('Parish', 'parish'), ('Veilrest', 'veilrest'), ('Gaol', 'gaol'), ('Ossuary', 'ossuary'),
              ('Survey', 'survey'), ('Aqueduct', 'aqueduct'), ('UmbralRift', 'rift'), ('Umbral', 'rift'),
              ('CrossboneIsle', 'side-areas'), ('Lunpa', 'side-areas'), ('VaultCave', 'side-areas'),
              ('WorldMap', 'native'))


def snake(name):
    return re.sub(r'(?<=[a-z0-9])(?=[A-Z])', '_', name).lower()


def row_for(scene):
    for token, row in TOKEN_ROWS:
        if token in scene:
            return row
    s = snake(scene)
    for row, prefixes in cv.SEGMENTS:
        if any(s == p or s.startswith(p) for p in prefixes):
            return row
    return None


def parse_scenes():
    text = SCENES_S.read_text()
    equ = {k: int(v, 0) for k, v in re.findall(r'\.equiv\s+(\w+),\s*(0x[0-9a-fA-F]+|\d+)', text)}
    out = {}
    for name, idx in re.findall(r'^\s*scene\s+(\w+)\s*,\s*\w+\s*,\s*\w+\s*,\s*\w+\s*,\s*(\w+)', text, re.M):
        out[name] = equ.get(idx, int(idx, 0) if re.match(r'(0x)?[0-9a-fA-F]+$', idx) else None)
    return out


def parse_exit_names():
    """name -> (scene, value) from the enum blocks of scene_exits.h ('/// SceneId_X's entrances and exits.')."""
    owner, out = None, {}
    text = re.sub(r'///<[^\n]*', '', EXITS_H.read_text())     # trailing notes split values onto later lines
    for m in re.finditer(r'///\s*SceneId_(\w+)\'s|\b([A-Z][A-Z0-9_]+)\s*=\s*(0x[0-9a-fA-F]+|\d+)', text):
        if m.group(1):
            owner = m.group(1)
        elif owner:
            out[m.group(2)] = (owner, int(m.group(3), 0))
    return out


def sources():
    files = sorted(list(SRC.rglob('*.c')) + list(SRC.rglob('*.inc')) + list(SRC.rglob('*.h')))
    return {p: cv.strip_comments(p.read_text(errors='replace')) for p in files}


LOCAL = {}   # enum values defined in scene sources themselves (alderwatch_scene_tables.inc and the like)


def entrance_value(ent, names):
    if ent == 'ENTRANCE_DEFAULT':
        return 0
    if re.match(r'^(0x[0-9a-fA-F]+|\d+)$', ent):
        return int(ent, 0)
    if ent in names:
        return names[ent][1]
    return LOCAL.get(ent, ent)


def parse_tables(texts, names, scene_names=()):
    for t in texts.values():
        for body in re.findall(r'\benum\b[^{;]*\{([^}]*)\}', t):
            for k, v in re.findall(r'\b([A-Z][A-Z0-9_]+)\s*=\s*(0x[0-9a-fA-F]+|\d+)\b', body):
                LOCAL.setdefault(k, int(v, 0))
        for k, v in re.findall(r'^\s*#define\s+([A-Z][A-Z0-9_]+)\s+(0x[0-9a-fA-F]+|\d+)\b', t, re.M):
            LOCAL.setdefault(k, int(v, 0))
    # Scene getters bind tables to scenes: `IS(Veilrest))return veilrestTriggers`, `IS(X)?table:`,
    # `sceneId == (s32)&SceneId_X) { return table;`.
    bound = {}
    for t in texts.values():
        for scene, table in re.findall(r'\b(?:\w*IS)\((\w+)\)\)?\s*(?:\)\s*)?(?:return|\?)\s*(\w+)', t):
            bound.setdefault(table, scene)
        for scene, table in re.findall(r'SceneId_(\w+)\s*\)\s*\{?\s*return\s+(\w+)', t):
            bound.setdefault(table, scene)
    # gaol.c's one table: GAOL_SCENE(scene, entrances, exits, actors, triggers); its last row, 0, is the intake's.
    for t in texts.values():
        for scene, *tables in re.findall(r'GAOL_SCENE\((\w+), (\w+), (\w+), (\w+), (\w+)\)[,;]', t) + [('GaolIntake', *v) for v in re.findall(r'\{0, (intake\w+), (\w+), (\w+), (\w+)\}', t)]:
            for table in tables:
                if table not in ('noActors', 'noTriggers', 'noExits'): bound.setdefault(table, scene)
    # Native tables can be compact (including the closing brace on the same line),
    # use a local enum for the cell behavior, or have a conventional table name.
    # Keep explicit getter bindings ahead of a case-insensitive exact-name fallback.
    scene_by_lower = {name.lower(): name for name in scene_names}
    def table_owner(table, suffix):
        stem = re.sub(r'^[gs](?=[A-Z])', '', table)
        stem = re.sub(r'_?' + suffix + r'$', '', stem)
        return bound.get(table) or scene_by_lower.get(stem.lower())
    exits = defaultdict(list)        # scene -> [dict(name, dest, entrance, unless, file)]
    entrances = defaultdict(dict)    # scene -> {entrance name: (x, z, condition)}
    triggers = defaultdict(list)     # scene -> [(exit name, behavior)]
    referenced = set()               # exit names mentioned outside exit tables (events that take an exit)
    for p, t in texts.items():
        for body in re.findall(r'Exits\[\]\s*=\s*\{(.*?)\};', t, re.S):
            cur = None
            for m in re.finditer(r'SCENE_EXITS\((\w+)\)|SCENE_EXIT(_UNLESS)?\(\s*(\w+)\s*,\s*(\w+)\s*,\s*(\w+)\s*(?:,\s*(\w+))?\s*\)', body):
                if m.group(1):
                    cur = m.group(1)
                elif cur:
                    exits[cur].append(dict(name=m.group(3), dest=m.group(4), entrance=m.group(5), unless=m.group(6),
                                           file=str(p.relative_to(ROOT))))
        for table, body in re.findall(r'struct\s+SceneEntrance\s+(\w+)\[\]\s*=\s*\{(.*?)\};', t, re.S):
            for m in re.finditer(r'\{\s*(\w+)\s*,\s*(\w+)\s*,\s*([^,{}]+?)\s*,\s*[^,{}]+?\s*,\s*([^,{}]+?)\s*,', body):
                ent = m.group(1)
                if ent == 'SCENE_TABLE_END':
                    continue
                # Rooms often share one table (AltmillerCave_GetEntrances): the entrance's own enum block decides.
                scene = names.get(ent, (None,))[0] or table_owner(table, 'Entrances')
                if scene:
                    num = lambda v: int(v) if re.match(r'^-?\d+$', v) else None   # macro coordinates: no terrain start
                    entrances[scene][entrance_value(ent, names)] = (num(m.group(3)), num(m.group(4)), m.group(2), ent)
        for table, body in re.findall(r'struct\s+Trigger\s+(\w+)\[\]\s*=\s*\{(.*?)\};', t, re.S):
            for m in re.finditer(r'\{\s*TRIGGER_EXIT\s*,\s*(\w+)\s*,\s*(?:[^{},]|\([^()]*\))+,\s*(\w+)\s*\}', body):
                scene = names.get(m.group(2), (None,))[0] or table_owner(table, 'Triggers')
                behavior = entrance_value(m.group(1), names)
                if scene and isinstance(behavior, int):
                    triggers[scene].append((m.group(2), behavior))
        stripped = re.sub(r'Exits\[\]\s*=\s*\{.*?\};', ' ', t, flags=re.S)
        stripped = re.sub(r'\{\s*TRIGGER_EXIT[^}]*\}', ' ', stripped)
        referenced |= {w for w in re.findall(r'\b[A-Z][A-Z0-9_]+_TO_[A-Z0-9_]+\b', stripped)}
    # Default entrances: the first row of a table is ENTRANCE_DEFAULT; attribute by the table's other names.
    return exits, entrances, triggers, referenced


_PROJECT = {}
MAX_CELLS = 64 * 64   # larger maps (the world map, big towns) are left to native traversal: the BFS is per-probe slow


def terrain_check(scene, map_index, entrances, triggers, texts_by_scene):
    """C7: from each entrance, which exit-trigger cells the native terrain model reaches."""
    import core
    import sim

    class RowMap(core.Map):
        def __init__(self, row):
            self.root = ROOT
            sys.path.insert(0, str(ROOT / 'tools/qa/map_graphics'))
            import viewer, terrain
            self.viewer, self.terrain = viewer, terrain
            if 'p' not in _PROJECT:
                _PROJECT['p'] = viewer.Project(str(ROOT))
            self.P = _PROJECT['p']
            self.row, self.label = row, self.P.rows[row][0]
            self.d = self.P.load(row)
            self.cells = self.d['cells']
            self.x0, self.z0, self.x1, self.z1 = terrain.bounds(self.d)
            self.gx0, self.gz0 = self.x0 // 16, self.z0 // 16
            self.gx1, self.gz1 = (self.x1 + 15) // 16, (self.z1 + 15) // 16
            if 'lookup' not in _PROJECT:
                _PROJECT['lookup'] = self.P.terrain_tables() if hasattr(self.P, 'terrain_tables') else None
            self.lookup = _PROJECT['lookup']
            self._art = None

    m = RowMap(map_index)
    cells = defaultdict(list)
    for gz in range(m.gz0, m.gz1):
        for gx in range(m.gx0, m.gx1):
            c = m.cell(gx, gz)
            if c:
                cells[c['behavior']].append((gx, gz))
    reached = defaultdict(set)
    if (m.gx1 - m.gx0) * (m.gz1 - m.gz0) > MAX_CELLS:
        raise RuntimeError(f'map {m.label} has {(m.gx1 - m.gx0) * (m.gz1 - m.gz0)} cells: over the static walk budget')
    regions = []   # one search per connected region: entrances inside an earlier region reuse it
    for ent, (x, z, cond, _name) in entrances.items():
        if x is None or z is None:
            continue
        start = m.actor_cell(x, z)
        if start is None:
            continue
        seen = next((r for r in regions if start in r), None)
        if seen is None:
            seen, _ = sim.reach(m, [start])
            regions.append(seen)
        for name, b in triggers:
            if any(c in seen or any((c[0] + dx, c[1] + dz) in seen for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                   for c in cells.get(b, [])):
                reached[name].add(ent)
    return m.label, reached, {name: bool(cells.get(b)) for name, b in triggers}


def analyse(use_terrain=True, only=None):
    scenes = parse_scenes()
    names = parse_exit_names()
    texts = sources()
    exits, entrances, triggers, referenced = parse_tables(texts, names, set(scenes))
    upstream = set(re.findall(r'^\s*scene\s+(\w+)\s*,', cv.git('show', f'{cv.UPSTREAM}:games/tbs/src/field/scenes.s'), re.M))
    camp = cv.analyse()
    never_set = {f['id'].split('-', 2)[2] for f in camp['findings'] if f['id'].startswith('CAMPAIGN-NEVERSET-')}
    findings = []

    def find(check, subject, row, severity, text):
        # Ways that exist unchanged in vanilla Golden Sun work in the original game: report them, but as minor.
        scene = subject.split('-')[0]
        if severity == 'major' and check in ('C1', 'C2', 'C4', 'C7') and scene in upstream and not row_is_ashfall(scene, subject):
            severity, text = 'minor', text + ' [vanilla scene: likely a parser limit, confirm before acting]'
        findings.append(dict(id=f'CONNECT-{check}-{subject}', row=row, severity=severity, evidence='static', text=text))

    def row_is_ashfall(scene, subject):
        return any(tok in subject for tok in ('UMBRAL', 'SURVEY', 'ALDERWATCH', 'VEYLAN', 'NAVAL')) or scene not in upstream

    graph = defaultdict(set)
    for s, rows in exits.items():
        listed = {e['name'] for e in rows}
        for e in rows:
            graph[s].add(e['dest'])
            ev = entrance_value(e['entrance'], names)
            if ev != 0 and e['dest'] in scenes and entrances.get(e['dest']) and ev not in entrances[e['dest']]:
                find('C1', f'{s}-{e["name"]}', row_for(s), 'major',
                     f'{s} exit {e["name"]} leads to {e["dest"]} entrance {e["entrance"]}, which {e["dest"]}\'s entrance '
                     f'table does not list ({e["file"]})')
            if e['unless']:
                if e['unless'] in never_set:
                    find('C6', f'{s}-{e["name"]}', row_for(s), 'critical',
                         f'{s} exit {e["name"]} is conditional on {e["unless"]}, which nothing sets')
            used = any(n == e['name'] for n, _ in triggers.get(s, [])) or e['name'] in referenced
            if not used and e['name'] != 'ENTRANCE_DEFAULT':
                find('C3', f'{s}-{e["name"]}', row_for(s), 'minor', f'{s} lists exit {e["name"]} that no trigger or code takes')
        for name, b in triggers.get(s, []):
            if name not in listed:
                find('C2', f'{s}-{name}', row_for(s), 'major',
                     f'{s} trigger (cell behavior {b}) takes exit {name}, missing from its exit table: the first exit is used')
    for s, dests in graph.items():
        for d in dests:
            if d in scenes and s not in graph.get(d, set()) and d != 'WorldMap' and s != 'WorldMap':
                find('C4', f'{s}-{d}', row_for(s), 'minor', f'one-way: {s} leads to {d}, nothing in {d} leads back')
    # C5: reachability. Roots: the World Map and every scene code sends the party to directly (new game, warps,
    # cutscene transitions: SceneId_ outside exit tables). Flags ignored, so this is an upper bound.
    roots = {'WorldMap'}
    for t in texts.values():
        body = re.sub(r'Exits\[\]\s*=\s*\{.*?\};', ' ', t, flags=re.S)
        roots |= set(re.findall(r'SceneId_(\w+)', body))
    roots &= set(scenes)
    seen, q = set(roots), deque(roots)
    while q:
        s = q.popleft()
        for d in graph.get(s, ()):
            if d not in seen:
                seen.add(d)
                q.append(d)
    for s in scenes:
        if s in seen or s.startswith('Unused') or s in ('FileScreen',) or not s:
            continue
        if s not in exits and s not in entrances:
            continue   # menus and screens without field tables
        find('C5', s, row_for(s), 'major' if row_for(s) else 'minor', f'{s}: no exit chain from the World Map or any scene code warps to reaches it (static, flags ignored)')
    # C7: terrain.
    checked = 0
    if use_terrain:
        for s, trig in sorted(triggers.items()):
            idx = scenes.get(s)
            if idx is None or not entrances.get(s) or s == 'WorldMap' or (only and s not in only):
                continue
            try:
                label, reached, present = terrain_check(s, idx, entrances[s], trig, None)
            except (Exception, SystemExit) as e:  # a map the viewer cannot load is reported, not hidden
                find('C7', f'{s}-load', row_for(s), 'minor', f'{s}: terrain not loadable for the static check ({str(e)[:80]})')
                continue
            checked += 1
            src = ''.join(t for p, t in texts.items() if snake(s).split('_')[0] in p.name)
            gated = bool(re.search(r'PSYNERGY_ON_\w+|_strips\b|MapGrid_Copy|MOVEMENT_TYPE_RESET_ACTION|SC_MOVE', src))
            for name, _ in trig:
                if present.get(name) and not reached.get(name):
                    find('C7', f'{s}-{name}', row_for(s), 'minor' if gated else 'major',
                         f'{s} ({label}): no entrance walks to exit {name} on the decoded terrain'
                         + (' (scene has Psynergy/mechanism/scripted movement: gated, verify the solved state)' if gated else ''))
    # C8: maritime.
    reg = json.loads((ROOT / 'docs/ashfall-canon-registry.json').read_text())
    naval = sorted(f for f in never_set if 'NAVAL' in f)
    for f in naval:
        find('C8', f, 'maritime-e1', 'major', f'{f} gates the naval route and nothing sets it: no natural sailing access yet')
    veylan = [s for s in scenes if 'Veylan' in s]
    for s in veylan:
        if s not in seen:
            find('C8', f'{s}-unreached', 'maritime-e3', 'major', f'{s} is not reached by exits or code transitions')
    return dict(scenes=len(scenes), exit_tables=len(exits), ways=sum(len(v) for v in exits.values()),
                reachable=len(seen), terrain_checked=checked, findings=findings,
                maritime=dict(varethia_sites=len(reg['geography'][0]['sites']), namaris_sites=len(reg['geography'][1]['sites']),
                              veylan_scenes=veylan, naval_flags_never_set=naval))


def markdown(res):
    sev = {'critical': 0, 'major': 1, 'minor': 2}
    md = ['# World connectivity (static)', '',
          f'{res["scenes"]} scenes, {res["exit_tables"]} exit tables, {res["ways"]} ways; {res["reachable"]} scenes reached '
          f'from the World Map and code transitions; terrain checked in {res["terrain_checked"]} scenes. Static evidence: a native traversal '
          'settles each finding.', '', f'Maritime: {res["maritime"]}', '']
    counts = defaultdict(int)
    for f in res['findings']:
        counts[f['id'].split('-')[1]] += 1
    md += ['Counts by check: ' + ', '.join(f'{k} {v}' for k, v in sorted(counts.items())), '']
    for f in sorted(res['findings'], key=lambda f: (sev[f['severity']], f['id'])):
        if f['severity'] != 'minor':
            md.append(f'- **{f["severity"]}** `{f["id"]}` ({f["row"]}): {f["text"]}')
    md += ['', '<details><summary>minor</summary>', '']
    md += [f'- `{f["id"]}` ({f["row"]}): {f["text"]}' for f in res['findings'] if f['severity'] == 'minor']
    return '\n'.join(md + ['', '</details>']) + '\n'


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--json', type=Path, default=ROOT / 'out/validators/connectivity.json')
    p.add_argument('--markdown', type=Path, default=ROOT / 'out/validators/connectivity.md')
    p.add_argument('--no-terrain', action='store_true')
    p.add_argument('--scenes', nargs='*', help='terrain-check only these scenes (default: all)')
    p.add_argument('--ashfall', action='store_true', help='terrain-check only scenes Ashfall added (not in upstream)')
    a = p.parse_args(argv)
    only = set(a.scenes) if a.scenes else None
    if a.ashfall:
        only = set(parse_scenes()) - set(re.findall(r'^\s*scene\s+(\w+)\s*,', cv.git(
            'show', f'{cv.UPSTREAM}:games/tbs/src/field/scenes.s'), re.M))
    res = analyse(not a.no_terrain, only)
    a.json.parent.mkdir(parents=True, exist_ok=True)
    a.json.write_text(json.dumps(res, indent=1) + '\n')
    a.markdown.write_text(markdown(res))
    c = defaultdict(int)
    for f in res['findings']:
        c[f['severity']] += 1
    print(f'{res["ways"]} ways, {res["reachable"]}/{res["scenes"]} scenes reached, terrain in {res["terrain_checked"]}; '
          f'findings {dict(c)}; {a.markdown}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
