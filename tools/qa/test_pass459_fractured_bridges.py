"""The Fractured Hall's two persisted shortcuts are independent and append-only."""
from pathlib import Path
import re, subprocess, sys, json, io
from PIL import Image
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab as m
import statepack as sp

MAP = 'games/tbs/src/map/fab_rift_fractured/map.txt'
SCENE = 'games/tbs/src/scene/umbral_rift.c'
BASE = 'f15a568533'

def old(path):
    return subprocess.check_output(['git','show',BASE+':'+path],cwd=ROOT,text=True)

def test_packed_independent_world_bridges_preserve_base_and_triggers():
    s=m.Source.get('fab_rift_fractured')
    w,h=s.W,s.H
    assert (w,h)==(44,42)
    cells=m.viewer.grid(old(MAP))[1]
    # Round165 registers an exact art-only delta, never a bridge/geometry waiver.
    edits={(r["x"],r["y"]):r["metatile"] for r in json.loads((ROOT/"docs/ashfall-round165-fractured-convergence.json").read_text())["patch"]}
    for li,(ox,oy) in enumerate(s.offs):
        for y in range(h):
            for x in range(w):
                expected=cells[(y+oy)*128+x+ox]
                if li==0 and (x,y) in edits:
                    assert expected==(9,0,0)
                    expected=(edits[x,y],0,0)
                assert s.cell(li,x,y)==expected
    base=[[s.cell(li,x,y) for y in range(h) for x in range(w)] for li in range(3)]
    spare={(x,y):s.d['cells'][y*128+x] for y in range(2) for x in range(88,128)}
    body=(ROOT/'games/tbs/src/scene/rift_fractured_strips.inc').read_text()
    strips=[]
    for side in ('West','East'):
        text=body.split('sFractured'+side+'Bridge[] = {',1)[1].split('};',1)[0]
        strips.append([tuple(map(int,t)) for t in re.findall(r'\{(\d+), (\d+), (\d+), (\d+), (\d+)\}',text)])
    west,both=sp.replay(base,spare,strips,w,h)
    east,both_reverse=sp.replay(base,spare,strips[::-1],w,h)
    assert both==both_reverse
    base_grid=sp.grid_of(base,w,h)
    for g,side in ((west,'West'),(east,'East'),(both,'Both')):
        added=[]
        for y in range(h):
            for x in range(w):
                a,b=base_grid[x,y],g[x,y]
                if a[1]==0:assert b[1]==0
                if a[1] not in (0,255):assert a==b
                if a[1]==255 and b[1]==0:added.append((x,y))
        want={(x,y) for y in (18,19) for x in (range(13,21) if side=='West' else range(25,32) if side=='East' else list(range(13,21))+list(range(25,32)))}
        assert set(added)==want
        for x,y in want:assert g[x,y][2]==0
    assert all(west[x,y]==base_grid[x,y] for x in range(24,32) for y in (18,19))
    assert all(east[x,y]==base_grid[x,y] for x in range(9,22) for y in (18,19))
    for name in ('map.s','shapes.tsv'):
        p='games/tbs/src/map/fab_rift_fractured/'+name
        assert subprocess.check_output(['git','show',BASE+':'+p],cwd=ROOT)==(ROOT/p).read_bytes()
    prefix='games/tbs/src/map/fab_rift_fractured/'
    assert (ROOT/(prefix+'metatiles.tsv')).read_text().splitlines()[:len(old(prefix+'metatiles.tsv').splitlines())]==old(prefix+'metatiles.tsv').splitlines()
    before=Image.open(io.BytesIO(subprocess.check_output(['git','show',BASE+':'+prefix+'palette.png'],cwd=ROOT))).convert('RGB')
    after=Image.open(ROOT/(prefix+'palette.png')).convert('RGB')
    assert list(before.getdata())[:192]==list(after.getdata())[:192]

def test_existing_gate_and_return_are_unmodified_and_reapply_is_flag_based():
    t=(ROOT/SCENE).read_text();before=old(SCENE)
    a='static void UmbralRift_FracturedGate(void) {'; b='// Optional archive:'
    # The author-approved local Wraith sighting adds one non-gating call and actor.
    current=t.split(a,1)[1].split(b,1)[0]
    current=current.replace('    UmbralRift_WraithGlimpse();\n','').replace('    {SPRITE_YOUNG_WOMAN_IN_GREEN, FLAG_RIFT_WRAITH_GLIMPSED,\n     MOVEMENT_TYPE_STAND, PIXELS(392), 0, PIXELS(56), FACING_SOUTH,\n     TALK_FACING_KEEP, 0},\n','')
    assert current==before.split(a,1)[1].split(b,1)[0]
    init=t.split('s32 UmbralRift_Initialize(void) {',1)[1].split('// Reaching the Memory Room',1)[0]
    for flag,side in (('VALE','West'),('KALAY','East')):
        assert f'if (GameFlag_Get(FLAG_RIFT_FRACTURED_{flag}))\n      UmbralRift_ApplyFracturedBridge(sFractured{side}Bridge);' in init
    assert 'if (!GameFlag_Get(flag))' in t.split('static void UmbralRift_FracturedRemember',1)[1].split('static void UmbralRift_FracturedVale',1)[0]
