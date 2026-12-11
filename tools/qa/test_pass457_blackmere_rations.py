"""Exercise the post-report ration resolution without exposing names or breaking escort access."""
import re, json, subprocess
from pathlib import Path
from test_pass295_continuity import SC,section,run_c
from test_pass457_xian_aftercare import entries,validate
ROOT=Path(__file__).resolve().parents[2]
def test_tally_reconciliation():
 code=section('gaol.c','static void BlackmereYardTally(void) {','static const struct Trigger blackmereTriggers[]')+section('gaol.c','static void DepotRationFollowup(void) {','static const struct Trigger depotTriggers[]')
 ids=sorted(set(re.findall(r'(?:FLAG_\w+|Msg\w+|ACTOR_\w+)',code)))
 run_c('#include <assert.h>\n#include <string.h>\nenum{'+','.join(ids)+'''};
static int f[64],started,ended,says,escorts,fallbacks,last;
static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){f[x]=1;}
static void Event_Start(void){assert(started==ended);started++;}static void Event_End(void){ended++;}
static void DepotGaolEscort(void){assert(started==ended);escorts++;}
static void DepotArchiveReport(void){assert(started==ended);fallbacks++;}
static void BlackmereSay(int a,int m){(void)a;says++;last=m;}
'''+code+'''
int main(void){for(int compared=0;compared<2;compared++)for(int read=0;read<2;read++)for(int shared=0;shared<2;shared++)for(int y=0;y<2;y++)for(int d=0;d<2;d++)for(int done=0;done<2;done++){
 memset(f,0,sizeof(f));started=ended=says=escorts=fallbacks=last=0;
 f[FLAG_BLACKMERE_DEPOT_COMPARED]=compared; f[FLAG_GAOL_ARCHIVE_READ]=read; f[FLAG_GAOL_REPORT_SHARED]=shared; f[FLAG_BLACKMERE_YARD_TALLY]=y;f[FLAG_BLACKMERE_DISPATCH_TALLY]=d;f[FLAG_BLACKMERE_RATIONS_RECONCILED]=done;
 DepotRationFollowup();int eligible=compared&&read&&shared&&!done;
 assert(started==ended);assert(fallbacks==!eligible);assert(escorts==(eligible&&!(y&&d)));assert(f[FLAG_BLACKMERE_RATIONS_RECONCILED]==(done||(eligible&&y&&d)));assert(says==eligible*(1+(y&&d)));
 }memset(f,0,sizeof(f));started=ended=says=escorts=fallbacks=last=0;BlackmereYardTally();assert(f[FLAG_BLACKMERE_YARD_TALLY]&&says==2);BlackmereYardTally();assert(says==3&&last==MsgWeyardBlackmereYardRepeat);BlackmereDispatchTally();assert(f[FLAG_BLACKMERE_DISPATCH_TALLY]&&says==5);BlackmereDispatchTally();assert(says==6&&last==MsgWeyardBlackmereDispatchRepeat);assert(started==ended);return 0;}
''')
def test_guarded_talk_and_earned_reaction():
 s=(SC/'gaol.c').read_text();t=section('gaol.c','static const struct Trigger blackmereTriggers[]','/* The clerk will not demand names;')
 for actor,fn in [(2,'BlackmereYardTally'),(4,'BlackmereDispatchTally')]:
  guard=f'TRIGGER_TALK,ACTOR_FIRST_PLACED+{actor},IF_FLAG_SET(FLAG_GAOL_REPORT_SHARED),EVENT({fn})';fallback=f'TRIGGER_TALK,ACTOR_FIRST_PLACED+{actor},CONDITION_ALWAYS';assert t.index(guard)<t.index(fallback)
  assert all(f'EVENT({fn})' not in l for l in t.splitlines() if 'PSYNERGY_ON_ACTOR' in l)
 assert t.index('IF_FLAG_SET(FLAG_BLACKMERE_RATIONS_RECONCILED),MSGNO(MsgWeyardBlackmereElderRationReceived)')<t.index('CONDITION_ALWAYS,MSGNO(MsgWeyardBlackmereRationElder)')
 assert s.count('GameFlag_Set(FLAG_BLACKMERE_RATIONS_RECONCILED)')==1
 assert s.index('IF_FLAG_SET(FLAG_GAOL_REPORT_SHARED),EVENT(DepotRationFollowup)')<s.index('IF_FLAG_SET(FLAG_GAOL_ARCHIVE_READ),EVENT(DepotArchiveReport)')
def test_exact_baseline_replacements_and_additions():
 p='games/tbs/text/en.po';old=entries(subprocess.check_output(['git','show','09c1b067e4:'+p],cwd=ROOT,text=True));new=entries((ROOT/p).read_text());m=json.loads((ROOT/'docs/ashfall-pass457-vanilla-revisions.json').read_text());rows={r['id']:r for r in m['replacements']};adds={r['id']:r for r in m['additions']}
 for i in ('06730','06736'):
  row=rows[i];assert old[i]==(row['context'],row['original']);assert new[i]==(row['context'],row['revised'].replace('\n',r'\n'));validate(i,old[i][1],new[i][1]);assert old[i]!=new[i]
 for n in range(12749,12758):
  i=f'{n:05d}';assert i not in old and i in adds;validate(i,new[i][1],new[i][1])
