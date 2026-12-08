"""Pin the exact physical grid edit and the hearing-dependent resident state."""
from pathlib import Path
import subprocess,sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab
REL='games/tbs/src/map/map_editor_parishexterior/map.txt'
PARENT='a7685d7459'
DELIVERED='1b507ff0eb'
CORNERS=[((0,0),(3,15)),((33,0),(33,18)),((0,28),(33,18)),((33,29),(3,15))]
GAPS={(x,y) for x in (3,7,8,12,23,27,28,32) for y in range(3)}|{(x,31) for x in range(3)}
APRON={(x,y) for x in range(19,22) for y in range(17,20)}
def baseline():
    return mapfab.viewer.grid(subprocess.check_output(['git','show',PARENT+':'+REL],cwd=ROOT,text=True))[1]
def test_exact_physical_cells():
    s=mapfab.Source.get('map_editor_parishexterior');old=baseline();new=mapfab.viewer.grid(subprocess.check_output(['git','show',DELIVERED+':'+REL],cwd=ROOT,text=True))[1];expected=list(old)
    def idx(li,x,y):
        ox,oy=s.offs[li];return (y+oy)*128+x+ox
    def setart(li,x,y,word):
        i=idx(li,x,y);expected[i]=(word,*old[i][1:])
    for (x,y),(sx,sy) in CORNERS:
        for dy in range(3):
            for dx in range(3):
                assert old[idx(0,x+dx,y+dy)][1]==255
                for li in range(3):setart(li,x+dx,y+dy,old[idx(li,sx+dx,sy+dy)][0])
    for x,y in GAPS:
        for li in range(3):setart(li,x,y,old[idx(li,20,19)][0])
    for x,y in APRON:
        assert old[idx(0,x,y)][1:]==(0,0)
        setart(0,x,y,0x833a if x==21 else 0x8359 if y==19 else 0x419e)
    assert list(new)==expected
    assert len(new)==16384 and sum(a!=b for a,b in zip(old,new))==180
    assert all(a[1:]==b[1:] for a,b in zip(old,new))

def test_original_hearing_reward_and_entrances_preserved():
    rel='games/tbs/src/scene/gaol.c';old=subprocess.check_output(['git','show',PARENT+':'+rel],cwd=ROOT,text=True);now=(ROOT/rel).read_text()
    for name in ('ParishKeeper','ParishPetitioner'):
        def body(t):return t.split('static void '+name+'(void)',1)[1].split('static void ',1)[0].split('static const ',1)[0]
        assert body(old)==body(now)
    for name in ('parishEntrances','parishHallEntrances','parishExits','parishHallExits','parishActors'):
        def table(t):return t.split(name+'[]=',1)[1].split('};',1)[0]
        assert table(old)==table(now)
    assert 'else Witness(FLAG_PARISH_WITNESS,MsgWeyardParishWitness);' in now
    assert 'GameFlag_Get(FLAG_PARISH_HEARING)?MsgWeyardParishOrchardAfter:MsgWeyardParishOrchardKeeper' in now
    assert 'ACTOR_FIRST_PLACED+1,CONDITION_ALWAYS,EVENT(ParishOrchardKeeper)' in now
    assert 'ACTOR_FIRST_PLACED+1,CONDITION_ALWAYS,MSGNO(MsgWeyardParishOrchardKeeperMind)' in now
