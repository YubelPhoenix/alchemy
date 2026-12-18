"""Pass 366 native map geometry and independent Mogall report contracts (host)."""
import re, unittest
from test_pass295_continuity import ROOT,SC,section,run_c
from round_source_scope import function
from test_pass358_mournhollow import reachable,adjacent,viewer

class Pass366(unittest.TestCase):
 def test_homes(self):
  p=viewer.Project(ROOT); ext=p.load(230); outside=reachable(ext,(17,29)); code=(SC/'gaol.c').read_text(); scenes=(ROOT/'games/tbs/src/field/scenes.s').read_text()
  for i,name,door,(x,y),npc in [(234,'ParishReaderHome',3,(7,10),(8,8)),(235,'ParishShelter',4,(27,11),(7,6))]:
   self.assertEqual(ext['cells'][y*128+x][1],door)
   self.assertIn((x,y+1),outside); self.assertTrue(adjacent((x,y),outside))
   d=p.load(i); inside=reachable(d,(9,12)); self.assertTrue(adjacent(npc,inside)); self.assertEqual(d['cells'][npc[1]*128+npc[0]][1],0)
   self.assertTrue(any(c[1]==1 and adjacent((k%128,k//128),inside) for k,c in enumerate(d['cells'])))
   self.assertIn(f'SCENE_EXIT({door},{name},1)',code); self.assertIn(f'SCENE_EXITS({name}),SCENE_EXIT(1,ForsakenParish,{door})',code)
   self.assertIn(f'scene {name}, 0x468, 0x4a, 2, 0x{i:x}',scenes)
   self.assertIn(f'MsgWeyard{name}Mind',code); self.assertFalse(p.render(i)[1]);self.assertFalse(d['issues'])
 def test_independent_sarah_report(self):
  a=section('kalay.c','  if (GameFlag_Get(FLAG_WEYARD_MOGALL_RECORD_READ) &&','  if (GameFlag_Get(FLAG_MOURNHOLLOW_CLERK_COMPARED) &&')
  b=section('lalivero.c','  if (GameFlag_Get(FLAG_WEYARD_MOGALL_RECORD_READ) &&','  if (GameFlag_Get(FLAG_MOURNHOLLOW_CLERK_COMPARED) &&')
  c=function((SC/'tolbi.c').read_text(),'Tolbi_SarahMogallReports');c=c[c.index('{')+1:c.rfind('}')]
  SPEAKER=chr(10).join(re.findall(r'^#define SPEAKER_\w+ [^\n/]*',(ROOT/'games/tbs/include/event_layer.h').read_text(),re.M))+'\n#define SARAH_SCENE_SPEAKER_FLAGS (SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_RIGHT)\n'  # Rounds 104/111: Kalay, Lalivero and Tolbi frame Sarah's exchanges
  run_c('''#include <assert.h>
'''+SPEAKER+'''  enum{FLAG_WEYARD_MOGALL_RECORD_READ,FLAG_WEYARD_SARAH_MOGALL_SHARED,FLAG_WEYARD_MOGALL_RESCUE_DONE,FLAG_WEYARD_MOGALL_ESCORT_DONE,FLAG_WEYARD_SARAH_ESCORT_SHARED,FLAG_WEYARD_SARAH_RESCUE_SHARED,ACTOR_PARTY_LEADER,ACTOR_LALIVERO_SARAH,ACTOR_TOLBI_SARAH,MsgWeyardMogallRecordSarahIsaac,MsgWeyardMogallRecordSarahReply,MsgWeyardMogallRescueSarahIsaac,MsgWeyardMogallRescueSarahReply,MsgSarahEscortIsaac,MsgSarahEscortReply,MsgSarahEscortLateReply};
  static int f[6],messages,msg;
  static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){assert(x==FLAG_WEYARD_SARAH_MOGALL_SHARED||x==FLAG_WEYARD_SARAH_ESCORT_SHARED||x==FLAG_WEYARD_SARAH_RESCUE_SHARED);f[x]=1;}
  static void Event_SetMessageId(int m){msg=m;}
  static void Event_ShowMessageThenWait(int a,int v,int w){assert(a==(ACTOR_PARTY_LEADER|SARAH_SCENE_SPEAKER_FLAGS)&&!v&&w==2&&(msg==MsgWeyardMogallRecordSarahIsaac||msg==MsgWeyardMogallRescueSarahIsaac||msg==MsgSarahEscortIsaac));messages++;}
  static void Kalay_SarahSays(void){assert((msg==MsgWeyardMogallRecordSarahReply||msg==MsgWeyardMogallRescueSarahReply||msg==MsgSarahEscortReply));messages++;}
  #define SARAH_ISAAC_SAYS(m) do{assert(m==MsgWeyardMogallRecordSarahIsaac||m==MsgWeyardMogallRescueSarahIsaac||m==MsgSarahEscortIsaac);messages++;}while(0)
  #define SARAH_SAYS(a,m) do{assert((a==ACTOR_LALIVERO_SARAH||a==ACTOR_TOLBI_SARAH)&&(m==MsgWeyardMogallRecordSarahReply||m==MsgWeyardMogallRescueSarahReply||m==MsgSarahEscortLateReply));messages++;}while(0)
  static void kalay(void){'''+a+'}\nstatic void lalivero(void){'+b+'}\nstatic void tolbi(void){'+c+'''}
  int main(void){void(*routes[])(void)={kalay,lalivero,tolbi};for(int first=0;first<3;first++)for(int read=0;read<2;read++)for(int shared=0;shared<2;shared++)for(int rescue=0;rescue<2;rescue++)for(int escort=0;escort<2;escort++)for(int escort_shared=0;escort_shared<2;escort_shared++)for(int rescue_shared=0;rescue_shared<2;rescue_shared++){
  f[0]=read;f[1]=shared;f[2]=rescue;f[3]=escort;f[4]=escort_shared;f[5]=rescue_shared;messages=0;routes[first]();assert(f[4]==(escort||escort_shared));assert(messages==2*(read&&!shared)+2*(read&&rescue&&!rescue_shared)+2*(escort&&!escort_shared));routes[(first+1)%3]();routes[(first+2)%3]();assert(messages==2*(read&&!shared)+2*(read&&rescue&&!rescue_shared)+2*(escort&&!escort_shared));assert(f[1]==(shared||read));assert(f[0]==read);assert(f[3]==escort);assert(f[4]==(escort||escort_shared));assert(f[5]==(rescue_shared||(read&&rescue)));if(read&&!rescue&&!rescue_shared){int old=messages;f[2]=1;routes[(first+1)%3]();assert(messages==old+2&&f[5]);routes[first]();assert(messages==old+2);}}return 0;}
  ''')
if __name__=='__main__':unittest.main()
