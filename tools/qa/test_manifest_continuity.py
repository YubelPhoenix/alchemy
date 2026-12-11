#!/usr/bin/env python3
"""Exercise the exact new callbacks using host engine doubles; no runtime claims."""
from pathlib import Path
import re, subprocess, tempfile, unittest
ROOT=Path(__file__).resolve().parents[2]
class ManifestContinuity(unittest.TestCase):
    def test_arrival_sarah_and_survey(self):
        scene=ROOT/'games/tbs/src/scene'
        def extract(file, begin, end):
            s=(scene/file).read_text();i=s.index(begin);return s[i:s.index(end,i)]
        dock=extract('kalay_tolbi_docks.c','  // The missing passenger was accounted','  Event_End();')
        sarah=extract('tolbi.c','static s32 Tolbi_SarahListFollowup(void) {','// Deliver the public route warning')
        survey=extract('survey_cavern.c','static void SurveyAncient_ReadWarning(void) {','/* Optional east alcove: the survey team')
        body='static void arrival(void){\n'+dock+'}\n'+sarah+survey
        header=(ROOT/'games/tbs/include/flags.h').read_text()
        defs='\n'.join(re.search(r'^#define '+name+r' 0x[0-9a-f]+\b',header,re.M).group() for name in sorted(set(re.findall(r'FLAG_\w+',body)) | {'FLAG_SURVEY_GOLEM_PENDING'}))
        msgs=sorted(set(re.findall(r'\bMsg\w+',body)))
        pre='''#include <assert.h>
#include <string.h>
typedef int s32;
enum{ACTOR_PARTY_LEADER,ACTOR_MAN_HEARING_OF_THE_SCARY_TRIP,ACTOR_TOLBI_SARAH,ANIM_SHAKE_HEAD};
static int flags[4096],msg,count,logbuf[20],depth;
static int GameFlag_Get(int f){return flags[f];}
static void GameFlag_Set(int f){flags[f]=1;}
static void GameFlag_Clear(int f){flags[f]=0;}
static void Event_SetMessageId(int m){msg=m;}
static void Event_ShowMessageAndWait(int a,int f){(void)a;(void)f;logbuf[count++]=msg;}
static void Event_Start(void){assert(!depth);depth++;}
static void Event_End(void){assert(depth==1);depth--;}
static void FieldMessage_Show(int m,int f){(void)f;logbuf[count++]=m;}
static void FieldMessage_ShowAtActor(int a,int f){(void)a;(void)f;logbuf[count++]=msg;}
static void Actor_SetAnimationAndWait(int a,int anim){(void)a;(void)anim;}
/* Round 104/111 staging (walk, face, framed speaker) is presentation; this test checks messages and flags. */
static void Actor_WalkToAndWait(int a,int x,int z){(void)a;(void)x;(void)z;}
static void Actor_FaceDirection(int a,int d,int w){(void)a;(void)d;(void)w;}
enum{FACING_WEST=2};
#define SPEAKER_WINDOW_BOTTOM_BAND 0xC000
#define SPEAKER_PORTRAIT_RIGHT 0x2000
static int Event_AskYesNoWithActorAnimation(int a,int f){(void)a;(void)f;return 1;}
#define SARAH_ISAAC_SAYS(m) (logbuf[count++]=(m))
#define SARAH_SAYS(a,m) ((void)(a),logbuf[count++]=(m))
/* Pass 328's optional alcove has its own tests; here it must run once, inside the warning's event. */
static int alcove;
static void SurveyAncient_Alcove(void){assert(depth==1);alcove++;}
'''
        tests='''int main(void){
for(int worker=0;worker<2;worker++)for(int witness=0;witness<2;witness++)for(int handed=0;handed<2;handed++){
 memset(flags,0,sizeof(flags));count=depth=0;
 flags[FLAG_WEYARD_DOCK_MANIFEST_WORKER]=worker;
 flags[FLAG_WEYARD_DOCK_MANIFEST_WITNESS]=witness;
 flags[FLAG_KALAY_DOCKS_TICKET_HANDED_OVER]=handed;
 int ready=worker&&witness&&handed;
 int before[4096];memcpy(before,flags,sizeof(flags));arrival();assert(count==2*ready&&!memcmp(before,flags,sizeof(flags)));
 if(ready)assert(logbuf[0]==MsgWeyardDockMissingArrival&&logbuf[1]==MsgWeyardDockMissingReply);
 count=0;assert(!Tolbi_SarahListFollowup()&&!count);
 flags[FLAG_WEYARD_SARAH_LIST_REQUEST]=1;flags[FLAG_WEYARD_SARAH_LIST_VERIFIED]=1;
 assert(Tolbi_SarahListFollowup()&&count==4+2*ready&&flags[FLAG_WEYARD_SARAH_LIST_CLOSED]);
 if(ready)assert(logbuf[4]==MsgWeyardSarahMissingManifest&&logbuf[5]==MsgWeyardSarahMissingDecision);
 count=0;assert(!Tolbi_SarahListFollowup()&&!count);
}
for(int beaten=0;beaten<2;beaten++)for(int reward=0;reward<2;reward++){
 memset(flags,0,sizeof(flags));count=depth=alcove=0;
 flags[FLAG_SURVEY_GOLEM_BEATEN]=beaten;flags[FLAG_SURVEY_GOLEM_CHEST]=reward;
 SurveyAncient_ReadWarning();assert(!depth&&alcove==1&&count==1+beaten&&logbuf[0]==MsgSurveyAncientWarning);
 if(beaten)assert(logbuf[1]==(reward?MsgWeyardSurveyAfterReward:MsgWeyardSurveyAfterVictory));
 assert(flags[FLAG_SURVEY_ANCIENT_WARNING_READ]&&flags[FLAG_SURVEY_GOLEM_BEATEN]==beaten&&flags[FLAG_SURVEY_GOLEM_CHEST]==reward&&!flags[FLAG_SURVEY_GOLEM_PENDING]);
 count=0;SurveyAncient_ReadWarning();assert(alcove==2&&!depth&&!count);
}return 0;}'''
        with tempfile.TemporaryDirectory() as td:
            src=Path(td)/'test.c';exe=Path(td)/'test';src.write_text(pre+defs+'\nenum{'+','.join(msgs)+'};\n'+body+tests)
            subprocess.run(['cc','-std=c99','-Wall','-Werror',str(src),'-o',str(exe)],check=True)
            subprocess.run([str(exe)],check=True)
if __name__=='__main__':unittest.main()
