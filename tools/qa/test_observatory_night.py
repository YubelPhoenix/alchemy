"""The Observatory's stairs, summit and approach after R664 (observatory_night.py): the files are the tool's, every open square can be reached at its height, and kept positions stay sound."""
import re, subprocess, sys, tempfile
from pathlib import Path
import pytest
ROOT = Path(__file__).resolve().parents[2]; SC = ROOT/'games/tbs/src/scene'; MAPS = ROOT/'games/tbs/src/map'; sys.path.insert(0, str(ROOT/'tools/ashfall_devkit/map_factory'))
import observatory_night as N
SRC = (SC/'observatory_desert.inc').read_text()
def grid(name): return [[tuple(int(v, 16) for v in c.split(':')) for c in l.split()] for l in (MAPS/name/'map.txt').read_text().splitlines()[1:]]
def reach(g, s, W, H, opened=()):
    high = {0: 0, 1: 32, 2: 64}; seen, q = {s}, [s]; ok = lambda c: 0 <= c[0] < W and 0 <= c[1] < H and (g[c[1]][c[0]][1] != 255 or c in opened)
    while q:
        c = q.pop(); a = g[c[1]][c[0]]
        for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (c[0]+u, c[1]+v)
            if n in seen or not ok(n): continue
            b = g[n[1]][n[0]]; d = high[b[2]]-high[a[2]]
            if -12 <= d <= 8 or a[1] == b[1] == 253 and u == 0: seen.add(n); q.append(n)
    return seen
def floor(g, W, H): return {(x, z) for z in range(H) for x in range(W) if g[z][x][1] != 255}
@pytest.mark.parametrize('make', (N.stairs, N.summit))
def test_files_are_the_tools(make, tmp_path):
    m = make(); m.write(tmp_path); d = MAPS/m.name
    for f in ('map.txt', 'metatiles.tsv'): assert (tmp_path/f).read_text() == (d/f).read_text(), f
    for f in ('palette.png', 'tiles_a.png', 'tiles_b.png'): a, b = N.Image.open(tmp_path/f), N.Image.open(d/f); assert a.tobytes() == b.tobytes() and (f[0] != 'p' or a.getpalette() == b.getpalette()), f
    if make is N.summit: assert (SC/'observatory_summit_floor.inc').read_text() == N.floor_table(m)
def test_stairs():
    g = grid(N.STAIRS); r = reach(g, (10, 18), 32, 20); east = {c for c in floor(g, 32, 20) if c[0] >= 17}; assert floor(g, 32, 20)-r == east and {(10, 6), (10, 19), (15, 10)} <= r
    desks = {(21, 13), (27, 13), (28, 13)}                                                               # examined from in front, too high to step on
    assert floor(g, 32, 20)-desks == reach(g, (10, 18), 32, 20, {(16, 14), (16, 15)})-{(16, 14), (16, 15)} and g[8][26][1] == 102 and [g[13][x][1] for x in (21, 27, 28)] == [55, 56, 57]
def test_summit():
    g = grid(N.SUMMIT); f = floor(g, 32, 24); r = reach(g, (15, 12), 32, 24); desk = {N.SCOPE, (11, 10)}; assert f-{N.SCOPE} == r and N.TERRACE-desk <= r and len(r) > 60 and g[11][15][1] == 1 and g[14][12][1] == 51 and g[14][18][1] == 101 and g[15][18][1] == 0
    old = [[tuple(c) for c in q] for q in N.Map(N.SUMMIT, 32, 24).g]; assert {(x, z) for x, z in floor(old, 32, 24)}-f <= {(13, 12), (17, 12)}
    assert all(any(g[z+l*24 if l else z][x+(32 if l == 1 else 0)][0] & 4095 for l in (0, 1)) for z in (22, 23) for x in range(6, 25))      # the tower stands on something
    for t in range(4): assert all(g[100+t*2+j][x][0] & 4095 for j in (0, 1) for x in range(32))
    assert [g[100+j][x][0] for j in (0, 1) for x in range(32)] == [g[33+j][x][0] for j in (0, 1) for x in range(32)] and len({tuple(g[100+t*2+j][x][0] for j in (0, 1) for x in range(32)) for t in range(4)}) == 4
    h = (SC/'observatory_heat.inc').read_text(); assert 'CopyCells(0,100,32,2,0,33)' in h and 'CopyCells(0,100+phase*2,32,2,0,33)' in h and 24+N.TWINKLE[0] == 33
def test_its_own_night():
    t = (ROOT/'games/tbs/include/ashfall_day_night.h').read_text(); assert 'SceneId_ObservatorySummit' not in t and 'SceneId_ObservatoryExterior' in t
def test_outside():
    g = grid('fab_observatory_exterior'); r = reach(g, (20, 34), 32, 36); assert (18, 15) in r and all(g[35][x][1] == 1 and (x, 35) in r for x in range(8, 23)) and g[30][12][1] == 0
    i = SRC.index('static const unsigned long floor[36]'); rows = [int(v, 16) for v in re.findall(r'0x([0-9a-f]+)ul', SRC[i:SRC.index('};', i)])]; assert rows == [sum(1 << x for x in range(32) if g[z][x][1] == 0) for z in range(36)]
