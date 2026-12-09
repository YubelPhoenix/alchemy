"""Check actual scene functions and native-source cabinet footprints."""
import re, json, subprocess, sys
from test_pass295_continuity import ROOT, SC, run_c, section
from test_pass457_xian_aftercare import entries,validate
sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/map_factory'),str(ROOT/'tools/qa/collision')]
import mapfab,core,sim

def test_exact_gate_feedback_all_orders():
    body=section('gaol.c','static void IntakeLever(void) {','static void WardSelector(void) {')+section('gaol.c','static void WardRelease(void) {','static void WardEnd(void)')
    symbols=sorted(set(re.findall(r'(?:FLAG_\w+|Msg\w+|sIntakeOpen|sWardRelease|sWardBoth|SE_SWITCH)',body)))
    run_c('''#include <assert.h>\n#include <string.h>\nenum{'''+','.join(symbols)+''',N};
static int f[N],msg,copies,depth,sounds;
static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){f[x]=1;}
static void Event_Start(void){assert(depth++==0);}static void Event_End(void){assert(--depth==0);}
static void FieldMessage_Show(int m,int a){assert(a==1&&depth==1);msg=m;}
static void Apply(int s){assert(s==sIntakeOpen||s==sWardRelease||s==sWardBoth);copies++;}
static void Event_PlaySong(int s){assert(s==SE_SWITCH);sounds++;}
'''+body+'''
int main(void){for(int ward=0;ward<2;ward++)for(int mask=0;mask<16;mask++){
 int l=ward?FLAG_GAOL_WARD_LEDGER:FLAG_GAOL_INTAKE_LEDGER;
 int w=ward?FLAG_GAOL_WARD_WITNESS:FLAG_GAOL_INTAKE_WITNESS;
 int p=ward?FLAG_GAOL_WARD_MARKS:FLAG_GAOL_INTAKE_SCRAPS;
 int g=ward?FLAG_GAOL_WARD_RELEASED:FLAG_GAOL_INTAKE_OPEN;
 memset(f,0,sizeof f);copies=sounds=0;f[l]=mask&1;f[w]=(mask>>1)&1;f[p]=(mask>>2)&1;f[g]=(mask>>3)&1;
 int ready=f[l]&&(f[w]||f[p]),old=f[g],open=ready||old;
 int expected=old?MsgWeyardGaolAlreadyOpen:ready?(ward?MsgWeyardGaolWardBothOpen:MsgWeyardGaolOpened):f[l]?MsgWeyardGaolNeedAccount:(f[w]||f[p])?MsgWeyardGaolNeedLedger:MsgWeyardGaolNeedEvidence;
 if(ward)WardRelease();else IntakeLever();
 assert(msg==expected&&f[g]==open&&copies==(ready&&!old)*(ward?2:1)&&sounds==(ready&&!old)&&depth==0);
 int before=copies;if(ward)WardRelease();else IntakeLever();assert(copies==before&&f[g]==open);
 assert(msg==(open?MsgWeyardGaolAlreadyOpen:expected));
}return 0;}
''')

def test_ward_footprints_and_routes():
    rel='games/tbs/src/map/map_editor_gaolward/map.txt'
    old=subprocess.check_output(['git','show','faab942324:'+rel],cwd=ROOT,text=True).splitlines()
    now=(ROOT/rel).read_text().splitlines(); a=[r.split() for r in old[1:]];b=[r.split() for r in now[1:]]
    assert old[0]==now[0]
    # Approved Pass459 masonry changes only the ordinary floor picture.
    b=[[('65:'+c.split(':',1)[1]) if int(c.split(':')[0],16) in range(434,439) else c for c in r] for r in b]
    assert {(x,y) for y,(r,t) in enumerate(zip(a,b)) for x,(c,d) in enumerate(zip(r,t)) if c!=d}=={(4,15),(5,15),(4,39),(5,39)}
    s=mapfab.Source.get('map_editor_gaolward')
    for x in (4,5):
        assert s.cell(0,x,15)==(101,255,0) and s.cell(2,x,15)==(421,0,0)
    assert s.cell(0,5,8)[1]==50
    assert not mapfab.project().render(s.row)[1]
    m=core.Map(ROOT,'Field_EditorGaolWard');seen,_=sim.reach(m,[(13,22)])
    assert len(seen)==186 and {(6,15),(6,16),(5,14),(4,14),(5,16),(4,16)}<=seen
    assert not {(4,15),(5,15)}&seen

def test_catalogue_provenance():
    p='games/tbs/text/en.po'; now=entries((ROOT/p).read_text()); parent=entries(subprocess.check_output(['git','show','faab942324:'+p],cwd=ROOT,text=True));base=entries(subprocess.check_output(['git','show','09c1b067e4:'+p],cwd=ROOT,text=True)); ledger=json.loads((ROOT/'docs/ashfall-pass457-vanilla-revisions.json').read_text()); r=ledger['replacements'][-1];i=r['id'];assert i=='10662' and parent[i]==base[i]==(r['context'],r['original']);assert now[i]==(r['context'],r['revised'].replace('\n',r'\n'));validate(i,parent[i][1],now[i][1]);
    for r in ledger['additions'][-2:]:
        i=r['id']; assert i not in parent and now[i]==(r['context'],r['text'].replace('\n',r'\n'));validate(i,now[i][1],now[i][1])
