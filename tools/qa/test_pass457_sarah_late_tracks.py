"""Late Lamakan clues: actual scene code, cross-town delivery and honest final disposition."""
import re
from test_pass295_continuity import ROOT, run_c, section


def test_cross_town_evidence_and_no_invented_interviews():
    tolbi = section('tolbi.c', 'static void Tolbi_SarahTracks(void)', '/// Sarah in Tolbi, her third fight')
    lal = section('lalivero.c', 'static void Lalivero_SarahLamakanReports(void)', 'static void Lalivero_TalkToSarah(void)')
    follow = section('lalivero.c', '  if (GameFlag_Get(FLAG_WEYARD_SARAH_UPPER_TRACE_SHARED) &&', '  if (GameFlag_Get(FLAG_WEYARD_MOGALL_RECORD_READ) &&')
    code=tolbi+lal+follow
    flags=sorted(set(re.findall(r'FLAG_\w+',code))); msgs=sorted(set(re.findall(r'Msg\w+',code)))
    run_c('''#include <assert.h>
#include <string.h>
enum{'''+','.join(flags)+''',FLAG_COUNT};
enum{'''+','.join(msgs)+''',MSG_COUNT};
enum{ACTOR_TOLBI_SARAH,ACTOR_LALIVERO_SARAH};
static int f[FLAG_COUNT],seen[MSG_COUNT];
static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){f[x]=1;}
#define SARAH_ISAAC_SAYS(m) (seen[m]++)
#define SARAH_SAYS(a,m) (assert((a)==ACTOR_TOLBI_SARAH||(a)==ACTOR_LALIVERO_SARAH),seen[m]++)
'''+tolbi+lal+'''static void tolbi(void){Tolbi_SarahTracks();Tolbi_SarahUpperTrace();}
static void lalivero(void){Lalivero_SarahLamakanReports();'''+follow+'''}
int main(void){
for(int order=0;order<2;order++)for(int s=0;s<2;s++)for(int u=0;u<2;u++)for(int t=0;t<2;t++)for(int h=0;h<2;h++)for(int p=0;p<2;p++){
 memset(f,0,sizeof(f));memset(seen,0,sizeof(seen));
 f[FLAG_WEYARD_LAMAKAN_SURVEY_RECORDED]=s; f[FLAG_LAMAKAN_UPPER_TRACE_RECORDED]=u;
 f[FLAG_WEYARD_SARAH_TRACKS_SHARED]=t;f[FLAG_WEYARD_SARAH_UPPER_TRACE_SHARED]=h;f[FLAG_WEYARD_SARAH_UPPER_TRACE_FOLLOWUP]=p;
 if(order){lalivero();tolbi();}else{tolbi();lalivero();}tolbi();lalivero();
 int tracks=s&&!t,upper=s&&u&&!h,followup=!p&&(h||(!order&&upper));
 assert(seen[MsgWeyardSarahTracksIsaac]==tracks&&seen[MsgWeyardSarahTracksLateReply]==tracks);
 assert(seen[MsgWeyardSarahUpperTrace]==upper);
 assert(seen[MsgWeyardSarahUpperTraceReply]==(upper&&!order));
 assert(seen[MsgWeyardSarahStrapLateReply]==(upper&&order));
 assert(seen[MsgWeyardSarahStrapFollowup]==followup);
 assert(f[FLAG_WEYARD_SARAH_TRACKS_SHARED]==(t||s));
 assert(f[FLAG_WEYARD_SARAH_UPPER_TRACE_SHARED]==(h||(s&&u)));
 assert(f[FLAG_WEYARD_SARAH_UPPER_TRACE_FOLLOWUP]==(p||h||(s&&u)));
}
memset(f,0,sizeof(f));memset(seen,0,sizeof(seen));f[FLAG_WEYARD_LAMAKAN_SURVEY_RECORDED]=1;
tolbi();assert(!f[FLAG_WEYARD_SARAH_UPPER_TRACE_SHARED]);f[FLAG_LAMAKAN_UPPER_TRACE_RECORDED]=1;lalivero();lalivero();
assert(seen[MsgWeyardSarahTracksIsaac]==1&&seen[MsgWeyardSarahStrapLateReply]==1&&!seen[MsgWeyardSarahStrapFollowup]);return 0;}
''')


def test_hooks_precede_optional_choices():
    tolbi=section('tolbi.c','static void Tolbi_TalkToSarah(void)','// Optional direct manipulation')
    assert tolbi.index('Tolbi_SarahTracks();') < tolbi.index('Tolbi_SarahUpperTrace();') < tolbi.index('if (Tolbi_SarahListFollowup())')
    lal=section('lalivero.c','static void Lalivero_TalkToSarah(void)','static s32 Lalivero_KegareActor(void)')
    assert lal.index('Lalivero_SarahLamakanReports();') < lal.index('MsgWeyardSarahStrapFollowup') < lal.index('MsgWeyardSarahSparChoice')
