"""Local berth is only an explicit return to an owned eastern ship."""
import json,subprocess,re
from test_pass457_xian_aftercare import ROOT,entries,validate
from test_pass295_continuity import run_c

def test_berth_all_flag_and_choice_combinations():
    p=ROOT/'games/tbs/src/scene/northroad.c'
    s=p.read_text().split('static void Northroad_TalkVeylanBerth(void) {')[1].split('\n}\n#endif')[0]
    run_c('''#include <assert.h>
enum {FLAG_ASHFALL_NAVAL_TRIAL,FLAG_ASHFALL_NAVAL_OWNED,FLAG_ASHFALL_NAVAL_EAST_DOCK,MsgVeylanBerthReturnOffer,MsgVeylanBerthNoBoat};
static int mask,answer,starts,ends,asks,says,exits;
static int GameFlag_Get(int f){return (mask>>f)&1;}
static void Event_Start(void){starts++;}
static void Event_End(void){ends++;}
static int QuestVeylanRegister_Ask(int a,int m){assert(a==11&&m==MsgVeylanBerthReturnOffer);asks++;return answer;}
static void QuestVeylanRegister_Say(int a,int m){assert(a==11&&m==MsgVeylanBerthNoBoat);says++;}
static void Event_SetExitRequest(int e){assert(e==3);exits++;}
static void berth(void){'''+s+'''}
int main(void){for(mask=0;mask<8;mask++)for(answer=0;answer<2;answer++){starts=ends=asks=says=exits=0;berth();assert(starts==1&&ends==1&&asks==(mask==7)&&says==(mask!=7)&&exits==(mask==7&&answer));}return 0;}''')
    # The destination must be the same native exit used by walking out.
    t=(ROOT/'games/tbs/src/scene/northroad_scene_tables.inc').read_text()
    assert 'SCENE_EXIT(3, WorldMap, WORLD_MAP_FROM_PORT_VEYLAN)' in t
    assert 'TRIGGER_TALK, 11, CONDITION_ALWAYS, EVENT(Northroad_TalkVeylanBerth)' in t
    assert '{WORLD_MAP_FROM_PORT_VEYLAN, CONDITION_ALWAYS, 7912, 0, 3928, FACING_WEST' in (ROOT/'games/tbs/src/scene/world_map.c').read_text()

def test_reconciled_dialogue_no_overlap():
    p='games/tbs/text/en.po';old=entries(subprocess.check_output(['git','show','09c1b067e4:'+p],cwd=ROOT,text=True));text=(ROOT/p).read_text();new=entries(text);ids=re.findall(r'^msgid "(\d{5})"$',text,re.M)
    assert len(set(ids))==len(ids)
    ledger=json.loads((ROOT/'docs/ashfall-pass457-vanilla-revisions.json').read_text())
    assert len(ledger['replacements'])>=31
    assert len({r['id'] for r in ledger['replacements']})==len(ledger['replacements'])
    for id in ('10431','10432'):
        row=next(r for r in ledger['replacements'] if r['id']==id)
        assert old[id]==(row['context'],row['original']);assert new[id]==(row['context'],row['revised'].replace('\n',r'\n'));validate(id,old[id][1],new[id][1]);assert old[id]!=new[id]
    names=['MsgWeyardValeRescueGiftRemembered','MsgSarahXianWatchThought','MsgWeyardOssuaryRegisterCompared','MsgWeyardBlackmereImpressionsThought','MsgWeyardCoastalReliefBoat','MsgWeyardCoastalReliefOffer','MsgWeyardCoastalReliefDirections','MsgWeyardCoastalReliefDecline','MsgWeyardCoastalReliefOwned','MsgVeylanBerthReturnOffer','MsgVeylanBerthNoBoat']
    # Later standard dialogue owns old numeric IDs; all original contexts
    # survive and relocated naval contexts are checked against the manifest.
    manifest=json.loads((ROOT/'docs/ashfall-pass457-naval-message-remap.json').read_text())
    naval={r['context']:r['standard_candidate_id'] for r in manifest['remap']}
    for name in names[:4]: assert sum(c==name for c,_ in new.values())==1
    for name in names[4:]: assert new[naval[name]][0]==name
