"""The Observatory's hall in lighthouse stone (R664): the scene's own C code is compiled and its copies applied to the installed map."""
import itertools, re, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
import pytest
ROOT = Path(__file__).resolve().parents[2]; SC = ROOT/'games/tbs/src/scene'; MAP = ROOT/'games/tbs/src/map/fab_observatory_desert_hall'; sys.path.insert(0, str(ROOT/'tools/ashfall_devkit/map_factory'))
import observatory_hall as O
W, H = 48, 32; SRC = (SC/'observatory_desert.inc').read_text(); START = (17, 29)
def grid(copies=()):
    g = [[tuple(int(v, 16) for v in c.split(':')) for c in l.split()] for l in (MAP/'map.txt').read_text().splitlines()[1:]]
    for sx, sz, w, h, x, z in copies:
        b = [[g[sz+j][sx+i] for i in range(w)] for j in range(h)]
        for j in range(h):
            for i in range(w): g[z+j][x+i] = b[j][i]
    return g
def reach(g, s=START, block=()):
    seen, q = {s}, [s]
    while q:
        x, z = q.pop()
        for c in ((x+1, z), (x-1, z), (x, z+1), (x, z-1)):
            if 0 <= c[0] < W and 0 <= c[1] < H and c not in seen and c not in block and g[c[1]][c[0]][1] != 255: seen.add(c); q.append(c)
    return seen
def floor(g): return {(x, z) for z in range(H) for x in range(W) if g[z][x][1] != 255}
STUB = '''#include <stdio.h>
#include <stdint.h>
#include <string.h>
typedef intptr_t s32; typedef unsigned char u8; typedef short s16;
#define PIXELS(x) ((x)*65536)
#define FIELD_MESSAGE_ZOOM 2
#define FIELD_MESSAGE_LOWEST 4
#define ATMOSPHERE_REGISTER_ObservatorySummit() ((void)0)
#define ATMOSPHERE_REGISTER_ObservatoryExterior() ((void)0)
#define ATMOSPHERE_REGISTER_ObservatoryHall() ((void)0)
enum {ACTOR_PARTY_LEADER,ACTOR_FIRST_PLACED=4,SE_STONE_GRIND=1};
typedef union {int32_t fixed;struct{uint16_t sub;int16_t pixel;}part;} Coord;
struct Actor {Coord x,y,z;}; static struct Actor actors[8];
static char SceneId_ObservatoryHall,SceneId_ObservatorySummit,SceneId_ObservatoryExterior,SceneId_ObservatoryAscent;
static struct {s32 sceneId;int entrance,sequenceResult;} gSaveBlock;
static int flags[64],starts,ends,sObservatoryHeatPhase,sObservatoryHeatCue; static s32 sObservatoryPulseIndex,sObservatoryPulseOffset,sObservatoryRelayCue;
static struct Actor* Actor_GetById(int i){return &actors[i];}
static void Actor_SetPosition(int i,int x,int z){actors[i].x.fixed=x;actors[i].z.fixed=z;}
static int GameFlag_Get(int f){return flags[f];}
static void GameFlag_Set(int f){flags[f]=1;}
static void GameFlag_Clear(int f){flags[f]=0;}
static void FieldCamera_MoveWithinMapBounds(int x,int y,int z,int s){(void)x;(void)y;(void)z;(void)s;}
static void FieldCamera_WaitForArrival(void){}
static void FieldCamera_FollowActor(int a,int s){(void)a;(void)s;}
static void Event_WaitFrames(int f){(void)f;}
static void Sound_PlaySong(int i){(void)i;}
static void Event_Start(void){starts++;}
static void Event_End(void){ends++;}
static void Observatory_OpenMaintenance(void){}
static void Observatory_PrepareFigures(void){}
static void MapGrid_CopyCells(int a,int b,int w,int h,int x,int y){printf("copy %d %d %d %d %d %d\\n",a,b,w,h,x,y);}
'''
def scene(main):
    i = SRC.index('/* The hall\'s instruments lie'); body = SRC[i:SRC.index('/* Keep the native chest marker')]; init = SRC[SRC.index('static void Observatory_Initialize'):SRC.index('static const struct SceneEntrance')]
    relay = re.sub(r'\s+', ' ', (SC/'observatory_relay_event.inc').read_text()); body = body.replace('#include "observatory_relay_event.inc"', 'static void Observatory_RelayReady(void){puts("say ready");}\nstatic void Observatory_RelayPowered(void){puts("say powered");}\nstatic void Observatory_RelayDark(void){puts("say dark");}'); assert 'Observatory_RelayPowered' in relay
    text = body+init; F = sorted(set(re.findall(r'\bFLAG_\w+', text))); M = sorted(set(re.findall(r'\bMsg\w+', text)))
    src = STUB+'enum {%s};\nenum {%s};\n' % (','.join(F), ','.join(M))+'static const char*names[]={%s};\nstatic void FieldMessage_Show(int m,int p){(void)p;printf("say %%s\\n",names[m]);}\n' % ','.join(f'"{m}"' for m in M)+text+'\nstatic void at(int i,int x,int z){Actor_SetPosition(i,PIXELS(x),PIXELS(z));}\nstatic void cast(int i){if(i==0){at(4,136,232);Observatory_Move();}if(i==1){at(0,648,192);Observatory_Force();}if(i==2){at(0,648,424);Observatory_Reveal();}}\nint main(void){gSaveBlock.sceneId=(s32)&SceneId_ObservatoryHall;(void)Observatory_ArchiveLight;(void)Observatory_ArchiveGap;(void)Observatory_RelayHint;'+main+'\nif(starts!=ends)return 9;return 0;}\n'
    with tempfile.TemporaryDirectory() as td:
        f = Path(td)/'t.c'; f.write_text(src); subprocess.run(['cc', '-std=gnu99', '-w', '-Werror=implicit-function-declaration', '-I', str(SC), str(f), '-o', td+'/t'], check=True); r = subprocess.run([td+'/t'], capture_output=True, text=True); assert r.returncode == 0, r; return r.stdout.splitlines()
