"""Live Round235 guard: visual-only seams, exact physical and statepack scope."""
from pathlib import Path
import sys, subprocess, re
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab as m
import nexus_fracture_seams as n
import statepack as sp
from gaol_native_masonry import paint

BASE=n.BASE
MAP=n.MAP

def baseline():
    s=m.Source.get(n.REF)
    _,old,_=m.viewer.grid(n.old_file(MAP/'map.txt').decode())
    mt=m.viewer.table(n.old_file(MAP/'metatiles.tsv').decode(),['u16']*4)
    # Copy the loaded object: no cached state or source files are mutated.
    from copy import copy
    base=copy(s);base.d=dict(s.d,cells=old,mt=mt)
    return base

def test_exact_source_patch_and_full_grid():
    base=baseline();live=m.Source.get(n.REF)
    cells,mt,edits=n.make_patch(base)
    assert tuple(live.d['cells'])==tuple(cells)
    assert tuple(map(tuple,live.d['mt']))==tuple(mt)
    assert len(edits)==191
    assert len(mt)==138
    assert all(a[1:]==b[1:] for a,b in zip(base.d['cells'],cells))
    assert list(map(tuple,base.d['mt']))==mt[:95]
    assert n.STRIPS.read_bytes()==n.old_file(n.STRIPS)
    for name in ('map.s','shapes.tsv','blend.tsv'):
        f=MAP/name;assert f.read_bytes()==n.old_file(f)

def test_existing_tile_words_only_no_transparent_floor():
    base=baseline();live=m.Source.get(n.REF)
    oldwords={w for row in base.d['mt'] for w in row}
    for row in live.d['mt'][95:]:
        assert set(row)<=oldwords
        assert paint(live.d,0,row).getchannel('A').getextrema()==(255,255)

def strips():
    text=n.STRIPS.read_text();names=['sNexusWestSignal','sNexusEastSignal','sNexusConvergenceBridge']
    return [[t for a in re.findall(r'\{(-?\d+), (\d+), (\d+), (\d+), (\d+)\}',text.split(name+'[] = {')[1].split('};')[0]) if (t:=tuple(map(int,a)))[0]>=0] for name in names]

def test_both_packed_orders_keep_exact_physics_and_52_bridge_cells():
    old,new=baseline(),m.Source.get(n.REF)
    def replay(s,order):
        base=[[s.cell(li,x,y) for y in range(42) for x in range(40)] for li in range(3)]
        packed={(sx+i,sy):s.d['cells'][sy*128+sx+i] for group in strips() for sx,sy,w,dx,dy in group for i in range(w)}
        return [sp.grid_of(base,40,42)]+sp.replay(base,packed,[strips()[i] for i in order],40,42)
    a,b=replay(old,[0,1,2]),replay(new,[0,1,2]);c,d=replay(old,[1,0,2]),replay(new,[1,0,2])
    for pair in ((a,b),(c,d)):
        for before,after in zip(*pair):
            assert all(before[k][1:]==after[k][1:] for k in before)
        before,joined=pair[1][0],pair[1][-1]
        added={k for k in before if k[0]<40 and k[1]<42 and before[k][1]==255 and joined[k][1]==0}
        assert added=={(x,y) for x in range(18,22) for y in range(11,24)}
    assert b[-1]==d[-1]

def test_only_two_runtime_source_files_changed():
    changed=set(subprocess.check_output(['git','diff','--name-only',BASE,'--','games/tbs'],cwd=ROOT,text=True).splitlines())
    assert changed=={str((MAP/f).relative_to(ROOT)) for f in ('map.txt','metatiles.tsv')}
