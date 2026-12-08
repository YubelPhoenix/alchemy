"""The notice can reach either household, without a second completion or new knowledge."""
from test_pass295_continuity import ROOT, run_c
from test_pass457_xian_aftercare import entries, validate
import json, re, subprocess


def test_shared_notice_state_matrix():
    p=ROOT/'games/tbs/src/scene/northroad.c'
    s=p.read_text(); body=s[s.index('static void Northroad_TalkVeylanWorker'):s.index('#include "northroad_scene_tables.inc"')]
    msgs=sorted(set(re.findall(r'Msg\w+',body)))
    run_c('''#include <assert.h>
enum {FLAG_VEYLAN_REGISTER_REWARDED,FLAG_VEYLAN_FAMILY_NOTICE_ACCEPTED,FLAG_VEYLAN_FAMILY_NOTICE_DELIVERED};
enum {'''+','.join(msgs)+'''};
static int f[3],writes,active,answer,n,last,actor;
static int GameFlag_Get(int x){return f[x];}
static void GameFlag_Set(int x){assert(active&&x>0);f[x]=1;writes++;}
static void Event_Start(void){assert(!active);active=1;n=0;}
static void Event_End(void){assert(active);active=0;}
static void QuestVeylanRegister_Say(int a,int m){assert(active);actor=a;last=m;n++;}
static int QuestVeylanRegister_Ask(int a,int m){assert(active&&a==10&&m==MsgVeylanFamilyNoticeOffer);return answer;}
'''+body+'''
int main(void){for(int bits=0;bits<8;bits++)for(int first=0;first<2;first++){
 for(int i=0;i<3;i++)f[i]=(bits>>i)&1;
 writes=0;int eligible=(bits&3)==3,already=!!(bits&4);
 if(first)Northroad_TalkVeylanQuayHome();else Northroad_TalkVeylanResident();
 assert(n==1&&actor==(first?8:9));
 assert(last==(eligible?(already?(first?MsgVeylanQuayNoticeRepeat:MsgVeylanFamilyNoticeRepeat):(first?MsgVeylanQuayNoticeDelivered:MsgVeylanFamilyNoticeDelivered)):(first?MsgVeylanResidentialQuayHomeTalk:MsgVeylanFirstResident)));
 assert(writes==(eligible&&!already));
 if(first)Northroad_TalkVeylanResident();else Northroad_TalkVeylanQuayHome();
 assert(n==1&&actor==(first?9:8));
 assert(last==(eligible?(first?MsgVeylanFamilyNoticeRepeat:MsgVeylanQuayNoticeRepeat):(first?MsgVeylanFirstResident:MsgVeylanResidentialQuayHomeTalk)));
 assert(writes==(eligible&&!already));assert(f[2]==(eligible||already));
 if(eligible){Northroad_TalkVeylanWorker();assert(last==MsgVeylanFamilyNoticeThanks&&writes==!already);}
 assert(f[0]==!!(bits&1)&&f[1]==!!(bits&2));
}return 0;}
''')


def test_only_existing_quest_changes():
    parent='1cfadfd990'; p='games/tbs/src/scene/northroad_scene_tables.inc'
    old=subprocess.check_output(['git','show',parent+':'+p],cwd=ROOT,text=True)
    assert (ROOT/p).read_text()==old.replace('TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgVeylanResidentialQuayHomeTalk)','TRIGGER_TALK, 8, CONDITION_ALWAYS, EVENT(Northroad_TalkVeylanQuayHome)')
    for p in ['games/tbs/src/scene/world_map.c','games/tbs/src/scene/quest_veylan_register.inc','games/tbs/include/ashfall_naval_pilot.h','games/tbs/include/flags.h']:
        assert (ROOT/p).read_text()==subprocess.check_output(['git','show',parent+':'+p],cwd=ROOT,text=True)


def test_text_registration_and_width():
    p='games/tbs/text/en.po'; now=entries((ROOT/p).read_text()); parent=entries(subprocess.check_output(['git','show','1cfadfd990:'+p],cwd=ROOT,text=True));stock=entries(subprocess.check_output(['git','show','09c1b067e4:'+p],cwd=ROOT,text=True)); ledger=json.loads((ROOT/'docs/ashfall-pass457-vanilla-revisions.json').read_text())
    row=next(x for x in ledger['replacements'] if x['id']=='07714');assert parent['07714']==stock['07714']==(row['context'],row['original']);assert now['07714']==(row['context'],row['revised'].replace('\n',r'\n'));validate('07714',stock['07714'][1],now['07714'][1])
    for id in ('12674','12676','12678','12679'):
        row=next(x for x in ledger['original_ashfall_revisions'] if x['id']==id);assert parent[id]==(row['context'],row['original']);assert now[id]==(row['context'],row['revised'].replace('\n',r'\n'));validate(id,parent[id][1],now[id][1])
    for id in ('12939','12940'):
        row=next(x for x in ledger['additions'] if x['id']==id);assert id not in parent;assert now[id]==(row['context'],row['text'].replace('\n',r'\n'));validate(id,now[id][1],now[id][1])
