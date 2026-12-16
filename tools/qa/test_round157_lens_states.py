"""Round157 source scope, map-local state strips and full flag combination replay."""
import itertools,re,subprocess,sys,io
from pathlib import Path
from PIL import Image
from test_pass295_continuity import ROOT
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab
BASE='dc55994a48a8d8751ce03ed22602c55cdba7c54a'
MAP='games/tbs/src/map/fab_observatory_desert_hall/'
SCENE='games/tbs/src/scene/observatory_desert.inc'

def old(p):return subprocess.check_output(['git','show',BASE+':'+p],cwd=ROOT)
def at157(p):return subprocess.check_output(['git','show','24e183ab49:'+p],cwd=ROOT)
def rows(text):return [[tuple(int(v,16) for v in c.split(':')) for c in r.split()] for r in text.splitlines()[1:]]

def test_scope_and_exact_collision():
    a=rows(old(MAP+'map.txt').decode()); b=rows(at157(MAP+'map.txt').decode())
    assert len(a)==len(b)==64 and all(len(r)==99 for r in b)
    allowed={(x,y) for cx,cy in ((8,14),(27,15),(17,26)) for x in range(cx-1,cx+2) for y in range(cy-1,cy+2)}
    allowed|={(x,y) for dx,dy in ((6,6),(25,7)) for x in range(dx,dx+5) for y in range(dy,dy+2)}
    for y in range(64):
        for x in range(72):
            assert a[y][x][1:]==b[y][x][1:]
            if (x,y) not in allowed:assert a[y][x]==b[y][x]
    for y in range(1,64):assert all(c==(0,255,0) for c in b[y][72:])
    assert a[32][36:40]==b[32][36:40]
    assert at157(MAP+'map.s')==old(MAP+'map.s')
    assert at157(MAP+'shapes.tsv')==old(MAP+'shapes.tsv')
    for c in 'bcd':assert at157(MAP+f'tiles_{c}.png')==old(MAP+f'tiles_{c}.png')
    assert at157(MAP+'metatiles.tsv').startswith(old(MAP+'metatiles.tsv'))
    a=Image.open(io.BytesIO(old(MAP+'palette.png')));b=Image.open(io.BytesIO(at157(MAP+'palette.png')));assert a.getpalette()[:4*48]==b.getpalette()[:4*48]
    a=Image.open(io.BytesIO(old(MAP+'tiles_a.png')));b=Image.open(io.BytesIO(at157(MAP+'tiles_a.png')))
    for k in range(133):
        x,y=k%32*8,k//32*8;assert a.crop((x,y,x+8,y+8)).tobytes()==b.crop((x,y,x+8,y+8)).tobytes()
    # Nothing outside the lens helpers and initializer insertions changed.
    a=old(SCENE).decode();b=at157(SCENE).decode()
    b=re.sub(r'/\* Generated via Dunforge statepack:.*?\n}\n','',b,flags=re.S)
    b=b.replace('  Observatory_LightLens(flag);\n','')
    b=re.sub(r'    if \(GameFlag_Get\(FLAG_OBSERVATORY_(MOVE|FORCE|REVEAL)\)\) Observatory_LightLens\(FLAG_OBSERVATORY_\1\);\n','',b)
    assert a==b

def test_every_order_and_partial_save_state():
    s=mapfab.Source.get('fab_observatory_desert_hall');d=s.d
    assert not d['issues'];assert max(v&1023 for r in d['mt'] for v in r)<512
    assert max(v>>12 for r in d['mt'] for v in r)<14
    text=(ROOT/SCENE).read_text();f=text.split('static void Observatory_LightLens(s32 flag) {')[1].split('static void Observatory_SetLens')[0]
    sections=re.findall(r'if \(flag == FLAG_OBSERVATORY_(\w+)\) \{(.*?)\}',f,re.S)
    assert [n for n,_ in sections]==['MOVE','FORCE','REVEAL']
    initial=list(d['cells']); patches={}
    for name,code in sections:
        patch={}
        for row in re.findall(r'MapGrid_CopyCells\((\d+),(\d+),(\d+),(\d+),(\d+),(\d+)\);',code):
            sx,sy,n,h,dx,dy=map(int,row);assert h==1 and sx>=96 and sx+n<=123 and dx+n<=48
            for i in range(n):
                v=initial[sy*128+sx+i];dest=dy*128+dx+i
                assert v[1:]==initial[dest][1:]==(0,0);assert v!=initial[dest];patch[dest]=v
        assert len(patch)==9;patches[name]=patch
    assert len(set.union(*(set(v) for v in patches.values())))==27
    for n in range(4):
        for combo in itertools.combinations(patches,n):
            for order in itertools.permutations(combo):
                cells=initial.copy()
                for name in order:
                    for i,v in patches[name].items():cells[i]=v
                for name,patch in patches.items():
                    for i,v in patch.items():assert cells[i]==(v if name in combo else initial[i])
                assert all(a[1:]==b[1:] for a,b in zip(cells,initial))
                # Native-source renderer resolves each independent state without missing words.
                _,missing,_=mapfab.project().render_detailed(s.row,scene_data=dict(d,cells=cells));assert not missing
