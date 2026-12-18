"""Map-only benchmark registration in an isolated checkout. No scene or quest installation."""
import argparse
import json
from pathlib import Path
import shutil
import re
import struct
import tempfile
import subprocess
import sys

import integrate
import mapfab
from editor_bridge import require, sha, private_files


def validate_batch(paths):
    specs = [json.loads(Path(p).read_text()) for p in paths]
    require(bool(specs), 'empty map batch')
    for spec in specs:
        mapfab.validate(spec)
        require(not spec.get('locked'), 'locked regeneration not supported')
    for key in ('id', 'label'):
        require(len({s[key] for s in specs}) == len(specs), f'duplicate {key}')
    return specs


def review(paths, editor, output, compiler):
    root = integrate.ROOT.resolve()
    output = Path(output).resolve()
    editor = Path(editor).resolve()
    require(not output.exists() and not output.is_relative_to(root) and not output.is_relative_to(editor), 'require new external output')
    specs = validate_batch(paths)
    output.mkdir()
    plan = output / 'plan'; plan.mkdir()
    for spec in specs:
        (plan / (spec['id']+'.json')).write_text(json.dumps(spec))
    stage = integrate.Stage()
    rows = integrate.stage_maps(stage, {'maps':[s['id']+'.json' for s in specs]}, plan,
                                prov_root=output/'provenance', detached_map_review=True)
    changes = {r:t.encode() for r,t in stage.changed().items()}
    changes.update(getattr(stage,'binary',{}))
    allowed = {integrate.DIRECTORY, integrate.MAPS_C, integrate.OBJECTS}
    folders = [f'{mapfab.MAPDIR}/{mapfab.dirname(s)}/' for s in specs]
    require(all(r in allowed or any(r.startswith(f) for f in folders) for r in changes), 'unexpected registration write')
    shadow = output / 'shadow'; shadow.mkdir()
    shutil.copytree(root/'games',shadow/'games')
    for rel,data in changes.items():
        target = shadow / rel
        require(target.resolve().is_relative_to(shadow), 'unsafe path')
        target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
    original = mapfab.viewer.Project(root); registry = mapfab.viewer.Project(shadow)
    require(registry.rows[:len(original.rows)] == original.rows, 'original rows changed')
    require(registry.scenes == original.scenes, 'scene registry changed')
    sys.path.insert(0,str(editor))
    from gsmap.project import Project
    from gsmap import grid
    p = Project(str(shadow)); reports = []
    for s in specs:
        row=rows[s['id']]; key='Fab'+s['label']; label='Field_'+key
        info=p.maps[key]; folder=shadow/mapfab.MAPDIR/mapfab.dirname(s)
        require(info.gmaps_rows()=={row} and registry.rows[row][0]==label, 'wrong registered row')
        require(not registry.scenes.get(row), 'diagnostic map unexpectedly reachable')
        labels=registry.rows[row][1:]
        if s.get('composite'):
            require(labels==[f'{label}_{k}' for k,_ in mapfab.COMPOSITE_SHEETS], 'wrong local labels')
            resources=private_files(shadow,[p.label_path(k) for k in labels],folder)
            require(all(registry.physical[x.relative_to(shadow).as_posix()]=={row} for x in resources),'shared composite resource')
        else:
            resources=[]
            for i,k in enumerate(labels):
                require(k in original.labels and registry.labels[k]==original.labels[k], 'borrowed resource label changed')
                rel=registry.source(registry.labels[k], 'PALETTE' if i==0 else 'TILE')
                require((shadow/rel).read_bytes()==(root/rel).read_bytes(), 'borrowed resource altered')
                resources.append(shadow/rel)
        out=output/s['id'];out.mkdir()
        image,missing,_=registry.render_detailed(row,blend_report=mapfab.blend_report(registry.load(row)));require(not missing,'missing registered render resources')
        image=image.convert('RGB')
        image.save(out/'registered.png')
        b=mapfab.Builder(s);b.build(); expected=mapfab.render(b)
        require(expected.size==image.size and expected.tobytes()==image.tobytes(), 'registered renderer differs from builder')
        # The editor's unblended view need not equal the forge blend model.
        src=Path(info.grid_path());before=src.read_bytes();g=grid.load(str(src))
        editor_before=p.render(info);editor_before.save(out/'editor.png')
        value=p.resolved_blocks(info)[0][0]
        dest=out/'before.grid';subprocess.run([str(compiler),str(src),str(dest)],check=True,timeout=30)
        result=p.apply_edits(info,[{'plane':'block','x':0,'y':0,'value':value}],preserve_raw_blocks=True)
        require({Path(x).resolve() for x in result['saved']}=={src.resolve()}, 'unexpected editor write')
        after=grid.load(str(src));require(all(g.plane(k).cells==after.plane(k).cells for k in grid.PLANES),'grid plane changed')
        end=out/'after.grid';subprocess.run([str(compiler),str(src),str(end)],check=True,timeout=30)
        require(dest.read_bytes()==end.read_bytes() and editor_before.tobytes()==p.render(info).tobytes(),'editor roundtrip mismatch')
        src.write_bytes(before)
        reports.append(dict(id=s['id'],row=row,art='private' if s.get('composite') else 'borrowed-unchanged',resources=[x.relative_to(shadow).as_posix() for x in resources],grid_records=16384,grid_sha256=sha(dest.read_bytes()),render_sha256=sha(image.tobytes()),native_verified=False))
    require(all((shadow/r).read_bytes()==data for r,data in changes.items()),'staged source drift')
    result=dict(status='detached-map-registration-pass',maps=reports,changed_files=sorted(changes),scene_registration=False,gameplay_installed=False)
    (output/'report.json').write_text(json.dumps(result,indent=2)+'\n')
    return result


