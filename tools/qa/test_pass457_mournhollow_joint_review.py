"""Exact-source state transitions for the optional joint record review and reward.
The old Smoke Bomb remains independent; a full inventory cannot consume either reward.
"""
import re, json, hashlib, subprocess, sys
from pathlib import Path
from test_pass295_continuity import section,run_c,ROOT
from test_pass457_xian_aftercare import entries,validate

def test_joint_review_and_reward_all_branches():
    code=section('gaol.c','static void ClerkHomeTalk(void) {','static const struct SceneEntrance clerkhomeEntrances')+section('gaol.c','static void WorkshopTalk(void) {','static const struct SceneEntrance workshopEntrances')
    names=sorted(set(re.findall(r'(?:FLAG_(?:MOURNHOLLOW|OSSUARY)_\w+|MsgWeyard\w+)',code)))
    run_c('''#include <assert.h>
#include <string.h>
enum {ACTOR_PARTY_LEADER,ACTOR_FIRST_PLACED,ITEM_SMOKE_BOMB,ITEM_HARD_NUT};
'''+ 'enum{'+','.join(names)+'};\n'+'''
static int f[256],depth,choice,asks,full,smoke,nut,last;
static void Event_Start(void){assert(depth++==0);}static void Event_End(void){assert(depth--==1);}
static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){f[x]=1;}
static void FieldMessage_Show(int m,int v){assert(v==1);last=m;}
static void BlackmereSay(int a,int m){assert(a==0||a==1);last=m;}
static void Event_SetMessageId(int m){last=m;}static void Event_OpenMessage(int a,int v){assert((a==0||a==1)&&!v);}
static int Event_AskYesNoWithActorAnimation(int a,int v){assert(a==0&&!v);asks++;return choice;}
static int PartyInventory_Add(int i){if(full)return -1;if(i==ITEM_HARD_NUT)nut++;else{assert(i==ITEM_SMOKE_BOMB);smoke++;}return 0;}
'''+code+'''
int main(void){
for(int compared=0;compared<2;compared++)for(int shared=0;shared<2;shared++)for(int old=0;old<2;old++){
 memset(f,0,sizeof(f));depth=asks=smoke=nut=full=0;
 f[FLAG_MOURNHOLLOW_CLERK_COMPARED]=compared;
 f[FLAG_MOURNHOLLOW_RECONSTRUCTED]=compared;
 f[FLAG_OSSUARY_IMPRESSIONS_SHARED]=shared;
 f[FLAG_MOURNHOLLOW_WORKSHOP_REWARD]=old;
 ClerkHomeTalk();assert(f[FLAG_MOURNHOLLOW_JOINT_REVIEW]==(compared&&shared));
 ClerkHomeTalk();assert(!asks);if(compared&&shared)assert(last==MsgWeyardMournhollowJointRepeat);
 full=1;WorkshopTalk();assert(!nut&&!smoke&&!f[FLAG_MOURNHOLLOW_JOINT_REWARD]);
 full=0;WorkshopTalk();WorkshopTalk();WorkshopTalk();
 assert(smoke==(compared&&!old));assert(nut==(compared&&shared));
 assert(f[FLAG_MOURNHOLLOW_JOINT_REWARD]==(compared&&shared));assert(!depth);
}
return 0;}
''')

def test_family_branch_precedence():
    src=(ROOT/'games/tbs/src/scene/gaol.c').read_text()
    # The aunt now uses a scripted event to retain the theft aftermath.
    # Assert dispatch and the actual mutually exclusive branch ordering.
    assert '{TRIGGER_TALK,ACTOR_FIRST_PLACED,CONDITION_ALWAYS,EVENT(BlackmereFamilyTalk)}' in src
    talk=section('gaol.c','static void BlackmereFamilyTalk(void) {','static void BlackmereTheftTalk(void)')
    joint='if (GameFlag_Get(FLAG_MOURNHOLLOW_JOINT_REVIEW)) msg=MsgWeyardMournhollowJointFamily;'
    marks='else if (GameFlag_Get(FLAG_OSSUARY_IMPRESSIONS_SHARED)) msg=MsgWeyardBlackmereFamilyMarksTalk;'
    assert talk.index(joint)<talk.index(marks)<talk.index('BlackmereSay(ACTOR_FIRST_PLACED,msg);')
    trig='PSYNERGY_ON_ACTOR(ABILITY_MIND_READ)'
    assert src.index(f'{trig},ACTOR_FIRST_PLACED,IF_FLAG_SET(FLAG_MOURNHOLLOW_JOINT_REVIEW),MSGNO(MsgWeyardMournhollowJointFamilyMind)')<src.index(f'{trig},ACTOR_FIRST_PLACED,IF_FLAG_SET(FLAG_OSSUARY_IMPRESSIONS_SHARED),MSGNO(MsgWeyardBlackmereFamilyMarksMind)')

def test_replacements_and_additions_registered():
    p='games/tbs/text/en.po';base=entries(subprocess.check_output(['git','show','09c1b067e4:'+p],cwd=ROOT,text=True)); now=entries((ROOT/p).read_text());ledger=json.loads((ROOT/'docs/ashfall-pass457-vanilla-revisions.json').read_text()); rows={r['id']:r for r in ledger['replacements']}
    for i in ('10646','10647'):
        assert base[i]==(rows[i]['context'],rows[i]['original']);assert now[i]==(rows[i]['context'],rows[i]['revised'].replace('\n',r'\n'));assert base[i]!=now[i];validate(i,base[i][1],now[i][1])
    for i in map(str,range(12761,12769)):
        assert i not in base and i in {r['id'] for r in ledger['additions']};validate(i,now[i][1],now[i][1])

def test_gallery_pavement_preserves_all_behavior_and_shapes():
    sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'));import mapfab
    s=mapfab.Source.get('map_editor_ossuarygallery')
    # Four cells opened in the December 15 rebuild: (11,3) (19,3) (10,14) (18,14). None closed.
    # The entire raw map grid is pinned by behavior/shape rather than its art.
    raw=(ROOT/'games/tbs/src/map/map_editor_ossuarygallery/map.txt').read_text().splitlines()[1:]
    attrs=[cell.split(':')[1:] for line in raw for cell in line.split()]
    assert hashlib.sha256(json.dumps(attrs,separators=(',',':')).encode()).hexdigest()=='814d5c903891cdd705c8d6a6df5d0929ef86badab6367635949ab3b89519b503'
    for y in (17,18):
        for x in range(5,25):
            assert s.cell(0,x,y)[1:]==(0,0)
            assert s.cell(0,x,y)[0] in (0x5a,0xc3,0xc5)
    assert not mapfab.project().render(s.row)[1]
