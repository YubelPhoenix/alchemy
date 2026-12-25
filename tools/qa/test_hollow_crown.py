"""Hollow Crown rebuilt in the palace's stone (hollow_crown.py): its people, its hidden arch and its statue still work, and old saves stand on open floor."""
import re, subprocess, tempfile
from collections import deque
from pathlib import Path
import pytest
ROOT = Path(__file__).resolve().parents[2]; G = ROOT/'games/tbs/src'; SC = G/'scene'
T = (SC/'northroad_scene_tables.inc').read_text(); Q = (SC/'quest_hollow_crown.inc').read_text(); N = (SC/'northroad.c').read_text()
def grid(n): return [[tuple(int(v, 16) for v in q.split(':')) for q in r.split()] for r in (G/f'map/fab_hollow_crown_f{n}/map.txt').read_text().split('\n')[1:] if r]
def firm(c): return c[1] == 255 or c[2] == 1                                                            # a wall, or something to look at, too high to step on
def reach(g, start, blocked=()):
    seen, q = {start}, deque([start])
    while q:
        x, z = q.popleft()
        for c in ((x+1, z), (x-1, z), (x, z+1), (x, z-1)):
            if c not in seen and c not in blocked and 0 <= c[0] < 48 and 0 <= c[1] < 40 and not firm(g[c[1]][c[0]]): seen.add(c); q.append(c)
    return seen
def opened():
    g = grid(1); c = [tuple(map(int, m)) for m in re.findall(r'MapGrid_CopyCells\((\d+), (\d+), (\d+), (\d+), (\d+), (\d+)\)', (SC/'hollow_crown_gate.inc').read_text())]; assert len(c) == 2
    for sx, sz, w, h, x, z in c:
        k = [r[sx:sx+w] for r in g[sz:sz+h]]
        for j in range(h): g[z+j][x:x+w] = k[j]
    return g
def test_the_arch():
    shut, opened_ = grid(1), opened(); assert not [1 for r in shut[:40] for c in r[:48] if c[1] == 2]
    assert [(x, z) for z in range(40) for x in range(48) if opened_[z][x][1] == 2] == [(7, 6)] and (7, 6) in reach(opened_, (37, 37))
    assert Q.count('HollowCrown_OpenArch();') == 2 and 'MapGrid_CopyCells' not in Q and '{ 2, CONDITION_ALWAYS, 120, 0, 120, FACING_SOUTH' in T and shut[7][7][1] == 0
    i = Q.index('static void QuestHollowCrown_RevealBurialSeal'); b = Q[i:Q.index('\n}\n', i)]; assert b.index('!GameFlag_Get(FLAG_HOLLOW_CROWN_INSCRIPTION)) return') < b.index('HollowCrown_OpenArch')
@pytest.mark.parametrize('n,start,spots', [(1, (37, 37), ((39, 27), (16, 22), (39, 28), (16, 23), (7, 8))), (2, (18, 37), ((34, 11), (34, 12), (19, 12), (21, 12), (20, 10), (18, 39)))])
def test_every_open_square_is_reached(n, start, spots):
    g = grid(n); s = reach(g, start); assert set(spots) <= s and s == {(x, z) for z in range(40) for x in range(48) if not firm(g[z][x])}
def test_the_statue_still_shuts_the_procession_way():
    g = grid(2); assert (19, 12) in reach(g, (18, 37), {(20, 12)}) and [z for z in range(9, 16) if g[z][20][1] == 0] == [10, 11, 12]
    west = reach(g, (19, 12), {(20, 12)} | {(x, 17) for x in range(48)}); assert (21, 12) not in west and (21, 12) in reach(g, (19, 12), {(20, 11)} | {(x, 17) for x in range(48)})
def test_old_saves_and_colours():
    assert re.search(r'QuestHollowCrown_OnEnter\(\);\n    if \(NORTHROAD_SCENE_IS\(NorthroadHollowCrownF1\) \|\| NORTHROAD_SCENE_IS\(NorthroadHollowCrownF2\)(?: \|\|\s+NORTHROAD_SCENE_IS\(\w+\))*\)\s+Northroad_SettleOldFloor\(\);', N); assert 'for (r = 0; r < 9; r++)' in N
    for n in (1, 2):
        g = grid(n)
        assert all(any(0 <= x+a < 48 and 0 <= z+b < 40 and g[z+b][x+a][1] == 0 for a in range(-8, 9) for b in range(-8, 9)) for z in range(40) for x in range(2, 44) if n == 1 and x in (7, 8) and z < 7)
    rows = [l for l in (G/'field/maps.c').read_text().split('\n') if l.startswith('    {{')]; assert '{{1059, 1083, 176, 177, 178, 179}}' in rows[0x125] and '{{1060, 1083, 176, 177, 178, 179}}' in rows[0x126]
    r = re.findall(r'^\tresource (\w+),', (G/'system/resource/directory.s').read_text(), re.M); assert r.index('Field_FabHollowCrown_Palette')-r.index('Field_FabHarbourMercy_Palette') == 1
