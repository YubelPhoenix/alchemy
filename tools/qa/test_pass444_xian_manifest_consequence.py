"""Exact-source manifest branch and original-dialogue provenance checks."""
import json,re,subprocess,sys,unittest
from test_pass295_continuity import ROOT,SC,section,run_c
sys.path.insert(0,str(ROOT/'tools'))
from dark_story_rewrite import decode_msgstr,validate

class XianManifestConsequence(unittest.TestCase):
    def test_manifest_branch_is_read_only(self):
        code=section('lacquer_rooms_b.c','static void LacquerRoomsB_TalkToReliefWorker(void)','struct Trigger gLacquerRoomsB_Triggers[]')
        ids=sorted(set(re.findall(r'(?:FLAG_\w+|Msg\w+)',code)))
        run_c('''#include <assert.h>
#include <string.h>
enum {ACTOR_FARM_WORKER=5};
'''+ 'enum{'+','.join(ids)+',N};\n'+'''
static int f[N],m,last,depth,count;
static int GameFlag_Get(int flag){return f[flag];}
static void Event_Start(void){assert(depth++==0);}
static void Event_End(void){assert(depth--==1);}
static void Event_SetMessageId(int id){m=id;}
static void Event_ShowMessageAndWait(int a,int b){assert(depth==1&&a==ACTOR_FARM_WORKER&&b==0);last=m;count++;}
'''+code+'''
int main(void){
for(int d=0;d<2;d++)for(int a=0;a<2;a++){
 memset(f,0,sizeof f);f[FLAG_WEYARD_XIAN_MANIFEST_DECIDED]=d;f[FLAG_WEYARD_XIAN_MANIFEST_ANONYMOUS]=a;
 int before[N];memcpy(before,f,sizeof f);count=0;
 LacquerRoomsB_TalkToReliefWorker();LacquerRoomsB_TalkToReliefWorker();
 assert(last==(!d?MsgWeyardXianHouseReliefTalk:a?MsgWeyardXianHouseAnonymous:MsgWeyardXianHouseWitness));
 assert(count==2&&!depth&&!memcmp(before,f,sizeof f));
}return 0;}
''')
        triggers=section('lacquer_rooms_b.c','struct Trigger gLacquerRoomsB_Triggers[]','{ TRIGGERS_END }')
        self.assertIn('ACTOR_FARM_WORKER, IF_FLAG_SET(FLAG_WEYARD_KEGARE_XIAN_RELIEF), EVENT(LacquerRoomsB_TalkToReliefWorker)',triggers)
        self.assertLess(triggers.index('EVENT(LacquerRoomsB_TalkToReliefWorker)'),triggers.index('MSGNO(MsgXianInteriorsFarmWorkIsVeryHardWarriors)'))
        self.assertIn('ACTOR_FARM_WORKER, IF_FLAG_SET(FLAG_WEYARD_KEGARE_XIAN_RELIEF), MSGNO(MsgWeyardXianHouseReliefMind)',triggers)

    def test_genuine_vanilla_replacements_and_additions(self):
        p='games/tbs/text/en.po'
        def parse(t):
            return {m[2]:(m[1],decode_msgstr(m[0])) for m in re.finditer(r'^msgctxt "([^\n]*)"\nmsgid "(\d+)"\nmsgstr .*?(?=\n\n|\Z)',t,re.M|re.S)}
        def git(ref):return parse(subprocess.check_output(['git','show',ref+':'+p],cwd=ROOT,text=True))
        original=git('09c1b067e4'); base=git('4a086dd0d6'); now=parse((ROOT/p).read_text()); report=json.loads((ROOT/'docs/ashfall-pass444-vanilla-revisions.json').read_text())
        changed={i for i in base if base[i]!=now[i]}; self.assertEqual(changed,{r['id'] for r in report['replacements']});self.assertEqual(len(changed),8)
        self.assertEqual(set(now)-set(base),set(report['new_messages']))
        for r in report['replacements']:
            i=r['id']; self.assertEqual(original[i],base[i]);self.assertEqual(base[i],(r['context'],r['original']));self.assertEqual(now[i],(r['context'],r['revised']));validate(i,r['original'],r['revised'])
        for i in report['new_messages']:
            text=now[i][1].replace('{end_wait}','')
            for page in text.split('{page_break}'):
                lines=page.split(r'\n');self.assertLessEqual(len(lines),3);self.assertLessEqual(max(map(len,lines)),27)
if __name__=='__main__':unittest.main()