def copies(out): return [tuple(map(int, l.split()[1:])) for l in out if l.startswith('copy')]
OPEN = 'cast(0);cast(1);cast(2);'
def test_floor_and_collision():
    g = grid(); r = reach(g); archive = {(x, z) for x, z in floor(g) if 26 <= x <= 34 and z >= 24}
    assert floor(g)-r == archive and archive and {(17, 30), (18, 30), (17, 4), (8, 4), (8, 5), (40, 11), (40, 26), (28, 18), (29, 19)} <= r and (17, 3) not in r
    for x, z in O.TALL+O.SHORT: assert all(g[z+j][x][1] == 255 for j in (-1, 0))
    assert all(g[H+z][x][1] == 0 for z in range(H) for x in range(W))                                    # nothing on the overhead layer holds a pushed stone back
    stones = {(7, 14), (40, 10)}; assert {(6, 14), (8, 14), (40, 11), (40, 12)} <= reach(g, block=stones)
    signs = {(16, 28), (10, 13), (38, 11), (38, 28)}; tab = SRC[SRC.index('sObservatoryHallActors[]'):]; assert {(int(a)//16, int(b)//16) for a, b in re.findall(r'SIGNPOST.*?PIXELS\((\d+)\),0,PIXELS\((\d+)\)', tab[:tab.index('\n};')])} == signs and signs <= floor(g)
    assert floor(g)-archive-stones-signs <= reach(g, block=stones | signs)                      # the stones and the sign shut nothing off
@pytest.mark.parametrize('order', list(itertools.permutations(range(3))))
def test_every_order_opens_the_summit(order):
    out = scene(''.join(f'cast({i});' if n < 2 else f'puts("last");cast({i});' for n, i in enumerate(order))); k = out.index('last'); before, after = grid(copies(out[:k])), grid(copies(out))
    assert (17, 3) not in reach(before) and before[3][17][1] == 255 and (17, 3) in reach(after) and after[3][17][1] == 2 and out[-1] == 'say MsgObservatoryLensesOpen'
def test_misses_change_nothing():
    out = scene('at(4,104,232);Observatory_Move();at(0,648,144);Observatory_Force();at(0,624,192);Observatory_Force();at(0,320,424);Observatory_Reveal();at(0,472,312);Observatory_Reveal();Observatory_RelayHint();'); assert not copies(out) and out[-1] == 'say dark'
def test_archive():
    out = scene(OPEN+'Observatory_RelayHint();puts("cut");at(0,496,312);Observatory_Reveal();puts("cut2");at(0,472,312);Observatory_Reveal();Observatory_RelayHint();'); i, j = out.index('cut'), out.index('cut2')
    assert out[i-1] == 'say powered' and not copies(out[i:j]) and out[-1] == 'say ready'; a, b = grid(copies(out[:j])), grid(copies(out)); assert (32, 24) not in reach(a) and {(32, 24), (27, 27), (29, 22), (30, 23)} <= reach(b) and floor(b) == reach(b)
@pytest.mark.parametrize('mask', range(8))
def test_saved_state_is_restored(mask):
    f = ['FLAG_OBSERVATORY_MOVE', 'FLAG_OBSERVATORY_FORCE', 'FLAG_OBSERVATORY_REVEAL']; s = ''.join(f'flags[{n}]=1;' for i, n in enumerate(f) if mask >> i & 1)+('flags[FLAG_OBSERVATORY_ALIGNED]=flags[FLAG_OBSERVATORY_ARCHIVE_OPEN]=1;' if mask == 7 else '')
    g = grid(copies(scene(s+'Observatory_Initialize();'))); base = grid()
    for i, n in enumerate(('move', 'force', 'reveal')): x, z = O.LENS[n][0]//16, O.LENS[n][1]//16; assert (g[z][x+W] != base[z][x+W]) == bool(mask >> i & 1)
    assert ((17, 3) in reach(g)) == (mask == 7) and ((32, 24) in reach(g)) == (mask == 7) and (g[17][W+30] != base[17][W+30]) == (mask == 7)
@pytest.mark.parametrize('state', ('closed', 'open'))
def test_kept_positions_never_end_in_stone(state):
    s = 'flags[FLAG_OBSERVATORY_MOVE]=flags[FLAG_OBSERVATORY_FORCE]=flags[FLAG_OBSERVATORY_REVEAL]=flags[FLAG_OBSERVATORY_ALIGNED]=flags[FLAG_OBSERVATORY_ARCHIVE_OPEN]=1;' if state == 'open' else ''
    out = scene(s+'flags[FLAG_KEEP_PARTY_POSITION]=1;for(int z=0;z<32;z++)for(int x=0;x<48;x++){at(0,x*16+8,z*16+8);Observatory_Initialize();printf("at %d %d %d %d\\n",x,z,actors[0].x.part.pixel/16,actors[0].z.part.pixel/16);}')
    g = grid(copies(out)); r = reach(g); old = O.flat()
    for x, z, a, b in (map(int, l.split()[1:]) for l in out if l.startswith('at')):
        if old[z][x][1] != 255 and not (26 <= x <= 34 and z >= 22 and state == 'closed'): assert (a, b) in r, (x, z, a, b)
        if (x, z) in floor(g): assert (a, b) == (x, z)
def test_instruments_are_drawn_where_they_work():
    """donors are the lit pictures; the generated files are what the tool writes today; people walk over the markings"""
    P = O.viewer.Project(str(ROOT)); d = P.load(255); assert not d.get('issues') and d['header'][4:10] == [3, 2, 1, 1, 2, 2]
    pal = np.array(d['palette']).reshape(-1, 16, 3); assert [tuple(c) for c in pal[O.INK][1:]] == O.INKS[1:]
    def ink(x, z):
        o = np.zeros((16, 16), int)
        for q, e in enumerate(d['mt'][d['cells'][z*128+x][0] & 4095]):
            if e >> 12 == O.INK: o[q//2*8:q//2*8+8, q % 2*8:q % 2*8+8] = np.array(O.viewer.tile_pixels(d['art'], 1024+(e & 1023), e)).reshape(8, 8)
        return o
    for (x, z), a in O.donors().items(): assert (ink(x, z) == a).all(), (x, z)
    s = O.cold()
    for z in range(H):
        for x in range(W):
            a = s.cell(x, z); assert (ink(x+W, z)[a > 0] == a[a > 0]).all(), (x, z)
    assert all(d['cells'][z*128+x][1] == 54 for x in (28, 29) for z in (18, 19))
def test_pulse_runs_on_the_instruments_layer():
    t = (SC/'observatory_pulse.inc').read_text(); assert '#define OBS_PULSE_START 71' in t and 71-W == 23 and '#define OBS_PULSE_Z 17' in t
