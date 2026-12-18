"""R627 native field reflection and continuity guardrails."""
from pathlib import Path
import importlib.util
import re
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]
TBS=ROOT/'games/tbs'
SPR=TBS/'src/graphics/sprite'
SCENE=(TBS/'src/scene/another_vale.c').read_text()
FILM=(TBS/'src/field/another_vale_film.c').read_text()

def test_reflection_art_native_palette_and_distinct_eye():
    with Image.open(SPR/'spr_517.png') as im, Image.open(SPR/'spr_252.png') as original:
        assert im.size==(32,23*32)
        assert im.mode=='P' and im.getpalette()==original.getpalette()
        assert max(im.tobytes())<=223
        assert not im.crop((0,0,32,32)).getbbox()
        assert len({im.crop((0,i*32,32,(i+1)*32)).tobytes() for i in range(7,15)})>=6
        assert im.crop((0,7*32,32,8*32)).tobytes()!=im.crop((0,15*32,32,16*32)).tobytes()
    for name in ('sprites','spriteja','spriteit'):
        assert (SPR/f'{name}.tsv').read_text().splitlines()[518].startswith('SPR_517\t')

def test_pond_reflection_is_native_and_noncolliding():
    pond=SCENE.split('static void PondReflection(void)')[1].split('static void TheWiseOneIsWatching')[0]
    assert 'reflection->collisionFlags = 0;' in pond
    assert 'reflection->motionFlags = 0;' in pond
    assert 'Actor_SetSpriteFlags(reflection, 0)' in pond
    assert 'Actor_SetPosition(ACTOR_JENNA' not in pond
    assert 'FILM_POND' not in SCENE
    assert 'if (complete)\n    PondReflection();' in SCENE
    assert 'pose = f < WATCH_TEXT_FRAME ? 2 : 3;' in FILM

def test_reflection_is_water_not_monument_or_bank():
    p=ROOT/'tools/dark_story/another_vale_repair/build_people.py'
    spec=importlib.util.spec_from_file_location('pond_map',p)
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    x=int(re.search(r'#define POND_REFLECTION_X (\d+)',SCENE)[1]);z=int(re.search(r'#define POND_REFLECTION_Z (\d+)',SCENE)[1])
    for xx in range(x-12,x+13,4):
        for zz in range(z-22,z+1,4):
            assert mod.S.cell(0,xx//16,zz//16)[1]==255
