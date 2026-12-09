"""Read-only relief attribution branches in the actual Altin scene."""
from test_pass295_continuity import section,run_c,ROOT
from test_pass457_xian_aftercare import entries,validate
import re,json,subprocess

def test_altin_receipt_matrix():
    body=section('altin.c','static void Altin_TalkToWomanAfterDrain(void)','  if (GameFlag_Get(FLAG_MIA_JOINED_PARTY) &&')
    names=sorted(set(re.findall(r'(?:FLAG_\w+|Msg\w+|ACTOR_\w+)',body)))
    run_c('#include <assert.h>\n#include <string.h>\nenum{'+','.join(names)+',N};\n'+'''
static int f[N],m,n,logbuf[8];
static int GameFlag_Get(int id){return f[id];}
static void Event_Start(void){}
static void Event_SetMessageId(int id){m=id;}
static void Event_ShowMessageAndWait(int a,int b){assert(a==ACTOR_WOMAN_COATED_HOUSE&&b==0);logbuf[n++]=m;}
'''+body+'''}
int main(void){for(int r=0;r<2;r++)for(int d=0;d<2;d++)for(int a=0;a<2;a++){
memset(f,0,sizeof f);f[FLAG_WEYARD_KEGARE_XIAN_RELIEF]=r;f[FLAG_WEYARD_XIAN_MANIFEST_DECIDED]=d;f[FLAG_WEYARD_XIAN_MANIFEST_ANONYMOUS]=a;
int before[N];memcpy(before,f,sizeof f);n=0;Altin_TalkToWomanAfterDrain();
assert(n==1+r+r*d*!a);assert(logbuf[0]==MsgAltinOnceTheMineOpensAgainWell);
if(r)assert(logbuf[1]==(!d?MsgWeyardAltinManifestUnrecorded:a?MsgWeyardAltinManifestAnonymous:MsgWeyardKegareXianAltin));
if(r&&d&&!a)assert(logbuf[2]==MsgWeyardAltinManifestWitness);
assert(!memcmp(before,f,sizeof f));}return 0;}
''')

def test_manifest_dialogue_provenance():
    p='games/tbs/text/en.po';old=entries(subprocess.check_output(['git','show','0679d7d08a:'+p],cwd=ROOT,text=True));stock=entries(subprocess.check_output(['git','show','09c1b067e4:'+p],cwd=ROOT,text=True));new=entries((ROOT/p).read_text());ledger=json.loads((ROOT/'docs/ashfall-pass457-vanilla-revisions.json').read_text());revs={x['id']:x for x in ledger['replacements']};adds={x['id']:x for x in ledger['additions']}
    restored={r['id']:r for r in ledger['restored_vanilla']}
    assert stock['10653']==old['10653']==new['10653']
    assert restored['10653']['restored']==new['10653'][1]
    assert restored['10653']['revised'].replace('\n',r'\n')!=new['10653'][1]
    for i in ('12161',):
        row=revs[i];assert old[i]==(row['context'],row['original']);assert new[i]==(row['context'],row['revised'].replace('\n',r'\n'));validate(i,old[i][1],new[i][1])
    for i in ('12947','12948','12949'):
        row=adds[i];assert i not in old;assert new[i]==(row['context'],row['text'].replace('\n',r'\n'));validate(i,new[i][1],new[i][1])
