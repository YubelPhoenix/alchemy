"""Round64 terrain state: all unlisted cells and all original trigger cells remain unchanged."""
from pathlib import Path
import subprocess, re
ROOT=Path(__file__).resolve().parents[2]
P='games/tbs/src/map/map_editor_blackmere/map.txt'
BASE='642a6386761b041a9af30a953e9e35b0495ef8b4'
STOCK=((12,2),(13,2),(16,2),(17,2),(21,10),(22,10))
FRONT={(x,22) for x in range(3,27)}|{(x,21) for x in (4,5,6,9,10,11,23,24,25)}|{(x,9) for x in range(5,12)}|{(24,7),(24,8)}

def grid(text):
    lines=text.splitlines();return lines[0],{(x,y):tuple(int(v,16) for v in c.split(':')) for y,r in enumerate(lines[1:]) for x,c in enumerate(r.split())}

def test_exact_terrain_scope():
    ah,a=grid(subprocess.check_output(['git','show',BASE+':'+P],cwd=ROOT,text=True));bh,b=grid(subprocess.check_output(['git','show','0ee568f8d9:'+P],cwd=ROOT,text=True));assert ah==bh and a.keys()==b.keys()  # historical pre-R493 terrain; current scope covered by test_round493_blackmere_architecture
    expected=dict(a);n=0
    for x,y in FRONT:
        w,behavior,shape=a[x,y]
        if behavior==0 and w&4095 in (3,0xe7):
            expected[x,y]=((w&0xf000)|(906+(13*x+7*y+x*y%5)%6),behavior,shape);n+=1
    assert n==34
    for i,(x,y) in enumerate(STOCK):
        w,behavior,shape=a[x,y];assert behavior==255 and shape==0
        assert a[x+40,y]==(840,0,0)
        assert a[80+i*2,0]==a[81+i*2,0]==(26,0,0)
        expected[80+i*2,0]=(w,0,shape);expected[81+i*2,0]=(26,0,0)
    assert b==expected

def test_release_strips_and_gate():
    _,b=grid((ROOT/P).read_text());s=(ROOT/'games/tbs/src/scene/blackmere_ration_strips.inc').read_text()
    rows=[tuple(map(int,m)) for m in re.findall(r'\{(-?\d+), (\d+), (\d+), (\d+), (\d+)\}',s)]
    assert rows[-1]==(-1,0,0,0,0);rows=rows[:-1]
    assert len(rows)==12
    after=dict(b)
    for sx,sy,n,dx,dy in rows:
        assert n==1;after[dx,dy]=b[sx,sy]
    assert set(k for k in b if b[k]!=after[k])==set(STOCK)|{(x+40,y) for x,y in STOCK}
    for x,y in STOCK:
        assert after[x,y]==(b[x,y][0],0,b[x,y][2]);assert after[x+40,y]==(26,0,0)
    for x,y in ((13,3),(26,11)):
        assert after[x,y]==b[x,y] and after[x,y][1]==255;assert after[x+40,y]==(840,0,0)
    src=(ROOT/'games/tbs/src/scene/gaol.c').read_text()
    assert src.count('Apply(sBlackmereRationsReleased)')==1
    assert 'if(GameFlag_Get(FLAG_BLACKMERE_RATIONS_RECONCILED))Apply(sBlackmereRationsReleased);' in src
    assert src.count('GameFlag_Set(FLAG_BLACKMERE_RATIONS_RECONCILED)')==1