STORY = (SC/'hollow_crown_story.inc').read_text(); PO = (ROOT/'games/tbs/text/en.po').read_text()
def fn(t, head): i = t.index(head); return t[i:t.index('\n}\n', i)+3]
@pytest.mark.parametrize('n', (1, 2))
def test_what_can_be_looked_at(n):
    g = grid(n); s = reach(g, (37, 37) if n == 1 else (18, 37)); i = T.index(f'sNorthroadHollowCrownF{n}Triggers[]'); t = T[i:T.index('\n};', i)]
    asked = {int(b) for b in re.findall(r'EXAMINE_TRIGGER\(\w+\), (\d+)', t)}; drawn = {}
    for z in range(40):
        for x in range(48):
            if g[z][x][2] == 1: drawn.setdefault(g[z][x][1], set()).add((x, z))
    assert asked == set(drawn) and all(any((x, z+1) in s for x, z in c) for c in drawn.values())            # each is reached from the south
    assert (G/f'map/fab_hollow_crown_f{n}/shapes.tsv').read_text().split('\n')[2] == '0\t4\t0\t0'
    if n == 2: assert [g[32][x][1] for x in (18, 19)] == [60, 60] and not {(x, 33) for x in range(48) if (x, 33) in s}-{(18, 33), (19, 33)}   # nobody passes the carpet unseen
@pytest.mark.parametrize('room', (0, 1))
def test_the_two_coffins(room):
    body = fn(STORY, 'static void HollowCrown_ExamineSecondTomb')+fn(STORY, 'static s32 HollowCrown_TellKeeper')+fn(STORY, 'static void HollowCrown_SeeThrone'); ids = sorted(set(re.findall(r'\b(?:FLAG|Msg|ITEM|ACTOR|SE|CROWN|FACING)_?\w+', body)))
    src = '#include <stdio.h>\ntypedef int s32;enum{%s};static const char*n[]={%s};static int f[99],m,yes,room=%d,open_;' % (','.join(ids), ','.join(f'"{i}"' for i in ids), room)+"""
#define PIXELS(x) (x)
static int GameFlag_Get(int i){return f[i];}static void GameFlag_Set(int i){f[i]=1;}static void Event_Start(void){if(open_++)puts("TWICE");}static void Event_End(void){open_--;}static void FieldMessage_Show(int i,int a){(void)a;puts(n[i]);}
static void Event_SetMessageId(int i){m=i;}static void Event_OpenMessage(int a,int b){(void)a;(void)b;puts(n[m]);}static int Event_AskYesNoWithActorAnimation(int a,int b){(void)a;(void)b;return !yes;}static void Sound_PlaySong(int a){(void)a;}static void Event_WaitFrames(int a){(void)a;}
static void QuestHollowCrown_Say(int a,int i){(void)a;puts(n[i]);}static void Actor_FaceActor(int a,int b,int c){(void)a;(void)b;(void)c;}static int PartyInventory_Add(int i){(void)i;return room?0:-1;}
static void Actor_FaceDirection(int a,int b,int c){(void)a;(void)b;(void)c;}static void FieldCamera_MoveTo(int a,int b,int c,int d){(void)a;(void)b;(void)c;(void)d;}static void FieldCamera_FollowActor(int a,int b){(void)a;(void)b;}static void FieldCamera_WaitForArrival(void){}
"""+body+"""int main(void){HollowCrown_ExamineSecondTomb();puts("-");printf("%d\\n",HollowCrown_TellKeeper(8));f[FLAG_HOLLOW_CROWN_LEARNED]=1;HollowCrown_ExamineSecondTomb();puts("-");yes=1;HollowCrown_ExamineSecondTomb();puts("-");HollowCrown_ExamineSecondTomb();puts("-");HollowCrown_TellKeeper(8);puts("-");HollowCrown_TellKeeper(8);puts("-");HollowCrown_SeeThrone();puts("-");HollowCrown_SeeThrone();return open_;}"""
    with tempfile.TemporaryDirectory() as td:
        p = Path(td)/'t.c'; p.write_text(src); subprocess.run(['cc', '-std=gnu99', '-Wall', '-Werror', str(p), '-o', td+'/t'], check=True); r = [b.split() for b in subprocess.run([td+'/t'], capture_output=True, text=True, check=True).stdout.split('-\n')]
    K = 'MsgCrownKeeper'; C = 'MsgCrownCoffin'; give = [K+'Thanks', K+('Received' if room else 'Full')]
    assert r == [['MsgCrownTombSecond'], ['0', 'MsgCrownTombSecond', 'MsgCrownTombLoose'], ['MsgCrownTombSecond', 'MsgCrownTombLoose']+[C+w for w in ('Garet', 'Mia', 'Ivan', 'Isaac', 'Carver')], [C+'After'],
                 [K+'Isaac', K+'Son']+give, [K+'After'] if room else give, ['MsgCrownThrone'+w for w in ('Garet', 'Ivan', 'Mia', 'Isaac')], []]
def test_it_keeps_the_secret():
    """who is behind it is told after Varethia: no name, no steward, here"""
    said = ' '.join(re.findall(r'msgctxt "MsgCrown\w+"\nmsgid "\d+"\nmsgstr "([^\n]*)"', PO)); assert said and not re.search(r'Vaelen|steward|Archon|Compact|drill', said, re.I)
    assert Q.index('if (HollowCrown_TellKeeper(actor)) return;') < Q.index('MsgHollowCrownKeeperAgain')
