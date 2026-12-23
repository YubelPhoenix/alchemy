"""The ship belongs to Nereth alone (R664, the author's decision). No surface boat is offered, drawn or sailed; older saves that held one are set down on land;
the road from Lalivero stays shut after the Fusion Dragon, since Nereth comes before it; Port Veylan's errands are done with Harbour Mercy."""
import re, subprocess, tempfile
from pathlib import Path
import pytest
ROOT = Path(__file__).resolve().parents[2]; G = ROOT/'games/tbs'; SC = G/'src/scene'
LAL, WM, NR, HM = ((SC/f).read_text() for f in ('lalivero.c', 'world_map.c', 'northroad.c', 'harbour_mercy.inc')); WORLDS = (G/'src/field/ashfall_worlds.c').read_text(); PO = (G/'text/en.po').read_text()
def fn(t, head): i = t.index(head); return t[i:t.index('\n}\n', i)+3]
def text(i): return re.search(r'msgid "%d"\nmsgstr "([^\n]*)"' % i, PO)[1]
def test_nothing_of_it_is_left_above():
    for t in (LAL, WM): assert 'NAVAL_TRIAL' not in t and 'CoastalRelief' not in t and 'PORT_VEYLAN' not in t and 'NAVAL_CAMPAIGN' not in t
    setters = [p for p in (G/'src').rglob('*') if p.suffix in ('.c', '.inc') and re.search(r'GameFlag_Set(Far)?\(FLAG_ASHFALL_NAVAL_(TRIAL|OWNED)\)', p.read_text(errors='ignore'))]; assert not setters
def test_the_road_east_stays_shut_after_the_dragon():
    after = LAL[LAL.index('gLaliveroTriggersAfterLighthouse[]'):]; assert '{ TRIGGER_EXIT, 20, IF_FLAG_SET(FLAG_LALIVERO_EAST_ROAD_KEPT), LALIVERO_TO_WORLD_MAP_EAST }' in after[:after.index('\n};')]
    b = fn(LAL, 'static void Lalivero_TurnBackToTheShip(void) {'); assert b.index('if (GameFlag_Get(FLAG_LALIVERO_EAST_ROAD_KEPT)) return;') < b.index('Event_Start()')
    k = fn(LAL, 'const struct Trigger *Lalivero_GetTriggers(void) {'); assert LAL.count('GameFlag_Set(FLAG_LALIVERO_EAST_ROAD_KEPT)') == 1
    for need in ('GameFlag_Get(FLAG_IODEM_FAREWELL_SEEN)', 'GameFlag_Get(FLAG_LOWER_WORLD_DOOR_OPEN)', '!GameFlag_Get(FLAG_NERETH_DOOR_SEEN)'): assert need in k   # only a save from the old order
    assert 'TRIGGER_STEP, 50, FLAG_IODEM_FAREWELL_SEEN' in after
