#!/usr/bin/env python3
"""Map Factory integration: register generated maps, their scenes and their quest in one transaction.

    integrate.py plan     PLAN.json            unified diff of every change; writes nothing
    integrate.py apply    PLAN.json            writes all changes or none, validates, journals
    integrate.py rollback JOURNAL.json         restores exactly what apply changed (refuses if edited since)

PLAN.json:
    {"id": "demo",
     "maps":   ["specs/demo_yard.json", ...],            Map Factory specs (paths relative to PLAN.json)
     "scenes": {scene_gen config; a scene may give "map": "<spec id>" instead of "reuse_map_of"},
     "quest":  {quest_gen config, optional; may name tables of the scenes above}}

Per map: games/tbs/src/map/fab_<id>/ (built from the spec), one `resource Field_Fab<Label>` line at the end of
the resource directory, one gMaps row borrowing the primary source row's palette and tile sheets, and one
object-list row. Then scene_gen (append-only scene rows, tables, dispatch) and quest_gen (flags, messages,
events) run on the same staged files, so a plan shows the whole change and an apply cannot stop half way.
After writing, the map registry is reloaded and every new map is rendered and re-checked; any failure rolls
the transaction back automatically. Building the ROM and playing it are the next gates (CI / runner).
"""
import argparse, difflib, hashlib, json, os, re, shutil, sys, tempfile, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mapfab  # noqa: E402

ROOT = mapfab.ROOT
sys.path.insert(0, str(ROOT / 'tools/ashfall_devkit/scene'))
sys.path.insert(0, str(ROOT / 'tools/ashfall_devkit/quest'))
DIRECTORY = 'games/tbs/src/system/resource/directory.s'
MAPS_C = 'games/tbs/src/field/maps.c'
OBJECTS = 'games/tbs/objects.tsv'


class Stage:
    """Staged text files: orig is what is on disk (None: new file), files what will be written."""

    def __init__(self):
        self.files, self.orig = {}, {}

    def read(self, rel):
        if rel not in self.files:
            p = ROOT / rel
            self.orig[rel] = self.files[rel] = p.read_text(encoding='utf-8') if p.exists() else None
        return self.files[rel]

    def write(self, rel, text):
        self.read(rel); self.files[rel] = text

    def changed(self):
        return {r: t for r, t in self.files.items() if t != self.orig.get(r)}

    def diff(self):
        out = ''
        for rel, new in sorted(self.changed().items()):
            old = self.orig.get(rel) or ''
            out += ''.join(difflib.unified_diff(old.splitlines(True), new.splitlines(True), f'a/{rel}', f'b/{rel}'))
        return out


def numeric_rows(text):
    m = re.search(r'\bgMaps\s*\[\s*\]\s*=\s*\{(.*?)\n\s*\};', text, re.S)
    return [[int(v) for v in r.split(',')] for r in re.findall(r'\{\{([^{}]+)\}\}', m[1])]


def stage_maps(stage, plan, base, *, prov_root=None, detached_map_review=False):
    """Build and register each map spec; returns {spec id: gMaps row index}."""
    if detached_map_review:
        mapfab.need(set(plan) == {'maps'}, 'detached registration is map-only')
    rows = {}
    entries = mapfab.viewer.directory(stage.read(DIRECTORY)); first = entries.index('Field_Map001')
    nmaps = len(numeric_rows(stage.read(MAPS_C)))
    for i, rel in enumerate(plan.get('maps', [])):
        spec = json.loads((base / rel).read_text())
        mapfab.need(detached_map_review or not spec.get('generator', {}).get('architecture'), 'detached architectural spec requires runtime integration review')
        mapfab.need(spec['id'] not in rows, 'duplicate map id in registration batch')
        b = mapfab.Builder(spec); b.build()
        label = 'Field_Fab' + spec['label']; d = f'{mapfab.MAPDIR}/{mapfab.dirname(spec)}'
        mapfab.need(not (ROOT / d).exists(), f'{d} already exists (integrated before? roll back or rename the spec)')
        mapfab.need(label not in entries, f'{label} already in the resource directory')
        with tempfile.TemporaryDirectory() as t:
            mapfab.write_output(spec, b, Path(t), prov_root=prov_root)
            for f in sorted(os.listdir(t)):
                if f.endswith('.png'):                     # a composite's palette and sheets (binary)
                    stage.binary = getattr(stage, 'binary', {}); stage.binary[f'{d}/{f}'] = Path(t, f).read_bytes()
                else:
                    stage.write(f'{d}/{f}', Path(t, f).read_text())
        # resource directory: one entry after the last table line, before the build stamp
        text = stage.read(DIRECTORY); anchor = '@ Build timestamp'
        mapfab.need(anchor in text, 'resource directory: build timestamp anchor not found')
        own = [label] + ([f'{label}_{k}' for k, _ in mapfab.COMPOSITE_SHEETS] if b.composite else [])
        stage.write(DIRECTORY, text.replace(anchor, ''.join(f'\tresource {r}, {r}\n' for r in own) + anchor, 1))
        offsets = []
        for r in own:
            mapfab.need(r not in entries, f'{r} already in the resource directory')
            entries.append(r); offsets.append(len(entries) - 1 - first)
        # gMaps: header is ours; palette and sheets are the primary row's, or the composite's own
        src = numeric_rows(stage.read(MAPS_C))[b.primary.row]
        text = stage.read(MAPS_C); m = re.search(r'(\bgMaps\s*\[\s*\]\s*=\s*\{.*?)(\n\};)', text, re.S)
        row = '{{' + ', '.join(str(v) for v in (offsets if b.composite else [offsets[0]] + src[1:])) + '}},'
        stage.write(MAPS_C, text[:m.end(1)] + f'\n    {row}' + text[m.end(1):])
        rows[spec['id']] = nmaps + i
        # object list: after the last map object in rom_tail_02
        text = stage.read(OBJECTS); lines = text.split('\n')
        last = max(k for k, l in enumerate(lines) if l.startswith('main\trom_tail_02\tgames/tbs/src/map/'))
        lines.insert(last + 1, f'main\trom_tail_02\t{d}/map'); stage.write(OBJECTS, '\n'.join(lines))
    return rows


