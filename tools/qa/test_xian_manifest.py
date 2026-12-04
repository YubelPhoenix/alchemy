#!/usr/bin/env python3
"""Host engine-double regression of the actual Xian manifest function.
Tests decision gating and replay; not native rendering or controller QA.
"""
import pathlib, re, subprocess, tempfile, unittest
ROOT = pathlib.Path(__file__).resolve().parents[2]
class ManifestDecision(unittest.TestCase):
    def test_decision_and_replay(self):
        source = (ROOT / 'games/tbs/src/scene/xian.c').read_text()
        body = source[source.index('static void Xian_ReliefManifest(void)'):source.index('// Preserve the original orchard woman')]
        header = (ROOT / 'games/tbs/include/flags.h').read_text()
        names = ['FLAG_WEYARD_XIAN_MANIFEST_DECIDED','FLAG_WEYARD_XIAN_MANIFEST_ANONYMOUS','FLAG_HYDROS_STATUES_DEFEATED','FLAG_XIAN_HEARD_HSU_TRAPPED']
        defs = '\n'.join(re.search(r'^#define '+name+r' 0x[0-9a-f]+$',header,re.M).group() for name in names)
        msgs=sorted(set(re.findall(r'\bMsg\w+',body)))
        pre='''#include <assert.h>
#include <string.h>
typedef int s32;
#define ACTOR_WOMAN_IN_THE_MULBERRY_ORCHARD 16
#define ACTOR_PARTY_LEADER 0
static int flags[4096], answer, offers, message, last;
static int GameFlag_Get(int f){return flags[f];}
static void GameFlag_Set(int f){flags[f]=1;}
static void Event_SetMessageId(int m){message=m;}
static void Event_ShowMessageAndWait(int a,int f){(void)a;(void)f;last=message;}
static void Event_OpenMessage(int a,int f){(void)a;(void)f;}
static int Event_AskYesNoWithActorAnimation(int a,int f){(void)a;(void)f;offers++;return answer;}
'''
        tests='''int main(void){
 for(int branch=0;branch<2;branch++){
  memset(flags,0,sizeof(flags));offers=0;answer=branch;
  flags[FLAG_HYDROS_STATUES_DEFEATED]=1;Xian_ReliefManifest();assert(!offers);
  flags[FLAG_HYDROS_STATUES_DEFEATED]=0;flags[FLAG_XIAN_HEARD_HSU_TRAPPED]=1;Xian_ReliefManifest();assert(!offers);
  flags[FLAG_XIAN_HEARD_HSU_TRAPPED]=0;Xian_ReliefManifest();
  assert(offers==1 && flags[FLAG_WEYARD_XIAN_MANIFEST_DECIDED]);
  assert(flags[FLAG_WEYARD_XIAN_MANIFEST_ANONYMOUS]==!branch);
  assert(last==(branch?MsgWeyardXianManifestWitness:MsgWeyardXianManifestAnonymous));
  answer=!branch;flags[FLAG_HYDROS_STATUES_DEFEATED]=1;Xian_ReliefManifest();assert(offers==1);
  assert(last==(branch?MsgWeyardXianManifestWitnessRepeat:MsgWeyardXianManifestAnonymousRepeat));
  assert(flags[FLAG_WEYARD_XIAN_MANIFEST_ANONYMOUS]==!branch);
 }return 0;
}'''
        with tempfile.TemporaryDirectory() as td:
            src=pathlib.Path(td)/'test.c';exe=pathlib.Path(td)/'test'
            src.write_text(pre+'\n'+defs+'\nenum{'+','.join(msgs)+'};\n'+body+tests)
            subprocess.run(['cc','-std=c99','-Wall','-Werror',str(src),'-o',str(exe)],check=True)
            subprocess.run([str(exe)],check=True)
if __name__=='__main__':unittest.main()
