"""Exact-source guards for the roadside warning and Heart's optional duel."""
import re, json, subprocess
from test_pass295_continuity import ROOT, section, run_c
from test_pass457_xian_aftercare import entries, validate

def test_guard_warning_independent_of_other_aid():
    body=section('suhalla_gate.c','  // The roadside warning has meaning only','  if (GameFlag_Get(FLAG_WEYARD_GONDOWAN_DISPATCH_SENT))')
    run_c('''#include <assert.h>
enum {FLAG_SUHALLA_GATE_ATTACK_SEEN, FLAG_WEYARD_HEART_DESERT_CONTACT, FLAG_WEYARD_HEART_DESERT_WARN, MsgWeyardHeartRoadWatchFollowup, ACTOR_WEST_GUARD};
static int flags[3],msg,n;
static int GameFlag_Get(int f){return flags[f];}
static void Event_SetMessageId(int m){msg=m;}
static void Event_ShowMessageAndWait(int a,int f){assert(a==ACTOR_WEST_GUARD&&!f&&msg==MsgWeyardHeartRoadWatchFollowup);n++;}
static void followup(void){
'''+body+'''}
int main(void){for(int mask=0;mask<8;mask++){for(int i=0;i<3;i++)flags[i]=(mask>>i)&1;n=0;followup();followup();assert(n==2*(mask==7));for(int i=0;i<3;i++)assert(flags[i]==((mask>>i)&1));}return 0;}
''')

def test_heart_does_not_open_dialogue_with_invalid_battle_state():
    guard=section('suhalla_desert.c','static void SuhallaDesert_TalkToHeart(void) {','  Actor_FaceActor(ACTOR_DESERT_HEART, ACTOR_PARTY_LEADER, 0);')
    guard=guard.replace('  s16 oldSpecial, oldMusic;\n','').replace('  s32 recognized;\n','')
    run_c('''#include <assert.h>
#include <stdint.h>
typedef intptr_t s32;
static char SceneId_SuhallaDesertSouth;
static struct {s32 sceneId;}gSaveBlock;
static struct {int encounter,mode;}field,*gFieldWork=&field;
enum {FLAG_COLOSSO_OVER,FLAG_DARK_HEART_BEATEN,FLAG_LINK_BATTLE,FLAG_DARK_HEART_MET,ACTOR_DESERT_HEART,ACTOR_SYSTEM_MAP};
static int flags[4],present,n;
static int GameFlag_Get(int f){return flags[f];}
static void GameFlag_Set(int f){assert(f==FLAG_DARK_HEART_MET);flags[f]=1;}
static int Actor_GetById(int a){assert(a==ACTOR_DESERT_HEART);return present;}
static void Event_Start(void){n++;}
'''+guard+'''}
int main(void){for(int m=0;m<128;m++){gSaveBlock.sceneId=(m&1)?(s32)&SceneId_SuhallaDesertSouth:0;flags[0]=!!(m&2);flags[1]=!!(m&4);present=!!(m&8);field.encounter=!!(m&16);field.mode=(m&32)?ACTOR_SYSTEM_MAP:0;flags[2]=!!(m&64);flags[3]=n=0;SuhallaDesert_TalkToHeart();assert(n==(m==43)&&flags[3]==n);}return 0;}
''')

def test_vanilla_revisions_and_optional_route_invariance():
    p='games/tbs/text/en.po';old=entries(subprocess.check_output(['git','show','09c1b067e4:'+p],cwd=ROOT,text=True));new=entries((ROOT/p).read_text());ledger=json.loads((ROOT/'docs/ashfall-pass457-vanilla-revisions.json').read_text());rows={r['id']:r for r in ledger['replacements']}
    for i in ('09807','09808','09809'):
        row=rows[i];assert old[i]==(row['context'],row['original']);assert new[i]==(row['context'],row['revised'].replace('\n',r'\n'));validate(i,old[i][1],new[i][1]);assert old[i]!=new[i]
    for path,marker in [('games/tbs/src/scene/suhalla_desert.c','  Actor_FaceActor(ACTOR_DESERT_HEART, ACTOR_PARTY_LEADER, 0);'),('games/tbs/src/scene/suhalla_gate.c','  if (GameFlag_Get(FLAG_WEYARD_GONDOWAN_DISPATCH_SENT)) {')]:
        now=(ROOT/path).read_text();prior=subprocess.check_output(['git','show','0292fa3ee9:'+path],cwd=ROOT,text=True)
        start='static void SuhallaDesert_TalkToHeart(void)' if 'desert' in path else 'static void SuhallaGate_TalkToWestGuardAfterAttack(void)'
        assert now[now.index(marker,now.index(start)):]==prior[prior.index(marker,prior.index(start)):]
