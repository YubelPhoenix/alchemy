"""Round209: optional rescue rigging, no ship/world ownership mutations."""
import json,re,subprocess,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2]; B='6490c46321'; P='games/tbs/'
sys.path.insert(0,str(R/'tools/ashfall_devkit/quest'))
import quest_gen

def test_flag_unique_and_owned():
 s=(R/P/'include/flags.h').read_text(); ids={k:int(v,16) for k,v in re.findall(r'#define\s+(FLAG_\w+)\s+(0x[0-9a-f]+)',s)}
 v=ids['FLAG_VEYLAN_RESCUE_RIGGING_FUNDED'];lo,hi=quest_gen.owner_ranges(R)['gpt'];assert lo<=v<=hi and list(ids.values()).count(v)==1 and v not in set(range(0xb48,0xb68))
 old=subprocess.check_output(['git','show',B+':'+P+'include/flags.h'],cwd=R,text=True);assert v not in {int(x,16) for x in re.findall(r'0x[0-9a-fA-F]+',old)}

def test_real_payment_optional_and_once():
 q=json.loads((R/'docs/quests/veylan_rescue_rigging.json').read_text());rules=q['npcs'][0]['when'];assert rules[0]['if']=={'all':[{'flag':'FLAG_VEYLAN_MEDICAL_DELIVERED'},{'flag':'funded'}]}
 g=rules[1]['if']['all'];assert {x['flag'] for x in g if 'flag' in x}=={'FLAG_VEYLAN_MEDICAL_DELIVERED','FLAG_ASHFALL_NAVAL_TRIAL','FLAG_ASHFALL_NAVAL_OWNED','FLAG_ASHFALL_NAVAL_EAST_DOCK'};assert {'not_flag':'FLAG_ASHFALL_NAVAL_BEACH'} in g and {'not_flag':'funded'} in g
 op=rules[1]['script'][0];assert op['if']=={'coins_at_least':40};assert op['then'][0]['yes'][:2]==[{'take_coins':40},{'set':'funded'}];assert op['then'][0]['no']==[{'say':'declined'}];assert op['else']==[{'say':'short'}]
 s=(R/P/'src/scene/quest_veylan_rescue_rigging.inc').read_text();assert 'QuestVeylanMedical_TalkDockhand(actor)' in s and s.index('gSaveBlock.coins >= 40')<s.index('Party_AdjustCoins(-40)')<s.index('GameFlag_Set(FLAG_VEYLAN_RESCUE_RIGGING_FUNDED)')

def test_scope_and_native_shop_preserved():
 changed=set(subprocess.check_output(['git','diff','--name-only',B,'7f903c0fd1','--',P],cwd=R,text=True).splitlines());assert changed<={P+x for x in ('include/flags.h','src/scene/northroad.c','src/scene/northroad_scene_tables.inc','src/scene/quest_veylan_rescue_rigging.inc','text/en.po')}
 p=P+'src/scene/northroad.c';old=subprocess.check_output(['git','show',B+':'+p],cwd=R,text=True);s=subprocess.check_output(['git','show','7f903c0fd1:'+p],cwd=R,text=True);assert s.replace('#include "quest_veylan_rescue_rigging.inc"\n','',1).replace('GameFlag_Get(FLAG_VEYLAN_RESCUE_RIGGING_FUNDED) ? MsgVeylanRescueRiggingNetmaker : MsgVeylanResidentialNetmakerTalk','MsgVeylanResidentialNetmakerTalk',1)==old
 p=P+'src/scene/northroad_scene_tables.inc';s=subprocess.check_output(['git','show','7f903c0fd1:'+p],cwd=R,text=True);assert s.replace('    { TRIGGER_TALK, 8, CONDITION_ALWAYS, EVENT(QuestVeylanRescueRigging_TalkDockhand) },\n','',1)==subprocess.check_output(['git','show',B+':'+p],cwd=R,text=True)
 p=P+'text/en.po';old=subprocess.check_output(['git','show',B+':'+p],cwd=R);s=subprocess.check_output(['git','show','7f903c0fd1:'+p],cwd=R);assert s.startswith(old)
 for line in s[len(old):].decode().splitlines():
  if line.startswith('msgstr '):
   t=re.sub(r'\{end_(?:now|wait)\}','',line[8:-1]);assert all(len(page.split(r'\n'))<=3 and all(len(l)<=27 for l in page.split(r'\n')) for page in t.split('{page_break}'))
