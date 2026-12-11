"""Pass 350 exact-source branch coverage (host, not native gameplay)."""
import re, unittest
from test_pass295_continuity import ROOT, SC, section, run_c

class Pass350(unittest.TestCase):
 def test_sarah_evidence_orders(self):
  s=section('kalay.c','static void Kalay_TalkToSarah(void) {','  // This action is independent')
  code=s[s.index('  if (GameFlag_Get(FLAG_WEYARD_LAMAKAN_SURVEY_RECORDED)'):]
  symbols=sorted(set(re.findall(r'(?:FLAG_\w+|Msg\w+|ACTOR_PARTY_LEADER)',code)))
  SPEAKER=chr(10).join(re.findall(r'^#define SPEAKER_\w+ [^\n/]*',(ROOT/'games/tbs/include/event_layer.h').read_text(),re.M))+'\n#define SARAH_SCENE_SPEAKER_FLAGS (SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_RIGHT)\n'  # Rounds 104/111: Kalay, Lalivero and Tolbi frame Sarah's exchanges
  run_c('''#include <assert.h>
#include <string.h>
'''+SPEAKER+ 'enum{'+','.join(symbols)+',SYMBOL_COUNT};\n'+'''
static int f[SYMBOL_COUNT],msg,n,logbuf[16];
static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){f[x]=1;}
static void Event_SetMessageId(int m){msg=m;}
static void Event_ShowMessageThenWait(int a,int v,int t){assert(a==(ACTOR_PARTY_LEADER|SARAH_SCENE_SPEAKER_FLAGS)&&!v&&t==2);logbuf[n++]=msg;}
static void Kalay_SarahSays(void){logbuf[n++]=msg;}
static void talk(void){'''+code+'''}
int main(void){for(int initial=0;initial<2;initial++)for(int earlier=0;earlier<2;earlier++){
 memset(f,0,sizeof(f));n=0;f[FLAG_WEYARD_LAMAKAN_SURVEY_RECORDED]=1;
 f[FLAG_LAMAKAN_UPPER_TRACE_RECORDED]=initial;f[FLAG_WEYARD_SARAH_TRACKS_SHARED]=earlier;
 talk();assert(n==2*(1-earlier)+2*initial);assert(f[FLAG_WEYARD_SARAH_TRACKS_SHARED]);assert(f[FLAG_WEYARD_SARAH_UPPER_TRACE_SHARED]==initial);
 if(initial){assert(logbuf[n-2]==MsgWeyardSarahUpperTrace);assert(logbuf[n-1]==MsgWeyardSarahUpperTraceReply);}
 f[FLAG_LAMAKAN_UPPER_TRACE_RECORDED]=1;n=0;talk();assert(n==2*(1-initial));assert(f[FLAG_WEYARD_SARAH_UPPER_TRACE_SHARED]);n=0;talk();assert(!n);
 }memset(f,0,sizeof(f));n=0;f[FLAG_LAMAKAN_UPPER_TRACE_RECORDED]=1;talk();assert(!n);return 0;}
''')
 def test_mercury_restores_pipe_flags(self):
  code=section('mercury_lighthouse.c','static void MercuryLighthouse_ExitWhenChannelsOpen(void) {','/// MercuryLighthouseLower, pushing')
  self.assertLess(code.index('if (GameFlag_Get(FLAG_MERCURY_LIGHTHOUSE_CHANNELS_OPEN)) return;'),code.index('GameFlag_Set(FLAG_MERCURY_LIGHTHOUSE_CHANNELS_OPEN)'))
  s=section('mercury_lighthouse.c','      if (GameFlag_Get(FLAG_MERCURY_LIGHTHOUSE_CHANNELS_OPEN)) {','      } else if (!GameFlag_Get(FLAG_KEEP_PARTY_POSITION))')
  for i in range(1,4):self.assertIn(f'GameFlag_Set(FLAG_PIPE_{i}_JOINED);',s)
 def test_gallery_visual_changes_preserve_collision(self):
  import subprocess
  path='games/tbs/src/map/map_editor_ossuarygallery/map.txt'
  old=subprocess.check_output(['git','show','ca9490f4fe:'+path],cwd=ROOT,text=True).splitlines()
  # This is the visual-only Pass 350 contract, not a prohibition on
  # intentional later architecture changes. Current chamber walls and
  # openings are checked by test_pass351_ossuary_structure.
  new=subprocess.check_output(["git","show","6fac9c2219:"+path],cwd=ROOT,text=True).splitlines();self.assertEqual(old[0],new[0]);self.assertEqual(len(old),len(new));n=0
  for a,b in zip(old[1:],new[1:]):
   x,y=a.split(),b.split();self.assertEqual(len(x),len(y))
   for c,d in zip(x,y):
    self.assertEqual(c.split(':')[1:],d.split(':')[1:])
    n+=c!=d
  self.assertGreater(n,0)
if __name__=='__main__':unittest.main()
