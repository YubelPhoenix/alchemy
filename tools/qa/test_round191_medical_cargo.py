"""Round191: optional medical cargo, persistent once-only state, protected scope."""
import json,re,subprocess,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2]; B='25a0db20f2'; C='78853a1466'; P='games/tbs/'
sys.path.insert(0,str(R/'tools/ashfall_devkit/quest'))
import quest_gen

def base(p):return subprocess.check_output(['git','show',B+':'+p],cwd=R)
def current(p):return subprocess.check_output(['git','show',C+':'+p],cwd=R)

def test_owned_flags_unique_and_not_reserved():
 s=(R/P/'include/flags.h').read_text(); ids={k:int(v,16) for k,v in re.findall(r'#define\s+(FLAG_\w+)\s+(0x[0-9a-f]+)',s)}
 a=[ids['FLAG_VEYLAN_MEDICAL_'+k] for k in ('LOADED','DELIVERED')]
 lo,hi=quest_gen.owner_ranges(R)['gpt']; assert len(set(a))==2 and all(lo<=v<=hi and list(ids.values()).count(v)==1 for v in a)
 assert not set(a)&set(range(0xb48,0xb68))

def test_cargo_payment_requires_actual_item_and_both_harbors():
 q=json.loads((R/'docs/quests/veylan_medical.json').read_text());rules=q['npcs'][0]['when']
 assert rules[0]['if']=={'flag':'delivered'}
 g=rules[1]['if']['all'];assert {x.get('flag') for x in g if 'flag' in x}=={'FLAG_ASHFALL_NAVAL_TRIAL','FLAG_ASHFALL_NAVAL_OWNED','FLAG_ASHFALL_NAVAL_EAST_DOCK','FLAG_VEYLAN_DISPATCH_REWARDED','FLAG_VEYLAN_MEDICAL_LOADED'}
 assert {'not_flag':'FLAG_ASHFALL_NAVAL_BEACH'} in g
 o=rules[1]['script'][0];assert o['if']=={'has_item':'ITEM_VIAL'}
 assert o['then'][0]['yes'][:2]==[{'take_item':'ITEM_VIAL'},{'give_coins':100,'once_flag':'delivered'}]
 assert o['then'][0]['no']==[{'say':'later'}]
 s=(R/P/'src/scene/quest_veylan_medical.inc').read_text();assert 'QuestVeylanDispatch_TalkDockhand(actor)' in s
 l=(R/P/'src/scene/lalivero.c').read_text().split('} else if (GameFlag_Get(FLAG_VEYLAN_DISPATCH_ACCEPTED) &&',1)[1].split('} else if (GameFlag_Get(FLAG_ASHFALL_NAVAL_TRIAL))',1)[0]
 for gate in ('GameFlag_Get(FLAG_VEYLAN_DISPATCH_RECEIVED)','!GameFlag_Get(FLAG_VEYLAN_MEDICAL_LOADED)','GameFlag_Get(FLAG_ASHFALL_NAVAL_TRIAL)','!GameFlag_Get(FLAG_ASHFALL_NAVAL_EAST_DOCK)','!GameFlag_Get(FLAG_ASHFALL_NAVAL_BEACH)','PartyInventory_HasSpace()','PartyInventory_GiveItem(ITEM_VIAL, 0) != -1'):assert gate in l
 assert l.index('PartyInventory_GiveItem')<l.index('GameFlag_Set(FLAG_VEYLAN_MEDICAL_LOADED)')

def test_no_unowned_runtime_changes():
 # Scope against exact pre-round base. Historical older tests are not cumulative scope claims.
 changed=set(subprocess.check_output(['git','diff','--name-only',B,C,'--',P],cwd=R,text=True).splitlines())
 allowed={P+x for x in ('include/flags.h','src/scene/import/northroad.s','src/scene/import/lalivero.s','src/scene/lalivero.c','src/scene/northroad.c','src/scene/northroad_scene_tables.inc','src/scene/quest_veylan_medical.inc','text/en.po')}
 assert changed<=allowed
 l=P+'src/scene/lalivero.c'; s=current(l);start=s.index(b'    } else if (GameFlag_Get(FLAG_VEYLAN_DISPATCH_ACCEPTED) &&');end=s.index(b'\n    }\n  } else if (GameFlag_Get(FLAG_ASHFALL_NAVAL_TRIAL))',start);assert s[:start]+s[end+1:]==base(l)
 for p,ins in [('src/scene/northroad.c',b'#include "quest_veylan_medical.inc"\n'),('src/scene/northroad_scene_tables.inc',b'    { TRIGGER_TALK, 8, CONDITION_ALWAYS, EVENT(QuestVeylanMedical_TalkDockhand) },\n'),('src/scene/import/northroad.s',b'\t.set import.PartyInventory_CountItem, 1\n\t.set import.PartyInventory_Remove, 1\n'),('src/scene/import/lalivero.s',b'\t.set import.PartyInventory_HasSpace, 1\n')]:assert current(P+p).replace(ins,b'',1)==base(P+p)
 assert current(P+'text/en.po').startswith(base(P+'text/en.po'))
