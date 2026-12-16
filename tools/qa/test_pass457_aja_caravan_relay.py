"""Exercise the exact caravan report event, including independent late evidence."""
import re
from test_pass295_continuity import section, run_c

def test_caravan_report_matrix():
    body=section('kalay.c','static void Kalay_CaravanAccountAftermath(void)','// The merchant introduction')
    helper=section('kalay.c','static void Kalay_CaravanSay(s32 message)', 'static void Kalay_CaravanWarningOnly(void)')
    body=helper+body
    flags=sorted(set(re.findall(r'FLAG_\w+',body))-{'FLAG_IN_PARTY'})+['MIA']
    msgs=sorted(set(re.findall(r'Msg\w+',body)))
    run_c('''#include <assert.h>
#include <string.h>
typedef int s32;
enum {ACTOR_WOMAN_ON_HAMMETS_CARAVANS, ACTOR_PARTY_LEADER, ACTOR_MIA};
enum {ANIM_NOD=3};
#define FLAG_IN_PARTY(x) (x)
'''+ 'enum{'+','.join(flags)+',NFLAGS};\nenum{'+','.join(msgs)+'};\n'+'''
static int bits[NFLAGS], logbuf[8], speakers[8], count, msg, started, ended;
static int GameFlag_Get(int f){return bits[f];}
static void GameFlag_Set(int f){bits[f]=1;}
static void Event_Start(void){started++;}
static void Event_End(void){ended++;}
static void Actor_SetAnimationAndWait(int a,int anim){assert(a==ACTOR_WOMAN_ON_HAMMETS_CARAVANS&&anim==ANIM_NOD);}
static void Event_SetMessageId(int m){msg=m;}
static void Event_ShowMessageAndWait(int a,int f){assert(!f&&count<8);logbuf[count]=msg;speakers[count++]=a;}
'''+body+'''
int main(void){
for(int mask=0;mask<(1<<NFLAGS);mask++)for(int visit=0;visit<2;visit++){
 for(int i=0;i<NFLAGS;i++)bits[i]=(mask>>i)&1;
 int before[NFLAGS];memcpy(before,bits,sizeof bits);count=started=ended=0;
 Kalay_CaravanAccountAftermath();int n=0;
 if(bits[FLAG_WEYARD_AJA_LETTER_WARNING_DELIVERED])assert(logbuf[n++]==MsgWeyardAjaLetterCaravan);
 if(bits[FLAG_WEYARD_AJA_ACCOUNT_RETURNED])assert(logbuf[n++]==MsgWeyardAjaCaravanAccountAfter);
 if(bits[FLAG_WEYARD_AJA_SUHALLA_RELAY]){
  assert(logbuf[n]==MsgWeyardAjaCaravanRelayIsaac&&speakers[n++]==ACTOR_PARTY_LEADER);
  assert(logbuf[n]==MsgWeyardAjaCaravanRelayReply&&speakers[n++]==ACTOR_WOMAN_ON_HAMMETS_CARAVANS);
 }
 if(bits[FLAG_WEYARD_AJA_CARGO_ACCOUNT_FILED])assert(logbuf[n++]==MsgWeyardAjaCargoCaravanAfter);
 if(before[FLAG_WEYARD_KEGARE_WARNING_ACCEPTED]&&before[FLAG_WEYARD_MIA_DOUBLE_WITNESSED]){
  if(before[FLAG_WEYARD_KEGARE_WARNING_DELIVERED])assert(logbuf[n++]==MsgWeyardKegareRouteRepeat);
  else{
   assert(logbuf[n]==MsgWeyardKegareRouteRelay&&speakers[n++]==(before[MIA]?ACTOR_MIA:ACTOR_PARTY_LEADER));
   assert(logbuf[n]==MsgWeyardKegareRouteReply&&speakers[n++]==ACTOR_WOMAN_ON_HAMMETS_CARAVANS);
   before[FLAG_WEYARD_KEGARE_WARNING_DELIVERED]=1;
  }
 }
 assert(count==n&&started==1&&ended==1&&!memcmp(before,bits,sizeof bits));
}return 0;}
''')

def test_colosso_mind_read_vanilla_revisions():
    import json, subprocess, sys
    from pathlib import Path
    root=Path(__file__).resolve().parents[2]
    sys.path.insert(0,str(root/'tools/dark_story'))
    from verify_effective_catalogue import parse_catalogue
    from dark_story_rewrite import validate, decode_msgstr
    path='games/tbs/text/en.po'
    base=subprocess.check_output(['git','show','09c1b067e4:'+path],cwd=root,text=True)
    old={int(m[2]):(m[1],decode_msgstr(b)) for b in re.split(r'\n\s*\n',base)
         if (m:=re.search(r'^msgctxt "([^"\n]+)"\nmsgid "([0-9]{5})"$',b,re.M))}
    now=parse_catalogue((root/path).read_text())[0]
    rows=json.loads((root/'docs/ashfall-pass457-vanilla-revisions.json').read_text())['replacements']
    rows={int(r['id']):r for r in rows}
    restorations = {r['id']: r for r in json.loads(
        (root/'docs/round378-evidence/dialogue-diff.json').read_text())
        if r['kind'] == 'vanilla restoration'}
    restored_ids = {8508, 8509, 8510, 8519, 8522}
    for i in (8508,8509,8510,8511,8512,8513,8519,8521,8522):
        ctx, original = old[i]
        assert (rows[i]['context'], rows[i]['original']) == (ctx, original)
        if i in restored_ids:
            restoration = restorations[i]
            assert restoration['context'] == ctx
            assert restoration['before'] == rows[i]['revised']
            assert restoration['after'] == original
            assert now[i] == old[i]
        else:
            assert now[i] == (ctx, rows[i]['revised']) and now[i] != old[i]
        validate(str(i), original, now[i][1])
    for scene in ('azart','satrage','navampa'):
        path=f'games/tbs/src/scene/colosseum_{scene}_match.c'
        assert (root/path).read_bytes()==subprocess.check_output(['git','show','6da658c72c:'+path],cwd=root)
