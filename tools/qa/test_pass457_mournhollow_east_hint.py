"""An optional context-sensitive signpost; no fifth clue, flag or reward."""
from test_pass295_continuity import section,run_c,ROOT
from test_pass457_xian_aftercare import entries,validate
import re,json,subprocess

def test_exact_source_all_clue_states():
    body=section('gaol.c','static void MournhollowEastHomeTable(void) {','static const struct SceneEntrance MournhollowEastHomeEntrances')
    names=sorted(set(re.findall(r'(?:FLAG_MOURNHOLLOW_\w+|MsgWeyard\w+)',body)))
    run_c('#include <assert.h>\n'+ 'enum{'+','.join(names)+'};\n'+'''static int flags[64],depth,last,calls;
static void Event_Start(void){assert(depth++==0);}static void Event_End(void){assert(depth--==1);}
static int GameFlag_Get(int f){return flags[f];}static void FieldMessage_Show(int m,int v){assert(v==1);last=m;calls++;}
'''+body+'''int main(void){for(int i=0;i<32;i++){
flags[FLAG_MOURNHOLLOW_RECORDS_READ]=i&1;flags[FLAG_MOURNHOLLOW_COTTAGE_READ]=i&2;flags[FLAG_MOURNHOLLOW_HOME_READ]=i&4;flags[FLAG_MOURNHOLLOW_PROVISIONER_READ]=i&8;flags[FLAG_MOURNHOLLOW_RECONSTRUCTED]=i&16;
calls=0;MournhollowEastHomeTable();assert(!depth&&calls==1);
assert(last==((i&16)?MsgWeyardMournhollowEastHomeAfter:((i&15)==15)?MsgWeyardMournhollowEastHomeMemorial:(i&8)?MsgWeyardMournhollowEastHomeCargo:MsgWeyardMournhollowEastHomeTable));}
return 0;}''')
    assert 'GameFlag_Set' not in body and 'PartyInventory' not in body

def test_registered_edits_and_stock_reference():
    p='games/tbs/text/en.po';old=entries(subprocess.check_output(['git','show','1412a0c964:'+p],cwd=ROOT,text=True));stock=entries(subprocess.check_output(['git','show','09c1b067e4:'+p],cwd=ROOT,text=True));new=entries((ROOT/p).read_text());ledger=json.loads((ROOT/'docs/ashfall-pass457-vanilla-revisions.json').read_text());rows={x['id']:x for x in ledger['replacements']};adds={x['id']:x for x in ledger['additions']}
    assert stock['10648']==old['10648']
    for i in ('10648','12735'):
        assert old[i]==(rows[i]['context'],rows[i]['original']);assert new[i]==(rows[i]['context'],rows[i]['revised'].replace('\n',r'\n'));validate(i,old[i][1],new[i][1])
    for i in ('12944','12945','12946'):
        assert i not in old and new[i]==(adds[i]['context'],adds[i]['text'].replace('\n',r'\n'));validate(i,new[i][1],new[i][1])
