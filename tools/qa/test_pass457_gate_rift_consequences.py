"""Source-level evidence for the Suhalla guard reactions and Rift trace recall."""
import json, re, unittest
from pathlib import Path
from test_pass295_continuity import section, run_c, SC
ROOT=Path(__file__).resolve().parents[2]
class GateRiftConsequences(unittest.TestCase):
 def test_gate_priority_preserves_original_pre_attack_and_aid(self):
  table=section('suhalla_gate.c','struct Trigger gSuhallaGateTriggersOther[] = {','struct Trigger gSuhallaGateDewTriggers[] = {')
  for actor,expected in [('ACTOR_WEST_GUARD',['MsgSuhallaObeyBabiOrders','MsgWeyardGateWarningWestThought','MsgSuhallaAshamedBeforeIodem']),('ACTOR_EAST_GUARD',['MsgSuhallaSeeColossoNextYear','MsgWeyardGateDressingsEastThought','MsgWeyardGateHerbThought','MsgWeyardGatePlyThought','MsgWeyardGateUnassistedThought'])]:
   actual=[re.search(r'MSGNO\((\w+)\)',l).group(1) for l in table.splitlines() if 'PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), '+actor+',' in l]
   self.assertEqual(actual,expected)
  self.assertIn('ACTOR_WEST_GUARD, IF_FLAG_SET(FLAG_WEYARD_ASH_WARNING_DELIVERED), MSGNO(MsgWeyardGateWarningWestThought)',table)
 def test_rift_compiled_callback_all_flag_combinations(self):
  code=section('umbral_rift.c','static void UmbralRift_ReadTrace(s32 revealed,','static void UmbralRift_ReadWestTrace(void)')
  ids=sorted(set(re.findall(r'Msg\w+',code)))
  run_c('#include <assert.h>\ntypedef int s32;\nenum{'+','.join(ids)+''',ReadLocal,RevealLocal,ReadOther,LocalMessage};
static int f[32],out[2],n,start,end;
static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){f[x]=1;}
static void FieldMessage_Show(int m,int mode){assert(mode==1&&n<2);out[n++]=m;}
static void Event_Start(void){start++;}static void Event_End(void){end++;}
'''+code+'''
int main(void){for(int read=0;read<2;read++)for(int reveal=0;reveal<2;reveal++)for(int other=0;other<2;other++){
f[ReadLocal]=read;f[RevealLocal]=reveal;f[ReadOther]=other;n=start=end=0;
UmbralRift_ReadTrace(RevealLocal,ReadLocal,ReadOther,LocalMessage);
assert(start==1&&end==1&&f[ReadOther]==other&&f[RevealLocal]==reveal);
if(read){assert(n==1&&out[0]==(other?MsgRiftTraceCompleteRecall:MsgRiftTraceRepeat));}
else if(!reveal){assert(n==1&&out[0]==MsgRiftTraceHint&&!f[ReadLocal]);}
else {assert(n==1+other&&out[0]==LocalMessage&&f[ReadLocal]);if(other)assert(out[1]==MsgRiftTraceCompare);}
}return 0;}
''')
 def test_rift_exits_unconditional(self):
  table=section('umbral_rift.c','static struct Trigger sUmbralCrossboneTriggers[] = {','#define UMBRAL_IN_CROSSBONE()')
  for d in ['FOUNTAIN','MAZE']:self.assertIn('UMBRAL_CROSSBONE_TO_'+d+', CONDITION_ALWAYS',table)
 def test_manifest(self):
  m=json.loads((ROOT/'docs/ashfall-pass457-vanilla-revisions.json').read_text());self.assertGreaterEqual(len(m['replacements']),23);self.assertGreaterEqual(len(m['additions']),23);self.assertIn('04522',{x['id'] for x in m['replacements']});self.assertIn('12703',{x['id'] for x in m['additions']})
  for typ in ['replacements','additions']:self.assertEqual(len({x['id'] for x in m[typ]}),len(m[typ]))
if __name__=='__main__':unittest.main()
