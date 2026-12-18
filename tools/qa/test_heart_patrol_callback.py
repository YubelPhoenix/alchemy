#!/usr/bin/env python3
"""Host engine-double check of the actual Suhalla callback; not native play."""
from pathlib import Path
import subprocess,tempfile,unittest
ROOT=Path(__file__).resolve().parents[2]
class HeartPatrolCallback(unittest.TestCase):
 def test_no_private_report_leak(self):
  s=(ROOT/'games/tbs/src/scene/suhalla_desert.c').read_text();a=s.index('  // The earlier mandatory decision to alert Kalay');b=s.index('\n  }',a)+4;body=s[a:b]
  pre='''#include <assert.h>
enum {FLAG_WEYARD_CAMPAIGN_PAIR_REPORT_DECIDED,FLAG_WEYARD_CAMPAIGN_PAIR_REPORT_SHARED};
enum {MsgWeyardHeartPatrolIsaac=1,MsgWeyardHeartPatrolAnswer=2,ACTOR_PARTY_LEADER=3};
static int flags[2],msg,count,heart_count;
static int GameFlag_Get(int f){return flags[f];}
static void Event_SetMessageId(int m){msg=m;}
#define SPEAKER_WINDOW_BOTTOM_BAND 0xc000
static void Event_ShowMessageThenWait(int a,int b,int c){assert(a==(ACTOR_PARTY_LEADER|0xc000) && b==0 && c==2 && msg==MsgWeyardHeartPatrolIsaac);count++;}
static void SuhallaDesert_HeartSays(int framing){assert(framing==0xc000);assert(msg==MsgWeyardHeartPatrolAnswer && count==1);heart_count++;}
'''
  test='''int main(void){for(int i=0;i<4;i++){flags[0]=i&1;flags[1]=i>>1;count=heart_count=0;callback();assert(count==(i==3));assert(heart_count==(i==3));}return 0;}'''
  with tempfile.TemporaryDirectory() as td:
   p=Path(td)/'test.c';e=Path(td)/'test';p.write_text(pre+'static void callback(void){\n'+body+'}\n'+test);subprocess.run(['cc','-std=c99','-Wall','-Werror',str(p),'-o',str(e)],check=True);subprocess.run([str(e)],check=True)
if __name__=='__main__':unittest.main()
