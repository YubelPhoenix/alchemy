#!/usr/bin/env python3
"""Compile the actual route relay event bodies against host engine doubles."""
import pathlib, re, subprocess, tempfile, unittest
ROOT = pathlib.Path(__file__).resolve().parents[2]
class RouteRelay(unittest.TestCase):
    def test_public_private_retry_and_late_delivery(self):
        scene = ROOT / 'games/tbs/src/scene'
        def extract(name, start, end):
            s = (scene / name).read_text()
            return s[s.index(start):s.index(end, s.index(start))]
        kalay = extract('kalay.c', 'static void Kalay_RouteRelay(void)', '/// In Kalay, across the counter, the leader facing east, the item shop opens;')
        tolbi = extract('tolbi.c', 'static void Tolbi_SarahRouteRelay(void)', '/// Sarah in Tolbi, her third fight')
        late = extract('lalivero.c', '  // Late delivery remains possible', '  SARAH_SAYS(ACTOR_LALIVERO_SARAH, MsgDarkSarahLaliveroGreet);')
        body = kalay + tolbi + 'static void late(void){\n' + late + '}\n'
        names = sorted(set(re.findall(r'FLAG_\w+', body)))
        header = (ROOT / 'games/tbs/include/flags.h').read_text()
        defs = '\n'.join(re.search(r'^#define '+name+r' 0x[0-9a-f]+\b', header, re.M).group() for name in names)
        msgs = sorted(set(re.findall(r'\bMsg\w+', body)))
        pre = '''#include <assert.h>
#include <string.h>
#define ACTOR_ITEM_MERCHANT 17
#define ACTOR_PARTY_LEADER 0
#define ACTOR_TOLBI_SARAH 20
#define ACTOR_LALIVERO_SARAH 21
static int flags[4096], answer, offers, message, last, reports;
static int GameFlag_Get(int f){return flags[f];}
static void GameFlag_Set(int f){flags[f]=1;}
static void Event_SetMessageId(int m){message=m;}
static void Event_ShowMessageAndWait(int a,int f){(void)a;(void)f;last=message;}
static void Event_OpenMessage(int a,int f){(void)a;(void)f;}
static int Event_AskYesNoWithActorAnimation(int a,int f){(void)a;(void)f;offers++;return answer;}
#define SARAH_ISAAC_SAYS(m) (reports++,last=(m))
#define SARAH_SAYS(a,m) ((void)(a),last=(m))
'''
        tests = '''int main(void){
 for(int route=0;route<2;route++){
  memset(flags,0,sizeof(flags));offers=reports=0;
  flags[FLAG_WEYARD_SARAH_KALAY_NOTICE]=1;
  Kalay_RouteRelay();Tolbi_SarahRouteRelay();late();assert(!offers&&!reports);
  flags[FLAG_WEYARD_KOLIMA_ROAD_WARNING_SHARED]=1;
  flags[FLAG_DARK_SARAH_LALIVERO_FOUGHT]=1;Kalay_RouteRelay();assert(!offers);
  flags[FLAG_DARK_SARAH_LALIVERO_FOUGHT]=0;
  flags[FLAG_WEYARD_SARAH_KALAY_NOTICE]=0;Kalay_RouteRelay();assert(!offers);
  flags[FLAG_WEYARD_SARAH_KALAY_NOTICE]=1;
  answer=1;Kalay_RouteRelay();assert(offers==1&&!flags[FLAG_WEYARD_SARAH_ROUTE_RELAY_TAKEN]);
  Tolbi_SarahRouteRelay();late();assert(!reports);
  answer=0;Kalay_RouteRelay();assert(offers==2&&flags[FLAG_WEYARD_SARAH_ROUTE_RELAY_TAKEN]);
  Kalay_RouteRelay();assert(offers==2&&last==MsgWeyardSarahRouteReminder);
  flags[FLAG_WEYARD_KOLIMA_ROAD_WARNING_SHARED]=0;Tolbi_SarahRouteRelay();late();assert(!reports);
  flags[FLAG_WEYARD_KOLIMA_ROAD_WARNING_SHARED]=1;
  if(route)late();else Tolbi_SarahRouteRelay();
  assert(reports==1&&flags[FLAG_WEYARD_SARAH_ROUTE_RELAY_DELIVERED]);
  Tolbi_SarahRouteRelay();late();Kalay_RouteRelay();assert(reports==1&&offers==2&&last==MsgWeyardSarahRouteDelivered);
 }return 0;
}'''
        with tempfile.TemporaryDirectory() as td:
            src=pathlib.Path(td)/'test.c'; exe=pathlib.Path(td)/'test'
            src.write_text(pre+defs+'\nenum{'+','.join(msgs)+'};\n'+body+tests)
            subprocess.run(['cc','-std=c99','-Wall','-Werror',str(src),'-o',str(exe)],check=True)
            subprocess.run([str(exe)],check=True)
if __name__=='__main__': unittest.main()