def stage_scenes(stage, plan, rows):
    if not plan.get('scenes'):
        return
    import scene_gen
    cfg = json.loads(json.dumps(plan['scenes']))
    for sc in cfg['scenes']:
        if 'map' in sc:
            mapfab.need(sc['map'] in rows, f'scene {sc["name"]}: map {sc["map"]!r} is not one of this plan\'s maps')
            sc['map_index'] = rows[sc.pop('map')]
    scene_gen.validate(cfg)
    g = scene_gen.Gen(cfg, ROOT); g.files, g.orig = stage.files, stage.orig; g.generate()


def stage_quest(stage, plan):
    if not plan.get('quest'):
        return
    import quest_gen
    cfg = plan['quest']; quest_gen.validate(cfg)
    # Explicit ownership, resolved from the current shared tracker policy.
    owner = plan.get('owner')
    mapfab.need(owner in quest_gen.owner_ranges(ROOT), 'quest integration requires an explicit collaboration owner (gpt or claude)')
    g = quest_gen.Gen(cfg, ROOT, owner); g.files, g.orig = stage.files, stage.orig

    def find_table(tbl):                         # staged files first: the scenes above are not on disk yet
        pat = re.compile(r'struct Trigger ' + re.escape(tbl) + r'\[\]')
        for rel, txt in list(stage.files.items()):
            if txt and rel.startswith('games/tbs/src/scene/') and pat.search(txt):
                return rel, txt
        for p in sorted((ROOT / 'games/tbs/src/scene').glob('*')):
            if p.suffix in ('.c', '.inc') and pat.search(p.read_text(errors='replace')):
                rel = str(p.relative_to(ROOT)); return rel, g.read(rel)
        quest_gen.die(f'trigger table {tbl} not found')
    g.find_table = find_table
    g.generate()
    # A trigger row names the quest's handler, so the quest's .inc must be included before the file holding
    # that table (C has no forward reference to a static function). Catch it here, not in the compiler.
    scene = stage.read(cfg['scene_file']); qinc = f'#include "quest_{cfg["id"]}.inc"'
    for n in cfg['npcs']:
        rel, _ = find_table(n['table']); name = Path(rel).name
        if rel != cfg['scene_file']:
            inc = f'#include "{name}"'
            mapfab.need(inc in scene and scene.index(qinc) < scene.index(inc),
                        f'quest include must come before {name} (it holds {n["table"]}): set include_after to an include above it')


def build_stage(plan_path):
    plan = json.loads(Path(plan_path).read_text()); base = Path(plan_path).resolve().parent
    mapfab.need(not plan.get('architecture_review_only'), 'detached architectural review cannot be integrated; author runtime gates and interactions first')
    stage = Stage(); rows = stage_maps(stage, plan, base); stage_scenes(stage, plan, rows); stage_quest(stage, plan)
    return plan, stage, rows


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def validate_tree(plan, rows):
    """Reload the registry from disk and re-check every new map where it now lives."""
    mapfab._PROJECT = None; mapfab.Source._cache.clear()
    P = mapfab.project(); report = {}
    for rel in plan.get('maps', []):
        spec = json.loads((Path(plan['_base']) / rel).read_text()); i = rows[spec['id']]
        mapfab.need(P.rows[i][0] == 'Field_Fab' + spec['label'], f'gMaps row {i} is {P.rows[i][0]}, expected Field_Fab{spec["label"]}')
        P.render(i)                                                    # the registry's renderer accepts it
        r, _ = mapfab.check(spec, ROOT / mapfab.MAPDIR / mapfab.dirname(spec))
        mapfab.need(r['status'] == 'passed', f'{spec["id"]} after integration: {r["summary"]}')
        report[spec['id']] = dict(row=i, scenes=P.scenes.get(i, []), check=r['summary'], budget=r['budget'].get('total'))
    return report


