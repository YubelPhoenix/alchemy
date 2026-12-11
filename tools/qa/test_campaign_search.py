#!/usr/bin/env python3
"""Exercise actual campaign insertions with host doubles, not an emulator."""
import pathlib, re, subprocess, tempfile, unittest
ROOT=pathlib.Path(__file__).resolve().parents[2]
class SearchPolicy(unittest.TestCase):
    def test_choice_and_landfall(self):
        scene=ROOT/'games/tbs/src/scene'
        def extract(name, first, last):
            s=(scene/name).read_text(); i=s.index(first); return s[i:s.index(last,i)]
        palace=extract('hammet_palace.c','  // The revelation changes','  Actor_SetSpeed(ACTOR_FIRST_SOLDIER,')
        # Test the search-policy block only; trace and decoy handlers have their own extracted-C tests.
        dock=extract('kalay_tolbi_docks.c','  // At landfall, apply','  KalayTolbiDocks_AshLandfallDecoy();')
        body='static void palace(void){\n'+palace+'}\nstatic void dock(void){\n'+dock+'}\n'
        header=(ROOT/'games/tbs/include/flags.h').read_text()
        defs='\n'.join(re.search(r'^#define '+name+r' 0x[0-9a-f]+\b',header,re.M).group() for name in sorted(set(re.findall(r'FLAG_\w+',body))))
        msgs=sorted(set(re.findall(r'\bMsg\w+',body)))
        pre='''#include <assert.h>
#include <string.h>
enum{ACTOR_PARTY_LEADER,ACTOR_MIA,ACTOR_GARET,ACTOR_IVAN,ACTOR_MAN_HEARING_OF_THE_SCARY_TRIP};
static int flags[4096], answer, offers, message, logbuf[32], count;
static int GameFlag_Get(int f){return flags[f];}
static void GameFlag_Set(int f){flags[f]=1;}
static void GameFlag_Clear(int f){flags[f]=0;}
static void Event_SetMessageId(int m){message=m;}
static void FieldEvent_ShowMessageThenWait(int a,int f,int w){(void)a;(void)f;(void)w;logbuf[count++]=message;}
static void Event_ShowMessageAndWait(int a,int f){(void)a;(void)f;logbuf[count++]=message;}
static void Event_OpenMessage(int a,int f){(void)a;(void)f;logbuf[count++]=message;}
static int Event_AskYesNoWithActorAnimation(int a,int f){(void)a;(void)f;offers++;return answer;}
'''
        tests='''int main(void){
for(int route=0;route<2;route++)for(int kegare=0;kegare<2;kegare++)for(int sarah=0;sarah<2;sarah++){
 memset(flags,0,sizeof(flags));count=offers=0;answer=route;
 palace();dock();assert(!count&&!offers);
 flags[FLAG_DARK_FINALE_DONE]=1;flags[FLAG_WEYARD_KEGARE_EARLY]=kegare;flags[FLAG_WEYARD_SARAH_KALAY_NOTICE]=sarah;
 flags[FLAG_WEYARD_CAMPAIGN_SEARCH_CHECK]=route;
 palace();assert(offers==1&&count==4+kegare);
 assert(flags[FLAG_WEYARD_CAMPAIGN_SEARCH_DECIDED]&&flags[FLAG_WEYARD_CAMPAIGN_SEARCH_CHECK]==!route);
 assert(logbuf[0]==MsgWeyardCampaignSearchMia);
 if(kegare)assert(logbuf[1]==MsgWeyardCampaignSearchKegare);
 assert(logbuf[2+kegare]==MsgWeyardCampaignSearchChoice);
 assert(logbuf[3+kegare]==(route?MsgWeyardCampaignSearchUrgent:MsgWeyardCampaignSearchCheck));
 palace();assert(offers==1&&count==4+kegare);
 int before[4096];memcpy(before,flags,sizeof(flags));count=0;dock();assert(count==4+2*sarah);
 assert(logbuf[2]==(route?MsgWeyardCampaignDockUrgent:MsgWeyardCampaignDockCheck));
 if(sarah)assert(logbuf[4]==MsgWeyardCampaignDockSarah&&logbuf[5]==MsgWeyardCampaignDockSarahReply);
 assert(!memcmp(before,flags,sizeof(flags)));
}return 0;}'''
        with tempfile.TemporaryDirectory() as td:
            src=pathlib.Path(td)/'test.c';exe=pathlib.Path(td)/'test'
            src.write_text(pre+defs+'\nenum{'+','.join(msgs)+'};\n'+body+tests)
            subprocess.run(['cc','-std=c99','-Wall','-Werror',str(src),'-o',str(exe)],check=True)
            subprocess.run([str(exe)],check=True)
if __name__=='__main__':unittest.main()
