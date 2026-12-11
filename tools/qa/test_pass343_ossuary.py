"""Host acceptance for the isolated Ossuary's optional memorial investigation."""
import re,sys,unittest
from test_pass295_continuity import section,run_c,ROOT,SC
sys.path.insert(0,str(ROOT/'tools/qa/map_graphics'))
import viewer

class OssuaryMemorial(unittest.TestCase):
 def test_evidence_and_reward(self):
  code=section('gaol.c','static void OssuaryWest(void)','/* The lower tombs retain two different family marks.')
  symbols=sorted(set(re.findall(r'(?:FLAG_OSSUARY_\w+|MsgWeyardOssuary\w+)',code)))
  run_c('''#include <assert.h>
#include <string.h>
enum{ITEM_WATER_OF_LIFE,ACTOR_PARTY_LEADER};
'''+ 'enum{'+','.join(symbols)+'};\n'+'''
static int f[32],starts,ends,full,adds,attempts,msg,choice,asked;
static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){f[x]=1;}
static void Event_Start(void){starts++;}static void Event_End(void){ends++;}
static void FieldMessage_Show(int m,int a){assert(a==1);msg=m;}
static void Event_SetMessageId(int m){assert(m==MsgWeyardOssuaryChoice);}
static void Event_OpenMessage(int a,int v){assert(a==ACTOR_PARTY_LEADER&&!v);}
static int Event_AskYesNoWithActorAnimation(int a,int v){assert(a==ACTOR_PARTY_LEADER&&!v);asked++;return choice;}
static void Read(int flag,int m){Event_Start();FieldMessage_Show(m,1);GameFlag_Set(flag);Event_End();}
static int PartyInventory_Add(int i){assert(i==ITEM_WATER_OF_LIFE);attempts++;if(full)return -1;adds++;return 0;}
'''+code+'''
int main(void){for(int west=0;west<2;west++)for(int east=0;east<2;east++)for(int order=0;order<2;order++){
 memset(f,0,sizeof(f));adds=attempts=asked=0;full=1;choice=1;
 if(order){if(east)OssuaryEast();if(west)OssuaryWest();}else{if(west)OssuaryWest();if(east)OssuaryEast();}
 OssuaryMemorial();assert(!adds&&!f[FLAG_OSSUARY_OFFERING_TAKEN]&&!attempts);
 assert(msg==(west&&east?MsgWeyardOssuaryLeave:MsgWeyardOssuaryNeed));
 choice=0;OssuaryMemorial();assert(!adds&&!f[FLAG_OSSUARY_OFFERING_TAKEN]);assert(attempts==west*east);
 assert(msg==(west&&east?MsgWeyardOssuaryFull:MsgWeyardOssuaryNeed));full=0;
 OssuaryMemorial();OssuaryMemorial();assert(adds==west*east&&f[FLAG_OSSUARY_OFFERING_TAKEN]==west*east);
 assert(attempts==2*west*east);assert(asked==3*west*east);assert(msg==(west&&east?MsgWeyardOssuaryRepeat:MsgWeyardOssuaryNeed));assert(starts==ends);
 }return 0;}
''')
 def test_native_interaction_locations(self):
  p=viewer.Project(ROOT)
  for idx,points in [(220,[(5,5,50),(21,5,51)]),(221,[(11,16,52)])]:
   d=p.load(idx)
   for x,y,b in points:
    self.assertEqual(d['cells'][128*y+x][1:],(b,0))
    self.assertEqual(d['cells'][128*(y+1)+x if idx==220 else 128*y+x+1][1:],(0,0))
   # All old exits stay in place, no additional exit condition.
  src=(SC/'gaol.c').read_text()
  for marker,handler in [(50,'OssuaryWest'),(51,'OssuaryEast'),(52,'OssuaryMemorial')]:
   self.assertIn(f'EXAMINE_TRIGGER(EXAMINE_SILENT),{marker},CONDITION_ALWAYS,EVENT({handler})',src)
if __name__=='__main__':unittest.main()