@pytest.mark.parametrize('mode,east,beach,moved', [(0, 0, 0, 0), (3, 0, 0, 1), (4, 0, 0, 1), (5, 0, 0, 1), (0, 1, 0, 1), (0, 0, 1, 1), (1, 0, 0, 0)])
def test_older_saves(mode, east, beach, moved):
    body = fn(WORLDS, 'static void RetireSurfaceShip(void) {')+fn(WORLDS, 'void AshfallWorlds_Enter(void) {'); ids = sorted(set(re.findall(r'\bFLAG_\w+', body)))
    src = '#include <stdio.h>\n#define NAVAL_PILOT_ACTIVE(m) ((m)>=3&&(m)<=5)\n#define WORLD_MAP_FROM_LALIVERO_EAST 30\nenum{%s};static int f[32],below;\n#define ASHFALL_IN_LOWER_WORLD below\nstatic struct{int movementMode,leaderActorId,entrance;}gSaveBlock;static int GameFlag_GetFar(int i){return f[i];}static void GameFlag_SetFar(int i){f[i]=1;}static void GameFlag_ClearFar(int i){f[i]=0;}\n' % ','.join(ids)+body+'''
int main(void){for(below=0;below<2;below++)for(int had=0;had<2;had++){for(int i=0;i<32;i++)f[i]=0;f[FLAG_ASHFALL_NAVAL_TRIAL]=f[FLAG_ASHFALL_NAVAL_OWNED]=had;f[FLAG_ASHFALL_NAVAL_EAST_DOCK]=%d;f[FLAG_ASHFALL_NAVAL_BEACH]=%d;f[FLAG_KEEP_PARTY_POSITION]=1;gSaveBlock.movementMode=%d;gSaveBlock.entrance=7;AshfallWorlds_Enter();
printf("%%d %%d %%d %%d %%d %%d\\n",gSaveBlock.movementMode,gSaveBlock.entrance,f[FLAG_KEEP_PARTY_POSITION],f[FLAG_ASHFALL_NAVAL_TRIAL]+f[FLAG_ASHFALL_NAVAL_OWNED],f[FLAG_LOWER_WORLD_SHIP_OWNED],f[FLAG_LOWER_WORLD_PARTY_BELOW]);}return 0;}''' % (east, beach, mode)
    with tempfile.TemporaryDirectory() as td:
        p = Path(td)/'t.c'; p.write_text(src); subprocess.run(['cc', '-std=gnu99', '-Wall', '-Werror', str(p), '-o', td+'/t'], check=True); r = [tuple(map(int, l.split())) for l in subprocess.run([td+'/t'], capture_output=True, text=True, check=True).stdout.splitlines()]
    assert r[0] == (mode, 7, 1, 0, 0, 0)                                                                   # never had the boat: untouched
    assert r[1] == ((0, 30, 0, 0, 0, 0) if moved else (mode, 7, 1, 0, 0, 0))                               # had it: at sea or across it, set down; the boat is gone
    assert r[2][:3] == r[3][:3] == (mode, 7, 1) and r[2][4:] == r[3][4:] == (1, 1)                         # below: the ship is there and nothing moves
def test_port_veylan_from_an_older_save():
    t = (SC/'northroad_scene_tables.inc').read_text(); assert 'SCENE_EXIT(3, WorldMap, WORLD_MAP_FROM_LALIVERO_EAST)' in t; b = fn(NR, 'static void Northroad_LeavePortVeylan(void) {'); assert 'Northroad_LeaveToLowerWorld(LOWER_PORT_VEYLAN)' in b and 'NAVAL' not in b and b.rindex('Event_SetExitRequest(3)') > b.index('return;')
def test_the_errands_need_no_surface_ship():
    for q in ('signal', 'dispatch', 'medical', 'rescue_rigging'): assert 'NAVAL' not in (SC/f'quest_veylan_{q}.inc').read_text() and 'NAVAL' not in (ROOT/f'docs/quests/veylan_{q}.json').read_text()
    for i in (13209, 13212, 13214, 13226): assert 'Lalivero' not in text(i) and 'mainland' not in text(i).replace('\\n', ' ') and 'Mercy' in text(i).replace('\\n', ' ')
