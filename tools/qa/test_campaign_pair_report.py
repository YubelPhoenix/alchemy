#!/usr/bin/env python3
"""Exercise the actual mandatory scene insertions with host engine doubles.
Not an emulator test: guards, animation, route progression need native QA.
"""
import pathlib, re, subprocess, tempfile, unittest
ROOT = pathlib.Path(__file__).resolve().parents[2]

class CampaignReport(unittest.TestCase):
    def test_choice_and_report(self):
        scene = ROOT / 'games/tbs/src/scene'
        def extract(file, start, end):
            s = (scene / file).read_text()
            a = s.index(start)
            return s[a:s.index(end, a)]
        hydros = extract('altin_peak.c', '  // Mandatory aftermath:', '  // Return the companions')
        palace = extract('hammet_palace.c', '  // Carry Altin\'s decision', '  // The revelation changes how')
        body = 'static void aftermath(void){\n'+hydros+'}\nstatic void report(void){\n'+palace+'}\n'
        flags = sorted(set(re.findall(r'FLAG_\w+', body)))
        header = (ROOT / 'games/tbs/include/flags.h').read_text()
        defs = '\n'.join(re.search(r'^#define '+name+r' 0x[0-9a-f]+\b', header, re.M).group() for name in flags)
        msgs = sorted(set(re.findall(r'\bMsg\w+', body)))
        pre = '''#include <assert.h>
#include <string.h>
enum {ACTOR_PARTY_LEADER,ACTOR_IVAN,ACTOR_GARET,ACTOR_MIA,ACTOR_LAYANA,ACTOR_FIRST_SOLDIER,FACING_NORTH};
static int flags[4096], answer, offers, message, logbuf[32], count;
static int GameFlag_Get(int f){return flags[f];}
static void GameFlag_Set(int f){flags[f]=1;}
static void GameFlag_Clear(int f){flags[f]=0;}
static void Event_SetMessageId(int m){message=m;}
static void FieldEvent_ShowMessageThenWait(int a,int f,int w){(void)a;(void)f;(void)w;logbuf[count++]=message;}
static void Event_OpenMessage(int a,int f){(void)a;(void)f;logbuf[count++]=message;}
static int Event_AskYesNoWithActorAnimation(int a,int f){(void)a;(void)f;offers++;return answer;}
static void Actor_FaceActor(int a,int b,int w){(void)a;(void)b;(void)w;}
static void Actor_FaceDirection(int a,int b,int w){(void)a;(void)b;(void)w;}
'''
        tests = '''int main(void){
 for(int route=0;route<2;route++){
  memset(flags,0,sizeof(flags));count=offers=0;answer=route;
  aftermath();report();assert(!count&&!offers);
  flags[FLAG_WEYARD_PAIR_EARLY]=1;
  // Deliberately stale bit: private must clear it, shared must set it.
  flags[FLAG_WEYARD_CAMPAIGN_PAIR_REPORT_SHARED]=route;
  aftermath();assert(offers==1&&count==5);
  assert(flags[FLAG_WEYARD_CAMPAIGN_PAIR_REPORT_DECIDED]);
  assert(flags[FLAG_WEYARD_CAMPAIGN_PAIR_REPORT_SHARED]==!route);
  assert(logbuf[3]==MsgWeyardCampaignHydrosChoice);
  assert(logbuf[4]==(route?MsgWeyardCampaignHydrosPrivate:MsgWeyardCampaignHydrosShare));
  aftermath();assert(offers==1&&count==5);
  report();assert(count==(route?6:8));
  assert(logbuf[5]==(route?MsgWeyardCampaignLayanaPrivate:MsgWeyardCampaignLayanaIvan));
  if(!route){assert(logbuf[6]==MsgWeyardCampaignLayanaOrder&&logbuf[7]==MsgWeyardCampaignLayanaGuard);}
 }return 0;
}'''
        with tempfile.TemporaryDirectory() as td:
            src=pathlib.Path(td)/'test.c'; exe=pathlib.Path(td)/'test'
            src.write_text(pre+defs+'\nenum{'+','.join(msgs)+'};\n'+body+tests)
            subprocess.run(['cc','-std=c99','-Wall','-Werror',str(src),'-o',str(exe)],check=True)
            subprocess.run([str(exe)],check=True)

if __name__=='__main__': unittest.main()
