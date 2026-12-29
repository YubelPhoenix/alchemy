"""The Cistern Beast (Sunken Aqueduct): its slots, its rhythm, and the door's logic run as C against small stand-ins. Not a battle."""
import re, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; TBS = ROOT / 'games/tbs'
sys.path.insert(0, str(ROOT / 'tools/ashfall_devkit/battleforge'))
import battleforge as b


def test_slots_and_rhythm():
    d = b.load(TBS) if b.load.__code__.co_argcount else b.load()
    e = d['enemies'][189]['fields']
    assert e['hp'] == 1300 and e['turns'] == 1 and e['elementPreset'] == 24
    a = e['abilities']; assert a == ['ABILITY_ATTACK', 424, 490, 35, 'ABILITY_ATTACK', 'ABILITY_ATTACK', 490, 35]
    assert [i for i, v in enumerate(a) if v == 35] == [i + 1 for i, v in enumerate(a) if v == 490] == [3, 7]      # every Deluge follows its warning
    assert d['formations'][427]['fields']['memberIds'][0] == 189 or 'CISTERN' in str(d['formations'][427])
    assert 'formations' in d and not d['formations'][421].get('fields')                                                          # still the duel's
    assert re.search(r'ENCOUNTER_ZONE_AQUEDUCT_GUARDIAN = 128', (TBS / 'include/unit/overworld/overworld.h').read_text())


def test_door_logic(tmp_path):
    src = (TBS / 'src/scene/aqueduct.inc').read_text(); body = src[src.index('static void AqueductSay(s32 character,s32 actor,s32 msg) {'):src.index('/* Saves made in the first, square waterworks')]
    body = body.replace('(u16)(s32)&ResourceId_MercuryLighthouseBackdrop', '77').replace('(s32)&SceneId_AqueductRegulator', '5')
    names = sorted(set(re.findall(r'\b(?:Msg\w+|FLAG_\w+(?=[,)])|ITEM_\w+|ACTOR_\w+|ENCOUNTER_ZONE_\w+|FORMATION_\w+|BATTLE_TYPE_\w+|SPEAKER_\w+|FACING_\w+|GARET|IVAN|MIA)\b', body)) - {'FLAG_IN_PARTY'})
    c = '#include <assert.h>\n#include <string.h>\ntypedef int s32; typedef short s16; typedef unsigned short u16;\nenum {Z,' + ','.join(names) + ',N};\n' + '''
#define FLAG_IN_PARTY(x) (N+(x))
#define PIXELS(x) (x)
static int f[999], log_[99], n, yes, moved, zone, defeat; static struct {s16 special,battleMusic; int sequenceResult,entrance;} gSaveBlock; static struct {int encounter,mode;} w, *gFieldWork=&w;
static int GameFlag_Get(int i){return f[i];} static void GameFlag_Set(int i){f[i]=1;} static void GameFlag_Clear(int i){f[i]=0;}
static void FieldMessage_Show(int m,int k){log_[n++]=m;} static void BlackmereSay(int a,int m){log_[n++]=m;} static void Event_SetMessageId(int m){log_[n++]=m;}
static void Event_Start(void){} static void Event_End(void){} static void Event_OpenMessage(int a,int b){} static int Event_AskYesNoWithActorAnimation(int a,int b){return !yes;}
static void Field_RequestBattleFromEncounterTable(int z,int s){assert(z==ENCOUNTER_ZONE_AQUEDUCT_GUARDIAN&&!s);w.encounter=FORMATION_CISTERN_BEAST;}
static void Event_SetAfterBattleDestination(int s,int e){assert(s==5&&e==2);} static void Event_SetDefeatDestination(int a,int b){defeat=(a==-1&&b==-1);} static void Battle_SetType(int t){assert(t==BATTLE_TYPE_SCRIPTED);}
static void Actor_SetPosition(int a,int x,int z){moved=(x==136&&z==296);} static void Actor_FaceDirection(int a,int b,int c){} static void MapGrid_CenterOnFollowedPoint(void){} static void WaitFrames(int k){}
static void Event_StartScreenTransition(void){} static void Event_WaitTransitionFrames(void){} static int full; static int PartyInventory_Add(int i){return full?-1:0;}
static int said(int m){int i;for(i=0;i<n;i++)if(log_[i]==m)return 1;return 0;}
''' + body + '''
int main(void){
 w.mode=ACTOR_SYSTEM_MAP; f[FLAG_IN_PARTY(GARET)]=f[FLAG_IN_PARTY(IVAN)]=f[FLAG_IN_PARTY(MIA)]=1;
 AqueductReward(); assert(said(MsgWeyardAqueductNeedDrain)&&!w.encounter); n=0;                       /* under water: no beast */
 f[FLAG_AQUEDUCT_DRAINED]=1; yes=0; AqueductReward(); assert(said(MsgAqueductGuardianChoice)&&!w.encounter&&!f[FLAG_AQUEDUCT_GUARDIAN_PENDING]); n=0;   /* no */
 yes=1; AqueductReward(); assert(w.encounter&&f[FLAG_AQUEDUCT_GUARDIAN_PENDING]&&defeat&&gSaveBlock.special==77); n=0; w.encounter=0;
 gSaveBlock.entrance=2; gSaveBlock.sequenceResult=999; AqueductGuardianReturn();                          /* escaped */
 assert(moved&&!f[FLAG_AQUEDUCT_GUARDIAN_CLEARED]&&!f[FLAG_AQUEDUCT_GUARDIAN_PENDING]&&!n); moved=0;
 gSaveBlock.sequenceResult=1; AqueductGuardianReturn(); assert(!f[FLAG_AQUEDUCT_GUARDIAN_CLEARED]&&!moved);      /* a stale result is nothing */
 f[FLAG_AQUEDUCT_GUARDIAN_PENDING]=1; f[FLAG_KEEP_PARTY_POSITION]=1; AqueductGuardianReturn(); assert(!f[FLAG_AQUEDUCT_GUARDIAN_CLEARED]); f[FLAG_KEEP_PARTY_POSITION]=0;
 f[FLAG_AQUEDUCT_RING_CLAIMED]=f[FLAG_AQUEDUCT_REWARD]=1; AqueductReward(); assert(w.encounter&&said(MsgAqueductGuardianChains)); n=0; w.encounter=0;      /* an old save, both rewards taken */
 gSaveBlock.sequenceResult=1; AqueductGuardianReturn(); assert(f[FLAG_AQUEDUCT_GUARDIAN_CLEARED]&&log_[0]==MsgAqueductGuardianGone&&said(MsgAqueductGuardianMia)&&log_[n-1]==MsgAqueductSecondRecord); n=0;
 AqueductReward(); assert(!w.encounter&&said(MsgWeyardAqueductEmpty)); n=0;                             /* once only */
 f[FLAG_AQUEDUCT_RING_CLAIMED]=0; AqueductReward(); assert(f[FLAG_AQUEDUCT_RING_CLAIMED]&&said(MsgWeyardAqueductRingClaimed));
 return 0;}'''
    (tmp_path / 't.c').write_text(c); subprocess.run(['gcc', '-w', '-o', str(tmp_path / 't'), str(tmp_path / 't.c')], check=True); subprocess.run([str(tmp_path / 't')], check=True)
