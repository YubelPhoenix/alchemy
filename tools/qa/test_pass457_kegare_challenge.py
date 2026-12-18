"""Campaign Kegare readiness and seal follow-through, exact source checks."""
from test_pass295_continuity import ROOT, run_c, section
from test_pass457_xian_aftercare import entries,validate
import json,subprocess,re

def test_decline_preserves_first_confrontation():
    body=section('lalivero.c','  // Declining the challenge must not consume','  // Only a confirmed request for the single-enemy campaign formation')
    flags=sorted(set(re.findall(r'FLAG_\w+',body)))
    messages=sorted(set(re.findall(r'Msg\w+',body)))
    run_c('''#include <assert.h>
#include <string.h>
enum{ACTOR_PARTY_LEADER,ACTOR_MIA,FACING_SOUTH,KEGARE_X=392,KEGARE_Z=312};
'''+'enum{'+','.join(flags)+'};\nenum{'+','.join(messages)+'};\n'+f'#define NFLAGS {len(flags)}\n'+'''
static int decision,flags[NFLAGS],ended,message,count,logbuf[64];
static void Event_SetMessageId(int m){message=m;}
static void show(void){assert(count<64);logbuf[count++]=message;}
static void FieldMessage_ShowAtActor(int actor,int arg){assert(message==MsgWeyardKegareChallengeChoice);show();}
static int Event_AskYesNoWithActorAnimation(int a,int b){return decision;}
static void Event_ShowMessageAndWait(int a,int b){assert(message==MsgWeyardKegareChallengeDefer);show();}
static void Event_ShowMessageThenWait(int a,int b,int c){if(message==MsgWeyardKegareMiaDefer)assert(a==ACTOR_MIA);show();}
static void Actor_FaceDirection(int a,int b,int c){}
static void Actor_FaceActor(int a,int b,int c){}
static int Lalivero_StageKegareMia(int a){return 1;}
static int Lalivero_FrameKegare(int a,int staged){return staged;}
static int Lalivero_KegareSpeaker(int a,int framed){assert(framed==1);return a;}
static void Actor_WalkToAndWait(int a,int x,int z){}
#define PIXELS(x) (x)
static void Actor_SetPosition(int a,int x,int z){assert(x==392&&z==312);}
static void FieldCamera_FollowActor(int a,int keep){}
static void Lalivero_UnstageKegareMia(int a){assert(a==1);}
static void Event_WaitFrames(int n){}
static void Event_End(void){ended++;}
static int GameFlag_Get(int f){return flags[f];}
static void GameFlag_Set(int f){assert(f==FLAG_DARK_KEGARE_MET);flags[f]=1;}
static void challenge(void){int actor=24,staged,framed;
'''+body+'''}
int main(void){for(int mask=0;mask<(1<<NFLAGS);mask++)for(decision=0;decision<2;decision++){
for(int f=0;f<NFLAGS;f++)flags[f]=(mask>>f)&1;
int met=flags[FLAG_DARK_KEGARE_MET];ended=count=0;challenge();
assert(flags[FLAG_DARK_KEGARE_MET]==(met||!decision));assert(ended==decision);
for(int f=0;f<NFLAGS;f++)if(f!=FLAG_DARK_KEGARE_MET)assert(flags[f]==((mask>>f)&1));
int expected[64],n=0;
#define SAY(m) expected[n++]=m
#define HAS(f) flags[f]
SAY(MsgWeyardKegareChallengeChoice);
if(decision){SAY(MsgWeyardKegareChallengeDefer);SAY(MsgWeyardKegareMiaDefer);}
else{
 if(met){SAY(MsgWeyardKegareChallengeReturn);}
 else{
  if(HAS(FLAG_KEGARE_ALTIN_GATE_WON)){SAY(HAS(FLAG_WEYARD_KEGARE_EARLY)?MsgKegareRoadOpening:MsgKegareAltinOnlyOpening);SAY((HAS(FLAG_WEYARD_KEGARE_EARLY)&&HAS(FLAG_KEGARE_MOGALL_WON))?MsgKegareRoadMia:MsgKegareAltinOnlyMia);}
  else if(HAS(FLAG_WEYARD_KEGARE_EARLY)){SAY(MsgWeyardKegareReunionOpening);SAY(MsgWeyardKegareReunionForest);}
  else if(HAS(FLAG_WEYARD_KEGARE_LALIVERO_TRUST)){SAY(MsgWeyardKegareTrustBattle);}
  else{SAY(MsgDarkKegareRise);SAY(MsgDarkKegareIsaac);}
  if(HAS(FLAG_WEYARD_KEGARE_LALIVERO_TRUST)&&HAS(FLAG_JEZERA_KEGARE_LALIVERO_MET)){SAY(MsgJezeraKegareChallengeMia);SAY(MsgJezeraKegareChallengeKegare);}
  SAY((HAS(FLAG_WEYARD_KEGARE_EARLY)||HAS(FLAG_KEGARE_ALTIN_GATE_WON)||HAS(FLAG_WEYARD_KEGARE_LALIVERO_TRUST))?MsgWeyardKegareReunionName:MsgDarkKegareName);
  if(HAS(FLAG_WEYARD_MIA_DOUBLE_WITNESSED)){SAY(MsgWeyardKegareLaliveroRecall);}
  if(HAS(FLAG_WEYARD_KEGARE_WARNING_DELIVERED)){SAY(MsgWeyardKegareRouteMia);SAY(MsgWeyardKegareRouteAnswer);}
  if(HAS(FLAG_WEYARD_KEGARE_ALTIN_WITNESSED)){SAY(MsgWeyardKegareAltinMia);SAY(MsgWeyardKegareAltinAnswer);}
  if(HAS(FLAG_KEGARE_SUHALLA_MET)){SAY(MsgKegareSuhallaMiaRecall);SAY(MsgKegareSuhallaAnswer);}
  if(HAS(FLAG_WEYARD_KEGARE_ALTIN_SUPPLIES)){
   SAY(MsgWeyardKegareMedicineMia);SAY(MsgWeyardKegareMedicineAnswer);
   if(HAS(FLAG_WEYARD_ALTIN_SHOP_CLEARED)){SAY(MsgWeyardKegareMinerMia);SAY(MsgWeyardKegareMinerAnswer);}
   if(HAS(FLAG_WEYARD_ALTIN_MEDICINE_REPLACED)){SAY(MsgWeyardKegareRestitutionMia);SAY(MsgWeyardKegareRestitutionAnswer);}
  }
  if(HAS(FLAG_WEYARD_KEGARE_XIAN_RELIEF)){
   if(HAS(FLAG_WEYARD_XIAN_MANIFEST_DECIDED)){SAY(HAS(FLAG_WEYARD_XIAN_MANIFEST_ANONYMOUS)?MsgWeyardKegareManifestMia:MsgWeyardKegareManifestNamed);SAY(MsgWeyardKegareManifestAnswer);}
   else{SAY(MsgWeyardKegareManifestUnrecorded);SAY(MsgWeyardKegareManifestUnrecordedAnswer);}
  }
  SAY((HAS(FLAG_WEYARD_KEGARE_EARLY)||HAS(FLAG_KEGARE_ALTIN_GATE_WON)||HAS(FLAG_WEYARD_KEGARE_LALIVERO_TRUST))?MsgWeyardKegareReunionMia:MsgDarkKegareMiaRefutes);SAY((HAS(FLAG_WEYARD_KEGARE_EARLY)||HAS(FLAG_KEGARE_ALTIN_GATE_WON)||HAS(FLAG_WEYARD_KEGARE_LALIVERO_TRUST))?MsgWeyardKegareReunionThreat:MsgDarkKegareThreatens);
 }
 SAY(MsgDarkKegareMiaResolves);SAY(MsgDarkKegareIsaacReady);
}
assert(count==n);assert(!memcmp(logbuf,expected,n*sizeof(int)));
}return 0;}
''')