@pytest.mark.parametrize('ok', (0, 1))
def test_harbour_mercy_answers(ok):
    body = ''.join(fn(HM, f'static void Mercy_{n}(void) {{') for n in ('TalkSailor', 'OfferMedicine')); ids = sorted(set(re.findall(r'\b(?:FLAG|Msg|MERCY|ITEM|ACTOR)_?\w+', body)))
    src = '#include <stdio.h>\nenum{%s};static const char*n[]={%s};static int f[64],m,room=%d,vials;' % (','.join(ids), ','.join(f'"{i}"' for i in ids), ok)+'''
static int GameFlag_Get(int i){return f[i];}static void GameFlag_Set(int i){f[i]=1;}static void Event_Start(void){}static void Event_End(void){}static void Event_SetMessageId(int i){m=i;}static void Event_OpenMessage(int a,int b){(void)a;(void)b;puts(n[m]);}static int Event_AskYesNoWithActorAnimation(int a,int b){(void)a;(void)b;return 0;}
static void Mercy_Say(int a,int i){(void)a;puts(n[i]);}static int PartyInventory_HasSpace(void){return room;}static int PartyInventory_GiveItem(int i,int b){(void)i;(void)b;vials++;return 0;}
'''+body+'int main(void){Mercy_TalkSailor();Mercy_OfferMedicine();f[FLAG_VEYLAN_DISPATCH_ACCEPTED]=1;Mercy_TalkSailor();Mercy_TalkSailor();Mercy_OfferMedicine();f[FLAG_VEYLAN_DISPATCH_REWARDED]=1;Mercy_OfferMedicine();puts("-");Mercy_OfferMedicine();printf("%d\\n",vials);return 0;}'
    with tempfile.TemporaryDirectory() as td:
        p = Path(td)/'t.c'; p.write_text(src); subprocess.run(['cc', '-std=gnu99', '-Wall', '-Werror', str(p), '-o', td+'/t'], check=True); r = subprocess.run([td+'/t'], capture_output=True, text=True, check=True).stdout.split()
    offer = 'MsgVeylanMedicalMainlandOffer'; assert r == ['MsgMercySailor', 'MsgVeylanDispatchMainland', 'MsgMercySailor', offer]+(['MsgVeylanMedicalMainlandLoaded', '-', '1'] if ok else ['MsgVeylanMedicalMainlandFull', '-', offer, 'MsgVeylanMedicalMainlandFull', '0'])
def test_signs_and_the_sky():
    before = LAL[LAL.index('struct Trigger gLaliveroTriggers[]'):LAL.index('gLaliveroTriggersAfterLighthouse[]')]; assert 'MsgLaliveroSign' not in LAL.replace(before, '')
    for flag, sign, usual in (('NERETH_DOOR_SEEN', 'Tremor', 'ThereWasAnEarthquakeAtThe'), ('NERETH_DOOR_SEEN', 'Well', 'IfIWereBiggerIWould'), ('DARK_MYSTERY_DONE', 'Missing', 'UhhnnWeWereTakenBySurprise')): assert before.index(f'IF_FLAG_SET(FLAG_{flag}), MSGNO(MsgLaliveroSign{sign})') < before.index(f'MSGNO(MsgLalivero{usual})')
    w = fn(NR, 'static void Northroad_TalkVeylanWorker(void) {'); assert w.index('!GameFlag_Get(FLAG_VEYLAN_ROOF_EXPLAINED)') < w.index('MsgVeylanRoofSky') < w.index('GameFlag_Set(FLAG_VEYLAN_ROOF_EXPLAINED)') < w.index('} else if (!GameFlag_Get(FLAG_VEYLAN_REGISTER_REWARDED))')
def test_the_surface_sea_is_plain_again():
    rows = [r.split('\t') for r in (G/'src/map/world/blocks.tsv').read_text().rstrip('\n').split('\n')]
    def cell(x, z, l):
        q = (z//512*16+x//512 if x < 8192 and z < 8192 else 640+(z//512*8+x//512-16 if z < 8192 else 128+(z//512-16)*24+x//512))+l*320
        return rows[q//32*16+z % 512//32][q % 32*16+x % 512//32]
    land = {(x, z) for x in range(7168, 12288, 32) for z in range(2816, 12288, 32) if (x >= 8192 or z < 5344) and (cell(x, z, 0) not in ('0', '6', '9', '9a', '120') or cell(x, z, 1) != 'c80')}   # the original's five pictures of open sea
    assert land and max(x for x, _ in land) < 7936 and max(z for _, z in land) < 3936                      # only the original drifting island is left
    assert cell(7560, 3512, 0) != '0' and cell(7800, 3544, 0) != '0'                                        # where Jenna and Felix stand in the ending
