"""Exact-source checks for the floodgate and repeat-reward changes; not gameplay."""
import unittest
from test_pass295_continuity import section, run_c, SC

class Pass329(unittest.TestCase):
    def test_legacy_and_gate(self):
        actors = section('kolima_forest_floodgate.c', 'const struct ActorTemplate *KolimaForestFloodgate_GetActorTemplates(void) {', '/// The logs, the switch')
        gate = section('kolima_forest_floodgate.c', 'static void KolimaForestFloodgate_ClearSwitchRoots(void) {', '  FieldCamera_SetSpeedParameters')
        run_c('''#include <assert.h>
#include <string.h>
struct ActorTemplate {int dummy;};
static struct ActorTemplate gKolimaForestFloodgateActorTemplates[1];
enum{FLAG_TRET_DEFEATED,FLAG_KOLIMA_CURSE_LIFTED,FLAG_WEYARD_FLOODGATE_ROOTS_CLEARED,MsgWeyardFloodgateRoots};
static int f[3],started,ended,msg;
static int GameFlag_Get(int a){return f[a];}
static void GameFlag_Set(int a){f[a]=1;}
static void Event_Start(void){started++;}
static void Event_End(void){ended++;}
static void FieldMessage_Show(int a,int b){assert(a==MsgWeyardFloodgateRoots&&b==1);msg++;}
typedef int s32;
'''+actors+gate.replace('  s32 nextShakeChance;','')+'''  Event_End(); }
int main(void){for(int t=0;t<2;t++)for(int c=0;c<2;c++)for(int r=0;r<2;r++){
  f[0]=t;f[1]=c;f[2]=r;started=ended=msg=0;
  assert(KolimaForestFloodgate_GetActorTemplates()==gKolimaForestFloodgateActorTemplates);
  assert(f[2]==(t||c||r));KolimaForestFloodgate_FlipFloodgateSwitch();
  assert(started==1&&ended==1&&msg==!(t||c||r));
  KolimaForestFloodgate_ClearSwitchRoots();assert(f[2]);
}return 0;}
''')
        source=(SC/'kolima_forest_floodgate.c').read_text()
        self.assertIn('PIXELS(312), 0, PIXELS(440)',source)
        self.assertIn('PSYNERGY_ON_ACTOR(ABILITY_WHIRLWIND), ACTOR_SWITCH_ROOTS',source)
    def test_repeat_warning(self):
        s=section('survey_cavern.c','static void SurveyAncient_ReadWarning(void) {','static const struct ActorTemplate sSurveyAncientActors')
        run_c('''#include <assert.h>
enum{FLAG_SURVEY_ANCIENT_WARNING_READ,FLAG_SURVEY_GOLEM_BEATEN,FLAG_SURVEY_GOLEM_CHEST,FLAG_SURVEY_GUARDIAN_REFLECTION_SEEN,MsgSurveyAncientWarning,MsgWeyardSurveyAfterReward,MsgWeyardSurveyAfterVictory,ACTOR_PARTY_LEADER};
static int flags[4],starts,ends,warning,reflection,alcove,msg;
static int GameFlag_Get(int f){return flags[f];}
static void GameFlag_Set(int f){flags[f]=1;}
static void Event_Start(void){starts++;}static void Event_End(void){ends++;}
static void FieldMessage_Show(int m,int a){assert(m==MsgSurveyAncientWarning&&a==1);warning++;}
static void Event_SetMessageId(int m){msg=m;}
static void Event_ShowMessageAndWait(int a,int b){assert(a==ACTOR_PARTY_LEADER&&!b);reflection++;}
static void SurveyAncient_Alcove(void){assert(flags[0]);alcove++;}
'''+s+'''int main(void){for(int g=0;g<2;g++)for(int chest=0;chest<2;chest++)for(int seen=0;seen<2;seen++){
 flags[0]=seen;flags[1]=g;flags[2]=chest;flags[3]=0;starts=ends=warning=reflection=alcove=0;
 SurveyAncient_ReadWarning();SurveyAncient_ReadWarning();
 assert(starts==2&&ends==2&&alcove==2&&warning==!seen&&reflection==g);
 if(reflection)assert(msg==(chest?MsgWeyardSurveyAfterReward:MsgWeyardSurveyAfterVictory));
}return 0;}''')
    def test_heart_context(self):
        s=section('suhalla_desert.c','static void SuhallaDesert_TalkToHeart(void) {','  if (GameFlag_Get(FLAG_WEYARD_TUNNEL_SURVEY))')
        branch=s.split('if (GameFlag_Get(FLAG_WEYARD_PAIR_KALAY)) {')[1].split('} else if')[0]
        self.assertIn('if (GameFlag_Get(FLAG_WEYARD_PAIR_SURVEY)) {',branch)
        self.assertIn('Event_SetMessageId(MsgWeyardHeartSurveyPressure);\n      SuhallaDesert_HeartSays();',branch)
if __name__=='__main__':unittest.main()