def apply(plan_path):
    """Write everything or nothing. The journal, with every original saved, is on disk before the first file changes, so even
    a killed process can be undone with `rollback JOURNAL.json`; any failure or interrupt here undoes itself."""
    plan, stage, rows = build_stage(plan_path); plan['_base'] = str(Path(plan_path).resolve().parent)
    changed = stage.changed(); binary = getattr(stage, 'binary', {})
    content = {rel: new.encode('utf-8') for rel, new in changed.items()} | dict(binary)
    jdir = ROOT / 'out/mapfab_journal'; jdir.mkdir(parents=True, exist_ok=True)
    backup = Path(tempfile.mkdtemp(prefix=f'integrate-{plan["id"]}-{int(time.time())}-', dir=jdir))
    journal = dict(plan=str(plan_path), time=time.strftime('%Y-%m-%dT%H:%M:%S'), created=[], modified={},
                   after={rel: hashlib.sha256(data).hexdigest() for rel, data in content.items()})
    for rel in content:
        p = ROOT / rel
        if not p.exists():
            journal['created'].append(rel)
        else:
            (backup / rel).parent.mkdir(parents=True, exist_ok=True); shutil.copy2(p, backup / rel); journal['modified'][rel] = str(backup / rel)
    jpath = backup.with_name(backup.name + '.json'); jpath.write_text(json.dumps(journal, indent=1))
    try:
        for rel, data in content.items():
            p = ROOT / rel; p.parent.mkdir(parents=True, exist_ok=True)
            tmp = p.with_name(p.name + '.mapfab-tmp')
            try:
                tmp.write_bytes(data); os.replace(tmp, p)
            finally:
                tmp.unlink(missing_ok=True)
        report = validate_tree(plan, rows)
    except BaseException as e:                                         # SystemExit and Ctrl-C included: undo everything
        rollback(jpath, force=True)
        if isinstance(e, KeyboardInterrupt):
            raise
        return dict(status='failed', error=f'{type(e).__name__}: {e}', rolled_back=True)
    return dict(status='applied', journal=str(jpath), rows=rows, files=sorted(changed), maps=report,
                next=['make tbs-en (or push a dev/*-verify branch: CI builds it)', 'emulator scenario through the runner'])


def rollback(jpath, force=False):
    j = json.loads(Path(jpath).read_text()); edited = []
    for rel, h in j['after'].items():
        p = ROOT / rel
        if p.exists() and sha(p) != h and not (rel in j['modified'] and sha(p) == sha(j['modified'][rel])):
            edited.append(rel)                                         # neither what apply wrote nor the original
    if edited and not force:
        return dict(status='refused', reason='files changed since apply; restore by hand or pass --force', edited=edited)
    for rel, bak in j['modified'].items():
        shutil.copy2(bak, ROOT / rel)
    for rel in j['created']:
        p = ROOT / rel
        if p.exists():
            p.unlink()
        d = p.parent
        while d != ROOT and d.is_dir() and not any(d.iterdir()):
            d.rmdir(); d = d.parent
    return dict(status='rolled_back', restored=sorted(j['modified']), removed=sorted(j['created']), forced_over=edited)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('mode', choices=('plan', 'apply', 'rollback')); ap.add_argument('path'); ap.add_argument('--force', action='store_true')
    ap.add_argument('--diff', help='plan: write the unified diff here instead of stdout')
    a = ap.parse_args(argv)
    try:
        if a.mode == 'plan':
            plan, stage, rows = build_stage(a.path); d = stage.diff()
            if a.diff:
                Path(a.diff).write_text(d)
            r = dict(status='planned', rows=rows, files=sorted(stage.changed()), diff=a.diff or None)
            if not a.diff:
                print(d)
        elif a.mode == 'apply':
            r = apply(a.path)
        else:
            r = rollback(a.path, a.force)
    except (mapfab.FabError, SystemExit) as e:
        r = dict(status='failed', error=str(e))
    print(json.dumps(r, indent=1))
    return 0 if r['status'] in ('planned', 'applied', 'rolled_back') else 1


if __name__ == '__main__':
    sys.exit(main())
