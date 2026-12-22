"""Pin the Port Veylan follow-through, Aja witness callback and vanilla replacements."""
from pathlib import Path
import sys, subprocess, re, json, unittest
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools'))
from dark_story_rewrite import decode_msgstr
from test_pass295_continuity import run_c
BASE='f884b3c1df'
def before(p):return subprocess.check_output(['git','show',BASE+':'+p],cwd=ROOT,text=True)
class Pass453(unittest.TestCase):
 def test_native_quest_branches(self):
  src=(ROOT/'games/tbs/src/scene/northroad.c').read_text(); body=src[src.index('static void Northroad_TalkVeylanWorker'):src.index('/* An alternate, private delivery')]
  contexts=sorted(set(re.findall(r'Msg\w+',body)))
  run_c('''#include <assert.h>
#include <string.h>
enum {FLAG_VEYLAN_REGISTER_REWARDED=1, FLAG_VEYLAN_FAMILY_NOTICE_ACCEPTED, FLAG_VEYLAN_FAMILY_NOTICE_DELIVERED, FLAG_VEYLAN_ROOF_EXPLAINED};
enum {'''+','.join(contexts)+'''};
static int flags[5],answer,log[8],n,active;
static int GameFlag_Get(int f){return flags[f];}
static void GameFlag_Set(int f){assert(active);flags[f]=1;}
static void Event_Start(void){assert(!active);active=1;n=0;}
static void Event_End(void){assert(active);active=0;}
static void QuestVeylanRegister_Say(int actor,int m){assert(active&&(actor==9||actor==10));log[n++]=m;}
static int QuestVeylanRegister_Ask(int actor,int m){assert(actor==10&&m==MsgVeylanFamilyNoticeOffer&&active);log[n++]=m;return answer;}
'''+body+'''
int main(void){
 Northroad_TalkVeylanWorker();assert(n==2&&log[0]==MsgVeylanRoofLook&&log[1]==MsgVeylanRoofSky&&flags[4]&&!flags[2]);
 Northroad_TalkVeylanWorker();assert(n==1&&log[0]==MsgVeylanLodgingWorker&&!flags[2]&&!flags[3]);
 Northroad_TalkVeylanResident();assert(n==1&&log[0]==MsgVeylanFirstResident&&!flags[3]);
 flags[1]=1;Northroad_TalkVeylanResident();assert(log[0]==MsgVeylanFirstResident&&!flags[3]);
 answer=0;Northroad_TalkVeylanWorker();assert(n==2&&log[1]==MsgVeylanFamilyNoticeDeclined&&!flags[2]);
 answer=1;Northroad_TalkVeylanWorker();assert(n==2&&log[1]==MsgVeylanFamilyNoticeAccepted&&flags[2]&&!flags[3]);
 Northroad_TalkVeylanWorker();assert(n==1&&log[0]==MsgVeylanFamilyNoticeWaiting&&!flags[3]);
 Northroad_TalkVeylanResident();assert(n==1&&log[0]==MsgVeylanFamilyNoticeDelivered&&flags[3]);
 Northroad_TalkVeylanResident();assert(log[0]==MsgVeylanFamilyNoticeRepeat&&flags[3]);
 Northroad_TalkVeylanWorker();assert(log[0]==MsgVeylanFamilyNoticeThanks&&flags[3]);
 return 0;
}
''')
 def test_existing_travel_and_register_preserved(self):
  for p in ['games/tbs/src/scene/quest_veylan_register.inc','games/tbs/src/scene/world_map.c','games/tbs/include/ashfall_naval_pilot.h','games/tbs/src/game/enemies.c','games/tbs/src/battle/battle/boss_ai.c','games/tbs/src/sound/sound.c','games/tbs/src/scene/tolbi_ship_mast.c']:
   self.assertEqual((ROOT/p).read_text(),before(p),p)
  p='games/tbs/src/scene/northroad_scene_tables.inc';s=(ROOT/p).read_text();old=before(p)
  # Verify that changes to generated scene tables are only the targeted hooks.
  s=s.replace('EVENT(Northroad_TalkVeylanResident)','MSGNO(MsgVeylanFirstResident)').replace('EVENT(Northroad_TalkVeylanWorker)','MSGNO(MsgVeylanLodgingWorker)').replace('    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 9, IF_FLAG_SET(FLAG_VEYLAN_FAMILY_NOTICE_DELIVERED), MSGNO(MsgVeylanFamilyNoticeThought) },\n','')
  self.assertEqual(s,old)
 def test_aja_witness_callback(self):
  p='games/tbs/src/scene/kalay_tolbi_docks.c';src=(ROOT/p).read_text();b=src[src.index('static void KalayTolbiDocks_AjaMerchantAfter(void)'):src.index('struct Trigger gKalayTolbiDocks_TolbiTriggersStranded[]')]
  run_c('''#include <assert.h>
enum {ACTOR_DOCKS_MERCHANT_AFTER_COLOSSO=18,FLAG_WEYARD_AJA_DOCKS_WITNESSED=1,MsgWeyardAjaTolbiMerchantAfter=2,MsgAjaDockMerchantWitnessRecall=3};
static int witness,active,msg,log[2],n;
static int GameFlag_Get(int f){assert(f==1);return witness;}
static void Event_Start(void){assert(!active);active=1;n=0;}
static void Event_End(void){assert(active);active=0;}
static void Event_SetMessageId(int m){msg=m;}
static void Event_ShowMessageAndWait(int a,int f){assert(active&&a==18&&!f);log[n++]=msg;}
'''+b+'''
int main(void){KalayTolbiDocks_AjaMerchantAfter();assert(n==1&&log[0]==2);witness=1;KalayTolbiDocks_AjaMerchantAfter();assert(n==2&&log[0]==2&&log[1]==3);return 0;}
''')
 def test_genuine_vanilla_ledger(self):
  p='games/tbs/text/en.po';old=subprocess.check_output(['git','show','09c1b067e4:'+p],cwd=ROOT,text=True);base=before(p);now=(ROOT/p).read_text();ledger=json.loads((ROOT/'docs/ashfall-pass453-vanilla-revisions.json').read_text());self.assertEqual(len(ledger['replacements']),6);self.assertEqual(len(ledger['additions']),9)
  def get(t,id):return decode_msgstr(next(b for b in re.split(r'\n\s*\n',t) if re.search(r'^msgid "'+id+r'"$',b,re.M)))
  def fit(t):
   for page in t.split('{page_break}'):
    lines=re.sub(r'\{[^}]+\}','',page).splitlines();self.assertLessEqual(len(lines),3);self.assertLessEqual(max(map(len,lines)),27)
  for r in ledger['replacements']:
   self.assertEqual(get(old,r['id']),get(base,r['id']));self.assertEqual(get(old,r['id']),r['original']);self.assertEqual(get(now,r['id']).replace('\\n','\n'),r['revised']);self.assertNotEqual(get(old,r['id']),get(now,r['id']));fit(r['revised'])
  for a in ledger['additions']:
   self.assertNotIn('msgid "'+a['id']+'"',base);self.assertEqual(get(now,a['id']).replace('\\n','\n'),a['text']);fit(a['text'])
if __name__=='__main__':unittest.main()
