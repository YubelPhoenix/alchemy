"""The native ash villagers must remain grounded and their route reproducible."""
import importlib.util
import re
from pathlib import Path
from PIL import Image

ROOT=Path(__file__).resolve().parents[2]
TBS=ROOT/'games/tbs'
SPR=TBS/'src/graphics/sprite'
SCENE=TBS/'src/scene/another_vale.c'


def test_ash_asset_registration_and_animation():
    im=Image.open(SPR/'spr_516.png')
    assert im.size==(32,79*32) and im.mode=='P'
    assert im.crop((0,0,32,32)).getbbox() is None
    for i in range(6):
        start=1+13*i
        assert im.crop((0,start*32,32,(start+1)*32)).getbbox()
    assert len((SPR/'spr_516.tsv').read_text().splitlines())==13
    assert (SPR/'layout.tsv').read_text().splitlines().count('SPR_516')==1
    for f in ('sprites.tsv','spriteja.tsv','spriteit.tsv'):
        lines=(SPR/f).read_text().splitlines()
        assert len([line for line in lines if line.startswith('SPR_516\t')])==1
        assert lines[517].startswith('SPR_516\t')


def test_grounded_staging_and_collision_reviewed_approaches():
    script=ROOT/'tools/dark_story/another_vale_repair/build_people.py'
    spec=importlib.util.spec_from_file_location('ash_people_generator',script)
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    assert all(mod.sample(x,z)==16 and mod.clearance(x,z) for _,_,x,z,_,_ in mod.FOLK)
    assert len({(x,z) for _,_,x,z,_,_ in mod.FOLK})==6
    route=(TBS/'src/scene/another_vale_ash_route.inc').read_text()
    assert all(f'{{{x}, {z}}}' in route for _,_,x,z,_,_ in mod.FOLK)
    points=[(int(x),int(z)) for x,z in re.findall(r'ACTOR_JENNA, 1, [01], 0, (\d+), (\d+)',route)]
    assert points and all(mod.clearance(*p) for p in points)
    assert points[-1]==mod.END


def test_native_ash_trigger_and_no_sliding_pond_shot():
    scene=SCENE.read_text()
    ash=scene.split('static s32 CrumbleAsh(s32 i)')[1].split('static void PondReflection')[0]
    assert 'sWalkRoute' in ash and 'Actor_SetPosition' not in ash
    assert ash.index('dx * dx + dz * dz > 28 * 28')<ash.index('Import_ActorSetAnimation(id, 2 + i * 2)')
    assert 'FILM_PEOPLE' not in scene
    film=(TBS/'src/field/another_vale_film.c').read_text().split('static s32 Film_Pond(void)')[1].split('static void Film_SkyTransform')[0]
    assert 'Film_Sprite(77, 178 | 0x8000, 0)' in film