def test_direct_attack_only_prioritizes_living_sealed_mia():
    p=ROOT/'games/tbs/src/battle/battle/boss_ai.c';s=p.read_text();code=s[s.index('  // The campaign double follows'):s.index('  // Kegare tries')]
    run_c('''#include <assert.h>
typedef int s32;
enum{ENEMY_ID_FIRST=8,ENEMY_ROW_KEGARE_CAMPAIGN=170,ALLY_MAX=7,MIA=3,ABILITY_FORMULA_MASK=15,ABILITY_FORMULA_ATTACK=3,ABILITY_EFFECT_DRAIN_PP=1,ABILITY_EFFECT_SEAL=2,BOSS_AIM_STOCK=-1};
struct Unit {int id,hp,psySeal,hpMax,defendLevel;};struct AbilityDefinition {int range,flags,effect;};static struct Unit units[129];
static struct Unit *Unit_GetFar(int i){return &units[i];}
static int choose(int userId,struct AbilityDefinition *action,const int *unitIds,int count){int i;struct Unit *user=Unit_GetFar(userId);
'''+code+'''return BOSS_AIM_STOCK;}
int main(void){int ids[]={0,2,3};struct AbilityDefinition a={1,0x83,0};units[128].id=178;units[3].hp=100;units[3].psySeal=1;assert(choose(128,&a,ids,3)==2);assert(choose(128,&a,ids,2)==-1);units[3].psySeal=0;assert(choose(128,&a,ids,3)==-1);units[3].psySeal=1;units[3].hp=0;assert(choose(128,&a,ids,3)==-1);units[3].hp=100;a.range=3;assert(choose(128,&a,ids,3)==-1);a.range=1;a.flags=0x84;assert(choose(128,&a,ids,3)==-1);a.flags=0x83;a.effect=2;assert(choose(128,&a,ids,3)==-1);a.effect=1;assert(choose(128,&a,ids,3)==-1);a.effect=0;units[0].hp=40;units[0].hpMax=100;units[2].hp=100;units[2].hpMax=400;units[3].hpMax=200;units[3].defendLevel=1;assert(choose(128,&a,ids,3)==1);units[2].defendLevel=1;assert(choose(128,&a,ids,3)==0);units[0].hp=0;assert(choose(128,&a,ids,3)==2);units[0].hp=40;units[0].defendLevel=1;assert(choose(128,&a,ids,3)==2);units[3].defendLevel=0;assert(choose(128,&a,ids,3)==2);units[128].id=112;assert(choose(128,&a,ids,3)==-1);return 0;}
''')

def test_dialogue_registration():
    p='games/tbs/text/en.po';old=entries(subprocess.check_output(['git','show','09c1b067e4:'+p],cwd=ROOT,text=True));new=entries((ROOT/p).read_text());ledger=json.loads((ROOT/'docs/ashfall-pass457-vanilla-revisions.json').read_text());rows={r['id']:r for r in ledger['replacements']}
    for id in ('10435','10440','07614','07618'):
        row=rows[id];assert old[id]==(row['context'],row['original']);assert new[id]==(row['context'],row['revised'].replace('\n',r'\n'));validate(id,old[id][1],new[id][1]);assert old[id]!=new[id]
    for id in ('12722','12723','12736'):
        assert id not in old;assert id in {r['id'] for r in ledger['additions']};validate(id,new[id][1],new[id][1])
