"""Source candidate: optional survey staging, local tactical hint, and Tolbi creditor scene.
No native ROM or actor sprite/collision acceptance is implied by these host tests.
"""
from pathlib import Path
import json, re, sys, subprocess
from collections import deque
from test_pass295_continuity import ROOT, SC, section, run_c
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
sys.path.insert(0,str(ROOT/'tools/dark_story'))
import mapfab
from verify_effective_catalogue import parse_catalogue
from dark_story_rewrite import validate, decode_msgstr

def test_notice_all_flag_states_and_repeat():
    body=section('survey_cavern.c','static void SurveyEntrance_ReadNotice(void) {','static const struct ActorTemplate sSurveyEntranceActors')
    flags=sorted(set(re.findall(r'FLAG_\w+',body)))
    msgs=sorted(set(re.findall(r'Msg\w+',body)))
    run_c('''#include <assert.h>
#include <string.h>
'''+ 'enum{'+','.join(flags)+',NFLAGS};\nenum{'+','.join(msgs)+'};\n'+'''
enum{ACTOR_PARTY_LEADER};
static int f[NFLAGS],depth,msg,notice,reply;
static int GameFlag_Get(int flag){return f[flag];}
static void Event_Start(void){assert(depth++==0);}
static void Event_End(void){assert(depth--==1);}
static void FieldMessage_Show(int m,int zoom){assert(depth==1&&zoom==1&&m==MsgSurveyEntryNotice);notice++;}
static void Event_SetMessageId(int m){msg=m;}
static void Event_ShowMessageAndWait(int a,int v){assert(a==ACTOR_PARTY_LEADER&&v==0&&depth==1);reply++;}
'''+body+'''
int main(void){for(int mask=0;mask<(1<<NFLAGS);mask++){
 for(int i=0;i<NFLAGS;i++)f[i]=(mask>>i)&1;
 int before[NFLAGS];memcpy(before,f,sizeof f);notice=reply=0;msg=-1;
 int expected=f[FLAG_SURVEY_GUARDIAN_REPORTED]?MsgSurveyEntryCrew:f[FLAG_SURVEY_GOLEM_BEATEN]?MsgSurveyEntryReport:f[FLAG_SURVEY_WINCH_OPEN]?MsgSurveyEntryOpen:-1;
 SurveyEntrance_ReadNotice();assert(msg==expected&&notice==1&&reply==(expected!=-1)&&depth==0);
 SurveyEntrance_ReadNotice();assert(msg==expected&&notice==2&&reply==2*(expected!=-1)&&depth==0);
 assert(!memcmp(before,f,sizeof f));
}return 0;}
''')

def test_entrance_layout_and_reciprocal_ports():
    s=mapfab.Source.get('map_editor_kalaysurveyentrancestudy')
    code=(SC/'survey_cavern.c').read_text(); actors=section('survey_cavern.c','static const struct ActorTemplate sSurveyEntranceActors','static const struct Trigger sSurveyEntranceTriggers')
    footprints={(int(x)//16,int(z)//16) for x,z in re.findall(r'PIXELS\((\d+)\), 0, PIXELS\((\d+)\)',actors)}
    assert footprints=={(7,12),(5,11),(7,10)}
    for x,y in footprints:
        assert s.cell(0,x,y)[1]==0
    # Coarse conservative check, excluding every staged actor cell AND one
    # neighboring cell to the east of the larger cart/crates sprites.
    blocked=footprints|{(6,11),(8,10)}
    def walkable(p):
        x,y=p;return 0<=x<s.W and 0<=y<s.H and p not in blocked and s.cell(0,x,y)[1] in (0,1,2)
    def neighbors(p):
        x,y=p;return [(x+dx,y+dy) for dx,dy in ((0,1),(1,0),(0,-1),(-1,0))]
    for origin in ((9,20),(12,6)):
        assert walkable(origin);seen={origin};queue=deque([origin])
        while queue:
            for p in neighbors(queue.popleft()):
                if p not in seen and walkable(p):seen.add(p);queue.append(p)
        assert {(9,20),(12,6),(9,21),(10,21),(12,5),(13,5),(7,13)}<=seen
    triggers=section('survey_cavern.c','static const struct Trigger sSurveyEntranceTriggers','/* Flooded chamber')
    assert '{ TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 }' in triggers
    assert '{ TRIGGER_EXIT, 2, CONDITION_ALWAYS, 2 }' in triggers
    assert 'EVENT(SurveyEntrance_ReadNotice)' in triggers
    assert 'return sSurveyEntranceActors;' in code and 'return sSurveyEntranceTriggers;' in code
    # Map source is unmodified: only actors have been introduced.
    path='games/tbs/src/map/map_editor_kalaysurveyentrancestudy/map.txt'
    assert (ROOT/path).read_bytes()==subprocess.check_output(['git','show','2afc8fc84b:'+path],cwd=ROOT)

def test_aja_scene_staging_and_knowledge():
    scene=section('kalay_tolbi_docks.c','static void KalayTolbiDocks_TalkToAja(void) {','/// The rooms at the docks')
    order=['MsgWeyardAjaTolbiMerchant01','MsgWeyardAjaTolbiAja01','Actor_FaceActor(ACTOR_PARTY_LEADER, ACTOR_DOCKS_AJA, 0)','Actor_FaceActor(ACTOR_DOCKS_AJA, ACTOR_PARTY_LEADER, 0)','GameFlag_Get(FLAG_ALDERWATCH_AJA_INTRO_DONE)','MsgWeyardAjaTolbiIsaacKnown','MsgWeyardAjaTolbiIsaacUnknown','MsgWeyardAjaTolbiAja02','MsgWeyardAjaTolbiMerchant02','MsgWeyardAjaTolbiAja03','MsgWeyardAjaDockFinalOrder','GameFlag_Set(FLAG_WEYARD_AJA_DOCKS_WITNESSED)']
    assert [scene.index(x) for x in order]==sorted(scene.index(x) for x in order)
    assert 'Actor_FaceActor(ACTOR_DOCKS_AJA, ACTOR_DOCKS_MERCHANT, 0)' in scene[scene.index('MsgWeyardAjaTolbiAja02'):scene.index('MsgWeyardAjaTolbiMerchant02')]
    assert 'FLAG_WEYARD_ALTIN' not in scene

def test_catalogue_and_tactical_hint():
    text=(ROOT/'games/tbs/text/en.po').read_text(); now,_=parse_catalogue(text)
    ledger=json.loads((ROOT/'docs/ashfall-pass457-vanilla-revisions.json').read_text())
    for r in ledger['original_ashfall_revisions'][-4:]+ledger['replacements'][-1:]:
        assert now[int(r['id'])]==(r['context'],r['revised'].replace('\n',r'\n'))
        validate(r['id'],r['original'],now[int(r['id'])][1])
    for r in ledger['additions'][-4:]:
        assert now[int(r['id'])]==(r['context'],r['text'].replace('\n',r'\n'))
        validate(r['id'],now[int(r['id'])][1],now[int(r['id'])][1])
    row=(ROOT/'games/tbs/src/game/enemies.c').read_text().split('// Row 172: Rift Golem',1)[1].split('// Row 173:',1)[0]
    assert '.weakEffects = {ABILITY_EFFECT_DEFENSE_DOWN_2, ABILITY_EFFECT_DEFENSE_DOWN}' in row
    assert 'Weaken its defenses' in now[11934][1]
