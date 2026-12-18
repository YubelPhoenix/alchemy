"""Exact scene-code host regression; no emulator claim."""
from pathlib import Path
import re, unittest
from test_pass295_continuity import section, run_c, SC

class Pass296(unittest.TestCase):
 def test_gate_logic(self):
  source=(SC/'gaol.c').read_text(); body=source[source.index('struct GaolStrip'):source.index('static const struct SceneEntrance')]
  body=body.replace('#include "gaol_strips.inc"',(SC/'gaol_strips.inc').read_text().split("static const struct GaolStrip sArchiveOpen")[0])
  # Call every control with both absent, either one, both present, and repeat.
  symbols=sorted(set(re.findall(r'(?:FLAG_GAOL_\w+|MsgWeyardGaol\w+)',body)))
  run_c('''#include <assert.h>
#include <string.h>
typedef int s32;
enum {SE_SWITCH=1, ACTOR_FIRST_PLACED=8};
'''+ 'enum{'+','.join(symbols)+'};\n'+'''
static int f[64], copies, starts, ends, msg, sound;
static int GameFlag_Get(int x){return f[x];}
static void GameFlag_Set(int x){f[x]=1;}
static void GameFlag_Clear(int x){f[x]=0;}
static void Event_Start(void){starts++;}
static void Event_End(void){ends++;}
static void FieldMessage_Show(int m,int a){assert(a==1);msg=m;}
static void Event_SetMessageId(int m){msg=m;}
static void Event_ShowMessageAndWait(int a,int b){assert(a==8&&!b);}
static void Event_PlaySong(int s){assert(s==SE_SWITCH);sound++;}
static void MapGrid_CopyMetatileCellsRect(int x,int y,int w,int h,int dx,int dy){assert(x==90&&y>=0&&w>0&&h==1&&dx>=0&&dx<90&&dy>=0);copies++;}
'''+body+'''
int main(void){
for(int a=0;a<2;a++)for(int b=0;b<2;b++)for(int c=0;c<2;c++){
 int eligible=a&&(b||c);
 memset(f,0,sizeof(f));copies=0;f[FLAG_GAOL_INTAKE_LEDGER]=a;f[FLAG_GAOL_INTAKE_WITNESS]=b;
 if(c){IntakeScraps();}assert(f[FLAG_GAOL_INTAKE_SCRAPS]==c&&f[FLAG_GAOL_INTAKE_WITNESS]==b);
 IntakeLever();assert(f[FLAG_GAOL_INTAKE_OPEN]==eligible);assert(copies==2*eligible);
 IntakeLever();assert(copies==2*eligible);
 memset(f,0,sizeof(f));copies=0;f[FLAG_GAOL_WARD_LEDGER]=a;f[FLAG_GAOL_WARD_WITNESS]=b;
 if(c){WardMarks();}assert(f[FLAG_GAOL_WARD_MARKS]==c&&f[FLAG_GAOL_WARD_WITNESS]==b);
 WardRelease();assert(f[FLAG_GAOL_WARD_RELEASED]==eligible);assert(copies==16*eligible);WardRelease();assert(copies==16*eligible);
 WardSelector();assert(f[FLAG_GAOL_WARD_EAST]==!eligible&&f[FLAG_GAOL_WARD_RELEASED]==eligible);WardSelector();assert(!f[FLAG_GAOL_WARD_EAST]&&f[FLAG_GAOL_WARD_RELEASED]==eligible);assert(copies==24*(1-eligible)+16*eligible);
}
memset(f,0,sizeof(f));IntakeLedger();IntakeWitness();WardLedger();WardWitness();assert(f[FLAG_GAOL_INTAKE_LEDGER]&&f[FLAG_GAOL_INTAKE_WITNESS]&&f[FLAG_GAOL_WARD_LEDGER]&&f[FLAG_GAOL_WARD_WITNESS]);memset(f,0,sizeof(f));IntakeThought();assert(f[FLAG_GAOL_INTAKE_WITNESS]&&!f[FLAG_GAOL_INTAKE_LEDGER]&&msg==MsgWeyardGaolIntakeThought);IntakeLever();assert(!f[FLAG_GAOL_INTAKE_OPEN]);IntakeLedger();IntakeLever();assert(f[FLAG_GAOL_INTAKE_OPEN]);WardThought();assert(f[FLAG_GAOL_WARD_WITNESS]&&!f[FLAG_GAOL_WARD_LEDGER]&&msg==MsgWeyardGaolWardThought);WardRelease();assert(!f[FLAG_GAOL_WARD_RELEASED]);WardLedger();WardRelease();assert(f[FLAG_GAOL_WARD_RELEASED]);WardEnd();assert(starts==ends);return 0;}
''')
 def test_environmental_examine_encoding(self):
  source=(SC/'gaol.c').read_text()
  root=SC.parent/'map'
  for room,point,msg in [('gaolintake',(5,8),'IntakeScraps'),('gaolward',(23,10),'WardMarks')]:
   # Explicit events now record the inspected evidence without inventing spoken testimony.
   self.assertIn('EXAMINE_TRIGGER(EXAMINE_SILENT),55,CONDITION_ALWAYS,EVENT('+msg+')',source)
   x,y=point; rows=(root/('map_editor_'+room)/'map.txt').read_text().splitlines()[1:129]
   self.assertEqual(rows[y].split()[x],'65:37:1')
   self.assertEqual(sum(row.split().count('65:37:1') for row in rows),1)

 def test_story_callbacks(self):
  gate=section('suhalla_gate.c','  if (GameFlag_Get(FLAG_WEYARD_CAMPAIGN_SEARCH_DECIDED)) {','  Import_ActorSetAnimation(ACTOR_IODEM, ANIM_WALK);')
  kegare=section('lalivero.c','  if (GameFlag_Get(FLAG_WEYARD_KEGARE_XIAN_RELIEF)) {','    Event_SetMessageId((GameFlag_Get(FLAG_WEYARD_KEGARE_EARLY) ||')
  symbols=sorted(set(re.findall(r'(?:FLAG_\w+|MsgWeyard\w+|ACTOR_\w+)',gate+kegare)))
  run_c('''#include <assert.h>
#include <string.h>
'''+ 'enum{'+','.join(symbols)+'};\n'+'''
static int f[64],count,msg,logbuf[8];
static int GameFlag_Get(int x){return f[x];}
static void Event_SetMessageId(int m){msg=m;}
static void Event_ShowMessageAndWait(int a,int b){(void)a;(void)b;logbuf[count++]=msg;}
static void Event_ShowMessageThenWait(int a,int b,int c){(void)c;Event_ShowMessageAndWait(a,b);}
/* Round 63 (642a638676) frames Kegare's lines; the speaker is not checked here, so it passes through. */
static int framed;
static int Lalivero_KegareSpeaker(int speaker,int f){(void)f;return speaker;}
static void gate(void){'''+gate+'''}
static void kegare(int actor){'''+kegare+'''}
int main(void){for(int a=0;a<2;a++)for(int b=0;b<2;b++){count=0;f[FLAG_WEYARD_CAMPAIGN_SEARCH_DECIDED]=a;f[FLAG_WEYARD_CAMPAIGN_SEARCH_CHECK]=b;gate();assert(count==2*a);if(a)assert(logbuf[0]==(b?MsgWeyardGateSearchCheck:MsgWeyardGateSearchUrgent)&&logbuf[1]==MsgWeyardGateSearchReply);for(int c=0;c<2;c++){count=0;f[FLAG_WEYARD_KEGARE_XIAN_RELIEF]=a;f[FLAG_WEYARD_XIAN_MANIFEST_DECIDED]=b;f[FLAG_WEYARD_XIAN_MANIFEST_ANONYMOUS]=c;kegare(99);assert(count==2*a);if(a)assert(logbuf[0]==(!b?MsgWeyardKegareManifestUnrecorded:c?MsgWeyardKegareManifestMia:MsgWeyardKegareManifestNamed)&&logbuf[1]==(b?MsgWeyardKegareManifestAnswer:MsgWeyardKegareManifestUnrecordedAnswer));}}return 0;}
''')
