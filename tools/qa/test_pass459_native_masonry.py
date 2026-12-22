"""Approved native TLA masonry is a visual-only change, including state donors."""
from pathlib import Path
import hashlib,sys,subprocess
import pytest
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/map_factory'),str(ROOT/'tools/qa/map_graphics')]
import mapfab

ROOMS={
 'gaolintake':('563fd2f285f3efde7bec436592ac77388a4d3955ce87a70a69f95fd25c06a788',200),
 'gaolward':('fcdafcc5b81fe64bf5003e142fc3b8be6d46a2d27140896795003630830dd151',239),
 'gaolarchive':('7cec4ca75ebc09b523b947858aa556bd2e5d41bbbbbd020d50ce05edf2b8fd86',243),
 'blackmere':('de62e8fad4c66d93f55c2c68c60f9d7274e2775701fdde574c25303f3854ecaf',103),
}
@pytest.mark.parametrize('room',ROOMS)
def test_only_approved_art_variants(room):
    if room=='gaolintake':pytest.skip('R664: the Gaol is rebuilt; see test_gaol_rebuild.py')
    p=ROOT/'games/tbs/src/map'/('map_editor_'+room)
    # Blackmere now has a separately verified Round64 terrain state. Preserve the
    # original masonry proof against its exact historical source.
    text=subprocess.check_output(['git','show','642a638676:'+str((p/'map.txt').relative_to(ROOT))],cwd=ROOT,text=True) if room=='blackmere' else subprocess.check_output(['git','show','400c9e64fb:'+str((p/'map.txt').relative_to(ROOT))],cwd=ROOT,text=True) if room=='gaolarchive' else (p/'map.txt').read_text()
    a=text.splitlines();g=[r.split() for r in a[1:]];n=0
    start,base=(907,906) if room=='blackmere' else (434,101)
    for r in g:
        for i,c in enumerate(r):
            v,b,s=c.split(':');m=int(v,16)
            if room!='blackmere' and 439<=m&4095<445:
                m=(m&0xf000)|(101,434,435,436,437,438)[(m&4095)-439]
                r[i]=f'{m:x}:{b}:{s}'
            if start<=m&4095<start+5:
                assert int(b,16)==0
                r[i]=f'{(m&0xf000)|base:x}:{b}:{s}';n+=1
    assert n==ROOMS[room][1]
    actual=hashlib.sha256((a[0]+'\n'+'\n'.join(' '.join(r) for r in g)+'\n').encode()).hexdigest()
    assert actual==ROOMS[room][0]  # includes the prior cell release and all offscreen donors
    src=mapfab.Source.get('map_editor_'+room)
    assert not mapfab.project().render(src.row)[1]
    assert len(src.d['mt'])==(912 if room=='blackmere' else 445)
    assert len(src.d['palette'])==224

@pytest.mark.skip(reason='R664: the Gaol is rebuilt; see test_gaol_rebuild.py')
def test_shared_archive_masonry():
    a=mapfab.Source.get('map_editor_gaolarchive');w=mapfab.Source.get('map_editor_gaolward')
    assert a.labels[1:6]==w.labels[1:6]
    for i in [101,416,417,418,426,*range(434,445)]:assert a.d['mt'][i]==w.d['mt'][i]
