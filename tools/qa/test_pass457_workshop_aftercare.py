"""Blackmere workshop furniture, navigation, and earned repeat conversations."""
from pathlib import Path
import sys, subprocess, re
from test_pass295_continuity import section, run_c, ROOT
sys.path[:0]=[str(ROOT/'tools/qa/collision'),str(ROOT/'tools/qa/map_graphics')]
import core,sim

def test_furniture_pairs_and_reachability():
    m=core.Map(ROOT,'Field_EditorBlackmereWorkshop')
    p='games/tbs/src/map/map_editor_blackmere_workshop/map.txt'
    old=subprocess.check_output(['git','show','d7fdd47300:'+p],cwd=ROOT,text=True).splitlines()
    new=(ROOT/p).read_text().splitlines(); assert old[0]==new[0] and len(old)==len(new)
    changes={(x,y) for y,(a,b) in enumerate(zip(old[1:],new[1:])) for x,(v,w) in enumerate(zip(a.split(),b.split())) if v!=w}
    target={(x,y) for x in (3,4,6,7) for y in (11,12)}
    assert changes==target|{(x,y+17) for x,y in target}
    for x,y in target: assert m.cell(x,y)['behavior']==255
    seen,_=sim.reach(m,[(9,15)],[(11,9)])
    assert len(seen)==102
    assert {(9,16),(10,16),(11,10),(10,9),(5,13),(6,10),(4,10)}<=seen
    assert all((x,y) in seen or (x,y)==(11,9) for x in range(3,17) for y in range(4,15) if m.cell(x,y)['behavior']==0)
    assert not m.P.render_detailed(m.row)[1]

def test_repeat_and_reward_order():
    code=section('gaol.c','static void WorkshopTalk(void) {','static const struct SceneEntrance workshopEntrances')
    names=sorted(set(re.findall(r'(?:FLAG_MOURNHOLLOW_\w+|Msg\w+)',code)))
    run_c('#include <assert.h>\n#include <string.h>\nenum {ACTOR_FIRST_PLACED,ITEM_SMOKE_BOMB,ITEM_HARD_NUT};\nenum {'+','.join(names)+'};\n'+'''
static int f[256],depth,full,smoke,nut,last;
static void Event_Start(void){assert(depth++==0);}static void Event_End(void){assert(depth--==1);}
static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){f[x]=1;}
static void FieldMessage_Show(int m,int v){assert(v==1);last=m;}
static void BlackmereSay(int a,int m){assert(a==ACTOR_FIRST_PLACED);last=m;}
static int PartyInventory_Add(int i){if(full)return -1;if(i==ITEM_HARD_NUT)nut++;else{assert(i==ITEM_SMOKE_BOMB);smoke++;}return 0;}
'''+code+'''
int main(void){for(int compared=0;compared<2;compared++)for(int joint=0;joint<2;joint++){
 memset(f,0,sizeof(f)); depth=smoke=nut=0;full=1;
 f[FLAG_MOURNHOLLOW_CLERK_COMPARED]=compared;f[FLAG_MOURNHOLLOW_JOINT_REVIEW]=joint;
 WorkshopTalk();assert(!smoke&&!nut&&!f[FLAG_MOURNHOLLOW_WORKSHOP_REWARD]);
 full=0;WorkshopTalk();assert(smoke==compared);
 full=1;WorkshopTalk();assert(!nut&&!f[FLAG_MOURNHOLLOW_JOINT_REWARD]);
 full=0;WorkshopTalk();WorkshopTalk();assert(smoke==compared&&nut==(compared&&joint)&&!depth);
 assert(last==(!compared?MsgWeyardBlackmereWorkshopTalk:joint?MsgWeyardWorkshopJointAfter:MsgWeyardMournhollowWorkshopRepeat));
}return 0;}
''')
    s=(ROOT/'games/tbs/src/scene/gaol.c').read_text();assert s.index('IF_FLAG_SET(FLAG_MOURNHOLLOW_JOINT_REWARD),MSGNO(MsgWeyardWorkshopJointMind)')<s.index('IF_FLAG_SET(FLAG_MOURNHOLLOW_WORKSHOP_REWARD),MSGNO(MsgWeyardMournhollowWorkshopRewardMind)')
