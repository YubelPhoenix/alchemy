"""Host scope: animated bridge copy order and physical grid preservation."""
from pathlib import Path
import sys, subprocess, re
from test_pass295_continuity import ROOT, section, run_c
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab as m
import statepack as sp
BASE='e6a193c30c122b2dab9d8eb2b068cc4a10704c24'

def test_bridge_animation_exact_final_grid_and_direction():
    code=section('umbral_rift.c','static void UmbralRift_AnimateFracturedBridge','// Two inhabited-world fragments')
    run_c('''#include <assert.h>
#include <string.h>
typedef int s32;
struct RiftStrip {int x,y,width,dx,dy;};
#include "rift_fractured_strips.inc"
static int cells[128][128], expected[128][128], east, ticks, visible, width;
static void MapGrid_CopyMetatileCellsRect(int x,int y,int w,int h,int dx,int dy){
  assert(h==1); if(dy==18||dy==19){assert(w==1);assert(dx==(east?31-ticks:9+ticks));visible++;}
  else assert(ticks==width);
  for(int i=0;i<w;i++)cells[dy][dx+i]=cells[y][x+i];
}
static void Event_WaitFrames(int n){assert(n==4&&visible==2*(ticks+1));ticks++;}
'''+code+'''
int main(void){for(east=0;east<2;east++){
const struct RiftStrip *s=east?sFracturedEastBridge:sFracturedWestBridge; width=s->width;ticks=visible=0;
for(int y=0;y<128;y++)for(int x=0;x<128;x++)expected[y][x]=cells[y][x]=y*128+x;
for(const struct RiftStrip *t=s;t->x>=0;t++)for(int i=0;i<t->width;i++)expected[t->dy][t->dx+i]=expected[t->y][t->x+i];
UmbralRift_AnimateFracturedBridge(s,east); assert(ticks==width&&visible==2*width);assert(!memcmp(cells,expected,sizeof cells));}return 0;}
''')

def test_scope_and_saved_statepack():
    s=m.Source.get('fab_rift_fractured');p=Path(m.MAPDIR)/s.dir
    old=lambda f:subprocess.check_output(['git','show',BASE+':'+str(p/f)],cwd=ROOT,text=True)
    _,oldcells,_=m.viewer.grid(old('map.txt')); oldmt=m.viewer.table(old('metatiles.tsv'),['u16']*4)
    live=s.d['cells']; assert len(live)==len(oldcells)==16384
    # R349 appended a separately tested statepack in previously empty row 8.
    newer={8*128+x for x in range(88,100)}
    assert all(a[1:]==b[1:] for i,(a,b) in enumerate(zip(oldcells,live)) if i not in newer)
    changes=[(i%128,i//128) for i,(a,b) in enumerate(zip(oldcells,live)) if a!=b and i not in newer];assert len(changes)==24
    assert all(9<=x<=31 and 23<=y<=26 for x,y in changes)
    assert list(map(tuple,oldmt))==list(map(tuple,s.d['mt'][:len(oldmt)]))
    strips=(ROOT/'games/tbs/src/scene/rift_fractured_strips.inc').read_text(); groups=[]
    for name in ['sFracturedWestBridge','sFracturedEastBridge']:
        groups.append([t for a in re.findall(r'\{(-?\d+), (\d+), (\d+), (\d+), (\d+)\}',strips.split(name+'[] = {')[1].split('};')[0]) if (t:=tuple(map(int,a)))[0]>=0])
    base=[[s.cell(li,x,y) for y in range(s.H) for x in range(s.W)] for li in range(3)]
    packed={(sx+i,sy):live[sy*128+sx+i] for group in groups for sx,sy,w,dx,dy in group for i in range(w)}
    assert all(v==oldcells[y*128+x] for (x,y),v in packed.items())
    a=sp.replay(base,packed,groups,s.W,s.H);b=sp.replay(base,packed,groups[::-1],s.W,s.H);assert a[-1]==b[-1] and a[0]!=b[0]
