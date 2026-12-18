import io
import subprocess
import sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]
BASE='a190dd2eb6719a8a2ff1994f7b7d52c8c97a796f'
sys.path.insert(0,str(ROOT/'tools/dark_story'))
from kegare_palette import battle,field,portrait,HAIR,EYE_PIXELS
from rear_battle_frames import packed_size

def base(path):
    return subprocess.check_output(['git','show',BASE+':'+path],cwd=ROOT)

def check_sheet(path,size,count,fn):
    old=Image.open(io.BytesIO(base(path)));new=Image.open(ROOT/path)
    a,b=np.array(old),np.array(new)
    assert new.mode=='P' and new.size==(size,size*count)
    assert old.getpalette()[:672]==new.getpalette()[:672]
    assert np.array_equal(a==0,b==0)
    assert np.all(np.any((a!=b).reshape(count,-1),axis=1))
    assert np.array_equal(b,np.array(fn(old)))
    assert b.max()<=223
    return b

def test_battle_frames():
    b=check_sheet('games/tbs/src/graphics/monster/kegare.png',64,12,battle)
    assert packed_size(b)<=16384

def test_field_frames():
    b=check_sheet('games/tbs/src/graphics/sprite/spr_095.png',32,77,field)
    assert np.array_equal(b,np.array(field(Image.open(ROOT/'assets/kegare/field_source.png'))))

def test_protected_assets():
    for path in ['games/tbs/src/system/memory/basic.png','games/tbs/src/graphics/sprite/spr_003.png','games/tbs/src/graphics/sprite/spr_303.png','games/tbs/src/graphics/ui/icons/icon_03.png','assets/kegare/mugshot_32.png','assets/rear_battle/kegare_slash.png','games/tbs/src/graphics/sprite/spr_095.tsv']:
        assert (ROOT/path).read_bytes()==base(path),path

def test_battle_builder_regeneration():
    subprocess.run([sys.executable,'tools/dark_story/build_kegare_art.py'],cwd=ROOT,check=True)


def test_r505_independent_portrait():
    old=Image.open(ROOT/'assets/kegare/mugshot_32.png')
    new=Image.open(ROOT/'games/tbs/src/graphics/ui/icons/icon_71.png')
    expected=portrait(old)
    assert new.size==(32,32) and new.mode=='P'
    assert np.array_equal(np.array(new),np.array(expected))
    assert new.getpalette()==expected.getpalette()
    assert np.array_equal(np.array(old)==14,np.array(new)==14)
    for i in [1,2,3,4,6,15]:
        assert old.getpalette()[i*3:i*3+3]==new.getpalette()[i*3:i*3+3]

def test_r506_teal_restricted_to_eyes():
    b=np.array(Image.open(ROOT/'games/tbs/src/graphics/monster/kegare.png')).reshape(12,64,64)
    for n,f in enumerate(b):
        k=n if n==5 else n-n%2
        assert {(int(x),int(y)) for y,x in zip(*np.where(np.isin(f,list(HAIR))))} <= set(EYE_PIXELS[k])
    f=np.array(Image.open(ROOT/'games/tbs/src/graphics/sprite/spr_095.png'))
    assert not set(f.ravel()).intersection(set(HAIR)-{43,86})
    assert not set(f.ravel()).intersection({12,31})

def test_r506_portrait_eyes_background():
    old=np.array(Image.open(ROOT/'assets/kegare/mugshot_32.png'))
    im=Image.open(ROOT/'games/tbs/src/graphics/ui/icons/icon_71.png'); a=np.array(im);p=im.getpalette()
    assert p[42:45]==[88,104,120] and np.array_equal(a==14,old==14)
    assert p[21:24]==[0,96,96] and p[24:27]==[112,184,168]
    assert a[17,8]==7 and a[17,20]==8
    assert p[27:30]==[24,24,32]


def test_r507_complete_donor_eyes_and_clothing_whites():
    p='games/tbs/src/graphics/monster/kegare.png'
    old=np.array(Image.open(io.BytesIO(base(p)))).reshape(12,64,64)
    new=np.array(Image.open(ROOT/p)).reshape(12,64,64)
    for n in range(12):
        k=n if n==5 else n-n%2
        for x,y in EYE_PIXELS[k]:
            assert new[n,y,x]==old[n,y,x], (n,x,y)
    m=np.array(Image.open(ROOT/'games/tbs/src/graphics/ui/icons/icon_71.png'))
    assert not np.any(m[27:]==15)
    donor=np.array(Image.open(ROOT/'assets/kegare/mugshot_32.png'))
    assert np.array_equal(m[9:27]==15,donor[9:27]==15)
