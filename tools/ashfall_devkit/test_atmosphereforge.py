"""Detached asset safety and parity with the real RGB555 engine helpers."""
import ctypes, copy, json, subprocess, tempfile
from pathlib import Path
from PIL import Image
import pytest
import atmosphereforge as a

PLAN=Path(__file__).parent/'map_factory/specs/caer_vareth_atmosphere.json'
@pytest.fixture(scope='module')
def plan(): return json.loads(PLAN.read_text())

@pytest.fixture(scope='module')
def uninstalled_authoring_source():
    """Keep the original copy-on-write tests on an unallocated bank. Once the
    exact candidate is installed, use the receipt's preinstallation source,
    never weaken the allocator or pretend an occupied bank is available."""
    root=a.m.ROOT
    original=a.m.Source.get('fab_caer_vareth')
    if not any(e>>12==11 for row in original.d['mt'] for e in row):
        yield
        return
    receipt=json.loads((root/'docs/round429-evidence/emissive-authoring.json').read_text())
    revision=receipt['source_commit']
    with tempfile.TemporaryDirectory(prefix='ashfall-emissive-test-') as td:
        worktree=Path(td)/'source'
        subprocess.run(['git','-C',str(root),'worktree','add','--detach',str(worktree),revision],check=True,capture_output=True)
        try:
            with pytest.MonkeyPatch.context() as mp:
                mp.setattr(a.m,'ROOT',worktree);mp.setattr(a.m,'_PROJECT',None);mp.setattr(a.m.Source,'_cache',{})
                assert not any(e>>12==11 for row in a.m.Source.get('fab_caer_vareth').d['mt'] for e in row)
                yield
        finally:
            subprocess.run(['git','-C',str(root),'worktree','remove','--force',str(worktree)],check=True,capture_output=True)

def test_preview_engine_parity(tmp_path):
    p=tmp_path/'grade.c'; so=tmp_path/'grade.so'
    p.write_text('#include "ashfall_day_night.h"\n'
      'unsigned grade(unsigned c,unsigned g,unsigned e){unsigned s=AshfallTown_Color(c,3,e);'
      'return g<=128?AshfallBattle_Mix(c,s,AshfallBattle_Ease(g)):'
      'AshfallBattle_Mix(s,AshfallTown_Color(c,6,e),AshfallBattle_Ease(g-128));}\n')
    subprocess.run(['cc','-std=c89','-Wall','-Werror','-shared','-fPIC','-O2','-I',str(a.m.ROOT/'games/tbs/include'),str(p),'-o',str(so)],check=True)
    f=ctypes.CDLL(str(so)).grade; f.argtypes=[ctypes.c_uint]*3; f.restype=ctypes.c_uint
    palette=a.m.Source.get('fab_caer_vareth').d['palette']; colors=set(map(a.rgb555,palette))
    for c in colors:
        for g in range(257):
            for e in (0,1): assert a.grade_color(c,g,e)==f(c,g,e)
    assert a.unpack(a.grade_color(a.rgb555((80,48,56)),256,True))==(248,200,88)


def test_copy_on_write(plan,tmp_path,uninstalled_authoring_source):
    s=a.m.Source.get(plan['map']); original=copy.deepcopy(s.d)
    out=tmp_path/'out'; r=a.author(plan,out)
    assert (r['windows'],r['emissive_pixels'],r['new_tiles'],r['slot'])==(6,222,6,191)
    assert r['day_pixel_identical'] and r['mask_exact'] and r['collision_metadata_identical']
    assert s.d==original
    _,cells,_=a.m.viewer.grid((out/'map.txt').read_text())
    assert all(c[1:]==o[1:] and c[0]&0xf000==o[0]&0xf000 for c,o in zip(cells,original['cells']))
    # Reread exported resources, rather than trusting only the in-memory proposal.
    d=copy.deepcopy(original); d['cells']=cells
    d['mt']=a.m.viewer.table((out/'metatiles.tsv').read_text(),['u16']*4)
    with Image.open(out/'palette.png') as im: d['palette']=list(im.convert('RGB').getdata())
    d['art']=[]
    for letter in 'abc':
        with Image.open(out/f'tiles_{letter}.png') as im: d['art'].append((im.width,[v&15 for v in im.getdata()]))
    project=a.m.project()
    for tick in (0,8,31,96,240):
        old,missing,_=project.render_detailed(s.row,scene_data=original,animation_ticks=tick)
        new,miss,_=project.render_detailed(s.row,scene_data=d,animation_ticks=tick)
        assert not missing and not miss and old.tobytes()==new.tobytes(),tick
    # Do not overwrite an existing output package.
    with pytest.raises(FileExistsError): a.author(plan,out)

@pytest.mark.parametrize('bad,reason',[(9,'exclusive bank referenced'),(14,'bank must be a field bank')])
def test_refuse_unsafe_palette(plan,tmp_path,bad,reason,uninstalled_authoring_source):
    p=copy.deepcopy(plan);p['exclusive_bank']=bad
    with pytest.raises(ValueError,match=reason): a.author(p,tmp_path/'out')
    assert not (tmp_path/'out').exists()

def test_mask_drift(plan,tmp_path,uninstalled_authoring_source):
    p=copy.deepcopy(plan);p['sources'][0]['expected_pixels']+=1
    with pytest.raises(ValueError,match='mask changed'): a.author(p,tmp_path/'out')
    assert not (tmp_path/'out').exists()

def test_overlapping_masks(plan,tmp_path,uninstalled_authoring_source):
    p=copy.deepcopy(plan);p['sources'].append(p['sources'][0])
    with pytest.raises(ValueError,match='overlapping emitters'): a.author(p,tmp_path/'out')
    assert not (tmp_path/'out').exists()


def test_installed_emissive_bank_refuses_reapply(plan,tmp_path):
    source=a.m.Source.get(plan['map']); installed=any(e>>12==11 for row in source.d['mt'] for e in row)
    if installed:
        with pytest.raises(ValueError,match='exclusive bank referenced'):a.author(plan,tmp_path/'out')
        assert not (tmp_path/'out').exists()
    else:
        assert not installed