def test_telescope():
    """what the scene lays over the sky is the picture, it covers one whole screen, nobody stands in it, and it is put back exactly"""
    g = grid(N.SUMMIT); m = N.summit(); s = (SC/'observatory_telescope.inc').read_text(); c = [tuple(map(int, q.split(','))) for q in re.findall(r'CopyCells\(([\d, ]+)\)', s)]; assert c == [(0, 50, 15, 10, 40, 0), (32, 50, 9, 3, 43, 4), (3, 54, 9, 3, 43, 4), (16, 50, 15, 10, 40, 0)]
    def pic(sx, sz, w, h):
        o = N.np.zeros((h*16, w*16), int)
        for z in range(h):
            for x in range(w):
                for k, e in enumerate(m.mt[g[sz+z][sx+x][0] & 4095]): t = m.tiles[e & 1023]; t = t[:, ::-1] if e & 0x400 else t; t = t[::-1] if e & 0x800 else t; o[z*16+k//2*8:z*16+k//2*8+8, x*16+k % 2*8:x*16+k % 2*8+8] = t; assert e >> 12 == N.SKYROW
        return o
    a, b = pic(0, 50, 15, 10), pic(32, 50, 9, 3); assert (a == N.view()).all() and a.min() > 0 and (b == N.view(1)[64:112, 48:192]).all()
    q, p = (N.view() != N.view(1)).nonzero(); assert 64 <= q.min() and q.max() < 112 and 48 <= p.min() and p.max() < 192 and all([tuple(q) for q in g[50+z][16:31]] == [tuple(q) for q in g[z][40:55]] for z in range(10))
    assert g[11][11][1:] == (58, 1) and (11, 12) in reach(g, (15, 12), 32, 24) and 12*16+8-32 >= 160                                  # the leader, two squares tall, is below the picture
    assert s.index('SetHeatCue(1)') < s.index('CopyCells(0') < s.index('CopyCells(16') < s.index('SetHeatCue(0)')
@pytest.mark.parametrize('lake,ended', [(a, b) for a in (0, 1) for b in (0, 1)])
def test_two_figures(lake, ended):
    """the scene's own code: it cannot be walked past, plays once, names nobody, and leaves the black figure out once her story has ended"""
    g = grid(N.SUMMIT); assert all(g[z][x][1] == 21 for x, z in N.STEPS); foot = (16, 14); assert {(17, 14), (15, 14), (16, 15)} == {c for c in ((15, 14), (17, 14), (16, 15), (16, 13)) if g[c[1]][c[0]][2] == 0 and g[c[1]][c[0]][1] != 255} and foot in reach(g, (15, 12), 32, 24)
    t = (SC/'observatory_figures.inc').read_text(); ids = sorted(set(re.findall(r'\b(?:FLAG|Msg|SPRITE_COLOR|FACING|SPEAKER)_?\w+', t))-{'SPEAKER_WINDOW_BOTTOM_BAND'})
    src = '#include <stdio.h>\ntypedef int s32;\n#define PIXELS(x) (x)\n#define SPEAKER_WINDOW_BOTTOM_BAND 0\nenum {ACTOR_GARET,ACTOR_IVAN,ACTOR_MIA,ACTOR_PARTY_LEADER,ACTOR_FIRST_PLACED};enum {%s};static const char*n[]={%s};static int f[64],gone[9],msg,in;' % (','.join(ids), ','.join(f'"{i}"' for i in ids))+'''
static int GameFlag_Get(int i){return f[i];} static void GameFlag_Set(int i){f[i]=1;} static void*Actor_GetById(int i){return gone[i]?0:&f;}
static void Actor_ConfigureSpriteColor(int a,int c){(void)a;(void)c;} static void Actor_ReleaseById(int a){gone[a]=1;printf("gone %d\\n",a-ACTOR_FIRST_PLACED);} static void Event_WaitFrames(int i){(void)i;}
static void Event_SetMessageId(int m){msg=m;} static void Event_ShowMessageThenWait(int a,int b,int c){(void)b;(void)c;printf("%d %s\\n",a,n[msg]);} static void Actor_FaceDirection(int a,int b,int c){(void)a;(void)b;(void)c;}
static void FieldCamera_MoveWithinMapBounds(int a,int b,int c,int d){(void)a;(void)b;(void)c;(void)d;} static void FieldCamera_WaitForArrival(void){} static void FieldCamera_FollowActor(int a,int b){(void)a;(void)b;}
static void Actor_SetPosition(int a,int x,int z){printf("at %d %d %d\\n",a-ACTOR_FIRST_PLACED,x/16,z/16);} static void Event_Start(void){in++;} static void Event_End(void){in--;}
'''+t+'int main(void){f[FLAG_BLACKMERE_WRAITH_SEEN]=%d;f[FLAG_DARK_RIFT_KARIS_BEATEN]=%d;Observatory_PrepareFigures();Observatory_SeeFigures();puts("again");Observatory_SeeFigures();return in;}' % (lake, ended)
    with tempfile.TemporaryDirectory() as td:
        f = Path(td)/'t.c'; f.write_text(src); subprocess.run(['cc', '-std=gnu99', '-w', '-Werror=implicit-function-declaration', str(f), '-o', td+'/t'], check=True); r = subprocess.run([td+'/t'], capture_output=True, text=True); assert r.returncode == 0
    out = r.stdout.splitlines(); first = ['gone 0', '0 MsgObservatoryFigureGaret', '2 MsgObservatoryFigureMia']; her = ['1 MsgObservatoryFigureIvan'+('Lake' if lake else ''), 'at 1 12 13', 'gone 1', '0 MsgObservatoryFigureNobody', '1 MsgObservatoryFigureSad']; assert out == first+(['gone 1'] if ended else her)+['again']
    po = (ROOT/'games/tbs/text/en.po').read_text(); i = po.index('"MsgObservatoryFigureGaret"'); assert not re.search('Menardi|Atropos|Karis|Wraith', po[i:]) and g[13][12][1] == 0 and g[10][18][1] == 0
def test_dusk_outside():
    p = N.Image.open(MAPS/'fab_observatory_exterior/palette.png'); assert p.getpalette()[:672] == N.outside()
def test_somebody_tells_you():
    t = (SC/'tolbi.c').read_text(); po = (ROOT/'games/tbs/text/en.po').read_text(); i = po.index('MsgTolbiObservatoryRumor'); assert t.count('MSGNO(MsgTolbiObservatoryRumor)') == 1 and 'Lalivero' in po[i:i+500]
def test_kept_positions():
    """compiled from the scene's own code: whoever saved on the old stairs or summit stands on floor of the right height today"""
    a = SRC.index('#include "observatory_summit_floor.inc"'); rest = SRC[a:SRC.index('#include "observatory_footprint_sand.inc"')]; b = SRC.index('  if (gSaveBlock.sceneId==(s32)&SceneId_ObservatoryAscent &&\n      GameFlag_Get(FLAG_KEEP_PARTY_POSITION)'); stair = SRC[b:SRC.index('  if (gSaveBlock.sceneId==(s32)&SceneId_ObservatorySummit) {\n    sObservatoryHeatPhase')]
    src = '''#include <stdio.h>
#include <stdint.h>
typedef intptr_t s32;
#define PIXELS(x) ((x)*65536)
enum {ACTOR_PARTY_LEADER,FLAG_KEEP_PARTY_POSITION};
typedef union {int32_t fixed;struct{uint16_t sub;int16_t pixel;}part;} Coord;
struct Actor {Coord x,y,z;int groundHeight;}; static struct Actor p;
static char SceneId_ObservatorySummit,SceneId_ObservatoryAscent; static struct {s32 sceneId;} gSaveBlock;
static struct Actor*Actor_GetById(int i){(void)i;return &p;}
static void Actor_SetPosition(int i,int x,int z){(void)i;p.x.fixed=x;p.z.fixed=z;}
static int GameFlag_Get(int f){(void)f;return 1;}
'''+rest+'static void Stairs(void){\n'+stair+'}\nint main(void){for(int s=0;s<2;s++){gSaveBlock.sceneId=s?(s32)&SceneId_ObservatorySummit:(s32)&SceneId_ObservatoryAscent;for(int h=0;h<=64;h+=32)for(int z=0;z<24;z++)for(int x=0;x<32;x++){p.x.fixed=PIXELS(x*16+8);p.z.fixed=PIXELS(z*16+8);p.y.fixed=PIXELS(h);if(s)Observatory_RestoreSummitPosition();else Stairs();printf("%d %d %d %d %d %d %d\\n",s,h,x,z,p.x.part.pixel/16,p.z.part.pixel/16,p.y.part.pixel);}}return 0;}\n'
    with tempfile.TemporaryDirectory() as td:
        f = Path(td)/'t.c'; f.write_text(src); subprocess.run(['cc', '-std=gnu99', '-w', '-Werror=implicit-function-declaration', '-I', str(SC), str(f), '-o', td+'/t'], check=True); out = subprocess.run([td+'/t'], capture_output=True, text=True, check=True).stdout
    maps = ((N.STAIRS, 32, 20), (N.SUMMIT, 32, 24)); new = [grid(n) for n, _, _ in maps]; old = [N.Map(*q).g for q in maps]; high = {0: 0, 1: 32, 2: 64}; seen = 0
    for l in out.splitlines():
        s, h, x, z, a, b, k = map(int, l.split()); o = old[s][z][x]
        if z >= maps[s][2] or o[1] == 255 or high[o[2]] != h: continue
        n = new[s][b][a]; assert n[1] != 255 and high[n[2]] == k, (s, h, x, z, a, b); seen += 1
        if new[s][z][x][1] not in (255, 1, 2) and high[new[s][z][x][2]] == h: assert (a, b) == (x, z)
    assert seen > 200
