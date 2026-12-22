"""Exercise production aftermath sequencing with engine calls isolated."""
import json
import re
from round_source_scope import ROOT, function
from test_pass295_continuity import run_c

SCENE = (ROOT/'games/tbs/src/scene/umbral_rift.c').read_text()


def test_ivan_and_chest_timing():
    body = function(SCENE,'UmbralRift_KarisAftermath')
    messages = sorted(set(re.findall(r'Msg\w+',body)))
    run_c('''#include <assert.h>
enum {'''+','.join(messages)+''',MSG_COUNT};
enum {ACTOR_IVAN,ACTOR_GARET,ACTOR_MIA,ACTOR_PARTY_LEADER,ACTOR_RITUAL_KARIS};
enum {FLAG_RIFT_WRAITH_GLIMPSED,FLAG_RIFT_WRAITH_APPROACHED,
      FLAG_DARK_RIFT_KARIS_BEATEN,FLAG_DARK_RIFT_RITUAL_SEEN,
      FLAG_BLACKMERE_WRAITH_SEEN,FLAG_OBSERVATORY_FIGURES_SEEN};
enum {UMBRAL_RITUAL_CHEST=100};
static int flags,stage,last,answers;
static void Event_Start(void){assert(stage==0);stage=1;}
static void Event_End(void){assert(stage==4 && answers==1 && (flags&12)==12);stage=5;}
static int GameFlag_Get(int f){return (flags>>f)&1;}
static void GameFlag_Set(int f){assert(stage==4);flags|=1<<f;}
static void TreasureSpot_SetPosition(int id,int x,int y){
    assert(id==100 && x==y);
    if(stage==1){assert(x==0);stage=2;}
    else {assert(stage==3 && x==-1);stage=4;}
}
static void UmbralRift_KarisSay(int m,int a){
    assert(stage==2 && a==ACTOR_RITUAL_KARIS);
    last=m;
}
static void UmbralRift_FlickerOut(int a,int b){
    assert(stage==2 && last==MsgDarkRiftKaris016);stage=3;
}
static void UmbralRift_Say(int m,int a){
    int expected=(flags&2)?MsgRiftWraithIvanAge:
                 (flags&48)?MsgRiftWraithIvanSeen:
                 (flags&1)?MsgRiftWraithIvanAfter:MsgDarkRiftKaris018;
    assert(stage==4 && GameFlag_Get(FLAG_DARK_RIFT_KARIS_BEATEN));
    if(m==MsgDarkRiftKaris017)assert(a==ACTOR_GARET);
    if(last==MsgDarkRiftKaris017){
        assert(m==expected && a==ACTOR_IVAN);answers++;
    }
    if(m==MsgDarkRiftKaris019)assert(last==expected && a==ACTOR_MIA);
    last=m;
}
#define Actor_ConfigureSpriteColor(a,b) ((void)0)
#define Actor_SetPosition(a,x,z) ((void)0)
#define Event_WaitFrames(n) ((void)0)
#define MapGrid_CenterOnFollowedPoint() ((void)0)
#define WaitFrames(n) ((void)0)
#define Event_StartScreenTransition() ((void)0)
#define Event_WaitTransitionFrames() ((void)0)
'''+body+'''
int main(void){
    int mask;
    for(mask=0;mask<64;mask++){
        if(mask&12)continue; /* set by the scene itself */
        flags=mask;stage=answers=0;last=-1;
        UmbralRift_KarisAftermath();
        assert(flags==(mask|12) && stage==5 && last==MsgDarkRiftKaris021);
    }
    return 0;
}
''')


def test_wraith_connected_replay():
    data=json.loads((ROOT/'tools/ashfall_devkit/runner/scenarios/wraith-maze-to-blade.json').read_text())
    assert data['start']['scene']=='SceneId_UmbralMaze'
    assert {'0xb44','0xbf9','0xbfa','0x8f8','0x8f9'} <= set(data['start']['clear'])
    steps=data['steps']
    baseline,=[i for i,s in enumerate(steps) if 'remember_items' in s]
    battle,=[i for i,s in enumerate(steps) if 'fight' in s]
    assert baseline<battle and steps[battle]['fight']['ending']=='victory'
    assert any(s.get('expect',{}).get('entrance')==390 for s in steps[:battle])
    assert 'FIND_ITEM(ITEM_KIKUICHIMONJI)' in SCENE
    checks=[s['reload'] for s in steps[battle:] if 'reload' in s]
    assert len(checks)==2
    for n,check in enumerate(checks):
        assert check['flags']=={'0xb44':1,'0xbfa':1,'0x8f8':1,'0x8f9':n}
        assert check['item_delta']=={'0x18':0,'0x19':n}
    assert steps[-2]['expect']==checks[1]


def test_reward_readback_rejects_wrong_or_duplicate_blade():
    from unittest.mock import Mock
    import sys
    sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/runner'))
    from ashfall_runner import Run
    steps=json.loads((ROOT/'tools/ashfall_devkit/runner/scenarios/wraith-maze-to-blade.json').read_text())['steps']
    checks=[s['reload'] for s in steps if 'reload' in s and 'item_delta' in s['reload']]
    assert len(checks)==2
    reader=Mock()
    reader.scene_id.return_value=1
    # Existing copies of both items must not be mistaken for new drops.
    reader.item_base={'0x18':1,'0x19':2}
    for claimed,check in enumerate(checks):
        for old in (0,1):
            for blade in (0,1,2):
                for chest in (0,1):
                    reader.item_count.side_effect={24:1+old,25:2+blade}.__getitem__
                    state=dict(scene=1,flags={**check['flags'],'0x8f9':chest})
                    errors=Run.check(reader,check,state)
                    assert (not errors)==(old==0 and blade==chest==claimed)
