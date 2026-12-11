#!/usr/bin/env python3
"""Pass 421 diagnostic-only seam/corner fixtures and native movement tests.

Pads replace only water in an ephemeral expanded table. The south original-grid
pad is not asserted to be TLA-compatible. The corner pad intentionally exercises
unapproved synthetic terrain. Neither is regional geography or a release asset.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path
from naval_extended_world import ROOT, TABLE, EXTENT, ExtendedTerrain, address, build, payload

# Rectangles, on the 32-pixel grid. Original south seam, extension south seam,
# and a deliberately artificial hard-edge control.
PADS = {'south-original': (416, 8096, 608, 8288),
        'south-extension': (8992, 8096, 9184, 8288),
        'outer-corner': (12160, 12160, 12288, 12288)}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def add_pads(t, cells):
    edits = []
    for name, (x0, z0, x1, z1) in PADS.items():
        if name == 'south-extension':
            assert cells[z0//32:z1//32, x0//32:x1//32].all()
        for z in range(z0, z1, 32):
            for x in range(x0, x1, 32):
                assert all(t.collision(i, j) in (1, 2, 3, 4)
                           for j in range(z, z+32, 4) for i in range(x, x+32, 4)), (name, x, z)
                for layer, new in ((0, 0x1b), (1, 0xc80)):
                    a, b = address(x, z, layer)
                    old = t.cell(x, z, layer)
                    if old != new:
                        t.blocks[a][b] = format(new, 'x')
                        edits.append([name, x, z, layer, old, new])
    return edits


def prepare(out):
    out.mkdir(parents=True, exist_ok=False)
    t, original, candidate, report, cells = build()
    edits = add_pads(t, cells)
    fixture = payload(t.blocks)
    manifest = dict(base_sha256=digest(original), pass420_terrain_sha256=digest(candidate),
                    fixture_sha256=digest(fixture), pads=PADS, pad_edits=edits,
                    regions=report['regions'], warning=__doc__)
    (out/'original.tsv').write_bytes(original)
    (out/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
    assert (ROOT/TABLE).read_bytes() == original
    (ROOT/TABLE).write_bytes(fixture)
    return manifest


def restore(out):
    m = json.loads((out/'manifest.json').read_text())
    original = (out/'original.tsv').read_bytes()
    assert digest(original) == m['base_sha256']
    assert digest((ROOT/TABLE).read_bytes()) == m['fixture_sha256']
    (ROOT/TABLE).write_bytes(original)


def run_native(a):
    from ashfall_runner import Run
    from naval_readback import loaded_collision
    import save_patch as sp
    a.out.mkdir(parents=True, exist_ok=False)
    t = ExtendedTerrain(block_rows=656)
    manifest = json.loads(a.manifest.read_text())
    assert digest((ROOT/TABLE).read_bytes()) == manifest['fixture_sha256']
    cases = [('east-seam', 8164, 3820, 'x', 'RIGHT', 'LEFT'),
             ('south-original', 512, 8164, 'z', 'DOWN', 'UP'),
             ('south-extension', 9088, 8164, 'z', 'DOWN', 'UP'),
             ('outer-corner', 12248, 12248, None, None, None)]
    results = []
    def persist():
        tmp=a.out/'report.json.tmp'
        tmp.write_text(json.dumps(results,indent=2,default=str)+'\n')
        tmp.replace(a.out/'report.json')
    for name, x, z, axis, forward, reverse in cases:
        out = a.out/name
        r = Run({'name':name, 'start':{'mode':'diagnostic','scene':'SceneId_WorldMap',
                 'entrance':22,'xz':[x,z],'flags':['0x90a','0x93e']}}, a.rom, a.elf,
                Path('/tmp'), out, a.base_save, 'headless')
        d = dict(name=name, ok=False, observations=[], rom_sha256=r.rep['rom_sha256'], elf_sha256=r.rep['elf_sha256'])
        results.append(d); persist()
        def observe(label):
            m = r.snap()
            r.s.shot(out/(label+'.png'))
            assert m['scene'] == r.scene_id('SceneId_WorldMap'), m
            cx, cz = int(m['x']), int(m['z'])
            lower = r.g.read(0x06004000,4096); upper = r.g.read(0x06005000,4096); shapes = r.g.read(0x0202c000,4096)
            errors = []; n = 0
            for b in range(cz//4*4-64,cz//4*4+64,4):
                for c in range(cx//4*4-64,cx//4*4+64,4):
                    if not (0 <= c < EXTENT and 0 <= b < EXTENT):
                        continue # rendered sentinel is not the collision API's hard boundary
                    want=t.collision(c,b); actual=loaded_collision(lower,upper,shapes,c,b); n+=1
                    if want!=actual:errors.append([c,b,want,actual])
            view = struct.unpack('<I',r.g.read(r.sym['gMapGridWork'],4))[0]
            origin = struct.unpack('<I',r.g.read(view,4))[0]
            camx,_,camz = struct.unpack('<iii',r.g.read(origin,12))
            d['observations'].append(dict(label=label, position=[m['x'],m['z']],
                                          camera=[camx/65536,camz/65536],samples=n,mismatches=errors))
            persist()
            assert not errors, errors[:8]
            return m
        try:
            r.make_save(); r.start_session(r.save); r.boot(); r.s.run(60)
            m=observe('arrival'); assert abs(m['x']-x)<=1 and abs(m['z']-z)<=1,m
            if axis:
                r.s.hold([forward], 96); r.s.run(4); m=observe('forward')
                assert m[axis]>8192, m
                r.s.hold([reverse], 128); r.s.run(4); m=observe('reverse')
                assert m[axis]<8192, m
                if name=='east-seam':
                    # Start/pause and close with B. Then prove normal movement survives.
                    r.s.press('START',1.0); r.s.shot(out/'pause.png'); r.s.press('B',1.0)
                    m=observe('resume'); before=m[axis]
                    r.s.hold([forward],96); r.s.run(4); m=observe('after-menu-walk')
                    assert m[axis]>before+8 and m[axis]>8192,m
                    r.step(90,{'native_save':{'flags':[]}})
                    b=sp.Sav(r.saved.read_bytes()).buffer(0)
                    sx,sz=sp.sb_get(b,'x')/65536,sp.sb_get(b,'z')/65536
                    assert sx>8192,(sx,sz)
                    r.step(91,{'reload':True}); r.s.run(60); m=observe('reload')
                    assert (m['x'],m['z'])==(sx,sz),m
            else:
                # Pads reach the actual engine edge. Prove ordinary controller
                # movement reaches the boundary but does not wrap across it.
                def pressure(keys, frames, label):
                    # Observe the actual moving leader every eight frames, not
                    # just the endpoint. Native steering slides along obstacles.
                    trace=[]
                    for _ in range(frames//8):
                        r.s.hold(keys,8); pos=r.snap()
                        trace.append([pos['x'],pos['z']])
                        assert 0<=pos['x']<EXTENT and 0<=pos['z']<EXTENT,pos
                    d.setdefault('boundary_trace',{})[label]=trace; persist()
                    r.s.run(60)
                    pos=observe(label)
                    camera=d['observations'][-1]['camera']
                    assert max(abs(camera[0]-pos['x']),abs(camera[1]-pos['z']))<=2,(pos,camera)
                    return pos
                m=pressure(['RIGHT'],192,'east-edge')
                assert EXTENT-16<m['x']<EXTENT,m
                # The engine's steering may slide down the east boundary.
                # Record a simultaneous corner approach before the next test.
                assert any(px>EXTENT-16 and pz>EXTENT-16 for px,pz in d['boundary_trace']['east-edge']),m
                m=pressure(['DOWN'],192,'south-edge')
                assert EXTENT-16<m['z']<EXTENT,m
                m=pressure(['RIGHT','DOWN'],96,'diagonal-pressure')
                assert max(m['x'],m['z'])>EXTENT-16,m
                m=pressure(['LEFT','UP'],96,'retreat')
                assert m['x']<EXTENT-16 and m['z']<EXTENT-16,m
            d['ok']=True
        except Exception as e:
            d['error']=repr(e); print(name,repr(e),flush=True)
            if hasattr(r,'s'):
                try:r.s.shot(out/'failure.png')
                except Exception:pass
        finally:
            if hasattr(r,'s'):r.s.stop()
            persist()
        print(name,d['ok'],flush=True)
    return int(not all(d['ok'] for d in results))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=['prepare','restore','native'])
    p.add_argument('--out',type=Path,required=True)
    for k in ('rom','elf','base-save','manifest'):p.add_argument('--'+k,type=Path)
    a=p.parse_args()
    if a.action=='prepare':print(json.dumps(prepare(a.out),indent=2));return 0
    if a.action=='restore':restore(a.out);return 0
    if any(getattr(a,k) is None for k in ('rom','elf','base_save','manifest')):p.error('native requires --rom --elf --base-save --manifest')
    return run_native(a)

if __name__=='__main__':raise SystemExit(main())
