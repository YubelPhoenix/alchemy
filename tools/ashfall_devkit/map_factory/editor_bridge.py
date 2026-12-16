"""Detached editor registration proof for a new composite map. Never installs game content.

Uses the real integration planner and patched GS Map Editor, on a private copy
of games/. The original checkout is read-only. Compiles every registered local
asset; editor grid writeback must preserve the entire raw compiled grid. No
scene registration, runtime approval or native execution is implied.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

import integrate
import mapfab


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def private_files(root, paths, folder):
    """Resolve every path; a resource must be a distinct file in this map."""
    resolved = [Path(p).resolve() for p in paths if p]
    require(len(resolved) == len(paths) == len(set(resolved)), 'missing or aliased local resources')
    require(all(p.is_file() and p.parent == folder.resolve() and p.is_relative_to(root.resolve()) for p in resolved),
            'resource is not private to the candidate folder')
    return resolved


def review(spec_path, editor, output, compiler):
    root = integrate.ROOT.resolve()
    output = Path(output).resolve()
    require(not output.exists() and not output.is_relative_to(root), 'output must be new and outside source checkout')
    require(not output.is_relative_to(Path(editor).resolve()), 'output must be outside editor checkout')
    spec = json.loads(Path(spec_path).read_text())
    require(spec.get('composite') is True, 'requires composite with private palette and sheets')
    require(re.fullmatch(r'[a-z][a-z0-9_]*', spec['id']) and re.fullmatch(r'[A-Z][A-Za-z0-9]*', spec['label']), 'unsafe map identifier')
    require(not spec.get('locked'), 'review supports new unlocked map only')
    output.mkdir()
    plan_dir = output / 'plan'; plan_dir.mkdir()
    (plan_dir / 'spec.json').write_text(json.dumps(spec))
    # The planner uses actual source and builds a new resource row, never apply().
    stage = integrate.Stage()
    rows = integrate.stage_maps(stage, {'maps': ['spec.json']}, plan_dir, prov_root=output / 'provenance')
    shadow = output / 'shadow'
    shutil.copytree(root / 'games', shadow / 'games')
    changes = {r: t.encode('utf-8') for r, t in stage.changed().items()}
    changes.update(getattr(stage, 'binary', {}))
    for rel, data in changes.items():
        path = shadow / rel
        require(path.resolve().is_relative_to(shadow.resolve()), 'unsafe stage path')
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    sys.path.insert(0, str(Path(editor).resolve()))
    from gsmap.project import Project
    from gsmap import grid
    p = Project(str(shadow))
    key = 'Fab' + spec['label']; label = 'Field_' + key
    info = p.maps[key]
    folder = shadow / mapfab.MAPDIR / mapfab.dirname(spec)
    require(info.gmaps_rows() == {rows[spec['id']]}, 'wrong map registration row')
    labels = [info.resources['palette'], *info.resources['blocks'], info.resources['sheet_d']]
    require(labels == [f'{label}_{k}' for k, _ in mapfab.COMPOSITE_SHEETS], 'incorrect composite resource labels')
    paths = private_files(shadow, [p.label_path(k) for k in labels], folder)
    # Independent registry covers even maps not discovered by the editor.
    registry = mapfab.viewer.Project(shadow)
    row = rows[spec['id']]
    require(registry.rows[row] == [label, *labels], 'independent registry mismatch')
    for path in paths:
        rel = path.relative_to(shadow).as_posix()
        require(registry.physical[rel] == {row}, f'shared candidate resource {path.name}')
    independent_render, missing = registry.render(row)
    require(not missing, f'forge renderer has missing resources: {missing}')
    independent_render.save(output / 'forge-render.png')
    # Compile each referenced local resource, using its original filename suffix.
    encoded = output / 'encoded'; encoded.mkdir()
    hashes = {}
    for name in re.findall(r'\.incbin "([^"]+)"', (folder / 'map.s').read_text()):
        packed = Path(name).name
        stem = packed.split('.')[0]
        suffix = '.txt' if stem == 'map' else '.png' if stem in ['palette','tiles_a','tiles_b','tiles_c','tiles_d'] else '.tsv'
        src = folder / (stem + suffix)
        require(src.is_file() and (shadow / name).parent == folder, 'nonlocal or missing packed resource')
        dest = encoded / packed
        subprocess.run([str(compiler), str(src), str(dest)], check=True, timeout=30)
        hashes[packed] = {'source_sha256': sha(src.read_bytes()), 'encoded_sha256': sha(dest.read_bytes()), 'bytes': dest.stat().st_size}
    # Exercise the actual editor write API, preserving explicit block indices.
    src = Path(info.grid_path()); before = src.read_bytes()
    g = grid.load(str(src)); value = p.resolved_blocks(info)[0][0]
    before_render = p.render(info); before_render.save(output / 'editor-before.png')
    raw_before = encoded / 'before.grid'; raw_after = encoded / 'after.grid'
    subprocess.run([str(compiler), str(src), str(raw_before)], check=True, timeout=30)
    result = p.apply_edits(info, [{'plane':'block','x':0,'y':0,'value':value}], preserve_raw_blocks=True)
    require({Path(x).resolve() for x in result['saved']} == {src.resolve()}, 'unexpected editor write')
    after = grid.load(str(src))
    require(all(g.plane(k).cells == after.plane(k).cells for k in grid.PLANES), 'raw grid planes changed')
    subprocess.run([str(compiler), str(src), str(raw_after)], check=True, timeout=30)
    require(raw_before.read_bytes() == raw_after.read_bytes(), 'compiled grid changed')
    require(before_render.tobytes() == p.render(info).tobytes(), 'editor pixels changed')
    # Exercise a real block edit in the shadow, and independently compare
    # all physical records. This is diagnostic only, never proposed art.
    edited = None
    if len(p.load_metatiles(info).rows) > 1:
        replacement = (value & 0xF000) | ((value + 1) & 0xFFF)
        if (replacement & 0xFFF) >= len(p.load_metatiles(info).rows):
            replacement = value & 0xF000
        require(replacement != value, 'edit must change a block')
        r = p.apply_edits(info, [{'plane':'block','x':0,'y':0,'value':replacement}], preserve_raw_blocks=True)
        require({Path(x).resolve() for x in r['saved']} == {src.resolve()}, 'unexpected real edit write')
        changed = grid.load(str(src))
        for k in ('collision', 'shape'):
            require(changed.plane(k).cells == g.plane(k).cells, f'{k} changed during block edit')
        differences = [(x,y) for y in range(128) for x in range(128)
                       if changed.plane('metatile').cells[y][x] != g.plane('metatile').cells[y][x]]
        require(differences == [(0,0)], 'unexpected metatile changes')
        edited = dict(at=[0,0], old=value, new=replacement, changed_records=1)
    # A no-op is not a reason to canonicalize the authored text.
    src.write_bytes(before)
    require(all((shadow / r).read_bytes() == data for r, data in changes.items()), 'staged source drift')
    nested = [m for m in p.maps.values() if 'alderwatch' in Path(m.folder).parts]
    for m in nested:
        require(m.resources is not None, f'nested map {m.number} is not registered')
        require(p.render(m).size == (m.size[0]*16, m.size[1]*16), 'nested render size mismatch')
    # Legacy animation editing remains unsupported by the editor; verify
    # compiled script and simulator separately, do not claim write support.
    animation = None
    if 'ANIMATION' in info.sources:
        from gsmap.tileanim import TileAnimations
        panel = TileAnimations(p).read(info)
        _, sim = registry.animation_state(row, 60)
        animation = dict(editor_editable=panel['editable'], simulation=sim,
                         compiled='tileset_anims.script.lz' in hashes)
    report = dict(status='detached-static-pass', row=rows[spec['id']], map=key, private_resources=[x.name for x in paths],
                  encoded=hashes, grid_records=128*128, raw_grid_equal=True, editor_pixels_equal=True,
                  exact_noop_source_restored=True, nested_alderwatch=sorted(m.number for m in nested), registered_changes=sorted(changes),
                  diagnostic_block_edit=edited, animation=animation,
                  independent_registry_verified=True, independent_render_missing=0,
                  native_verified=False, gameplay_installed=False)
    (output / 'report.json').write_text(json.dumps(report, indent=2)+'\n')
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('spec', type=Path); parser.add_argument('--editor', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True); parser.add_argument('--compiler', type=Path, default=integrate.ROOT/'tools/out/ags-graphics')
    a = parser.parse_args(); print(json.dumps(review(a.spec, a.editor, a.out, a.compiler.resolve()), indent=2))
