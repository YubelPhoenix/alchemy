"""Hollow Crown's optional procession passage preserves old progression and collision."""
from collections import deque
import sys
from round_source_scope import ROOT, at
sys.path[:0] = [str(ROOT/'tools/ashfall_devkit/map_factory'), str(ROOT/'tools/qa/collision')]
import mapfab as mf
import core, sim

BASE='90c1ed75b531ece036f8397baee6a04ca00a22fe'
MAP='games/tbs/src/map/fab_hollow_crown_f2/map.txt'
SCENE='games/tbs/src/scene/northroad_scene_tables.inc'
PASSAGE={(x,12) for x in range(15,29)} | {(20,10),(20,11)}

def geometry():
    s=mf.Source.get('fab_hollow_crown_f2')
    return s,mf.parse_grid(at(BASE,MAP),s.W,s.H),mf.parse_grid((ROOT/MAP).read_text(),s.W,s.H)

def test_no_existing_collision_or_trigger_changes():
    s,old,new=geometry()
    changed={(i%s.W,i//s.W) for i in range(s.W*s.H) if old[0][i][1:]!=new[0][i][1:]}
    assert changed==PASSAGE
    assert all(old[0][y*s.W+x][1:]==(255,0) and new[0][y*s.W+x][1:]==(0,0) for x,y in PASSAGE)
    m=core.Map(str(ROOT),'Field_FabHollowCrownF2')
    seen,_=sim.reach(m,[(18,37)],strict=True)
    assert PASSAGE<=set(seen)
    assert {(18,37),(34,12),(12,16)}<=set(seen)

def test_statue_gate_and_original_route():
    s,old,new=geometry()
    def distance(layer,blocked=()):
        start,goal=(12,15),(34,12)
        q=deque([(start,0)]);seen={start};blocked=set(blocked)
        while q:
            (x,y),d=q.popleft()
            if (x,y)==goal:return d
            for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                c=(x+dx,y+dy)
                if 0<=c[0]<s.W and 0<=c[1]<s.H and c not in blocked and c not in seen and layer[c[1]*s.W+c[0]][1]==0:
                    seen.add(c);q.append((c,d+1))
    assert distance(old[0])==distance(new[0],[(20,12)])==33
    assert distance(new[0],[(20,11)])==25

def test_local_native_move_actor_preserves_existing_scripts():
    before=at(BASE,SCENE);after=(ROOT/SCENE).read_text()
    actor='    /* Procession statue: Move it north into the recessed wall bay. */\n    { SPRITE_STONE_STATUE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(328), PIXELS(0), PIXELS(200), FACING_SOUTH, TALK_FACING_KEEP, 0 },\n'
    trigger='    { PSYNERGY_ON_ACTOR(ABILITY_MOVE), 9, CONDITION_ALWAYS, 0 },\n'
    a=after.index('static struct ActorTemplate sNorthroadHollowCrownF2Actors[]');b=after.index('/* NorthroadSepulcherF1',a)
    assert actor in after[a:b] and trigger in after[a:b]
    assert after[:a]+after[a:b].replace(actor,'').replace(trigger,'')+after[b:]==before
    for p in ('games/tbs/src/scene/quest_hollow_crown.inc','games/tbs/src/map/fab_hollow_crown_f1/map.txt','games/tbs/include/flags.h','games/tbs/text/en.po'):
        assert (ROOT/p).read_text()==at(BASE,p)