def linked_payloads(shadow, report, rom, elf, nm, compiler):
    """Check every map-local linked payload against a fresh native encoding.

    This is additional to the independent gMaps/graphics pointer audit. No
    claim about native scene access is made by inspecting ROM bytes.
    """
    shadow=Path(shadow).resolve(); data=Path(rom).read_bytes()
    symbols={}
    for line in subprocess.check_output([str(nm),str(elf)],text=True,timeout=30).splitlines():
        parts=line.split()
        if len(parts)==3: symbols[parts[2]]=int(parts[0],16)
    results=[]
    for row in report['maps']:
        folder=shadow/mapfab.MAPDIR/('fab_'+row['id'])
        assembly=(folder/'map.s').read_text()
        label=re.search(r'^Field_\w+(?=:)',assembly,re.M).group()
        start=symbols[label]-0x08000000
        require(0<=start and start+60<=len(data),'map header outside ROM')
        offsets=struct.unpack_from('<6I',data,start+36)
        for kind,offset in zip(('METATILES','SHAPES','GRID','ANIMATION','BLEND','MARKERS'),offsets):
            match=re.search(r'^\.L'+re.escape(label)+r'_'+kind+r':\s*\n\s*\.incbin "([^"]+)"',assembly,re.M)
            if not match:
                if kind!='MARKERS': require(offset==0,'unexpected linked payload')
                continue
            packed=Path(match[1]); src=shadow/mapfab.viewer.Project.source(str(packed),kind)
            require(src.parent==folder and src.is_file(),'nonlocal payload')
            with tempfile.TemporaryDirectory() as tmp:
                out=Path(tmp)/packed.name
                subprocess.run([str(compiler),str(src),str(out)],check=True,timeout=30)
                encoded=out.read_bytes()
            require(offset>=60 and start+offset+len(encoded)<=len(data),'invalid linked payload range')
            require(data[start+offset:start+offset+len(encoded)]==encoded,'linked payload differs: '+str(packed))
            results.append(dict(id=row['id'],kind=kind,bytes=len(encoded),sha256=sha(encoded)))
    return results


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('spec',nargs='+',type=Path);p.add_argument('--editor',required=True,type=Path);p.add_argument('--out',required=True,type=Path);p.add_argument('--compiler',default=integrate.ROOT/'tools/out/ags-graphics',type=Path)
    a=p.parse_args();print(json.dumps(review(a.spec,a.editor,a.out,a.compiler.resolve()),indent=2))
