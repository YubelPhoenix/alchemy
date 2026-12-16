"""Round163 native shop source, exact extracted C and unchanged harbor scope."""
from round_anchor import anchored
import json,re,subprocess,sys
from collections import deque
from test_pass295_continuity import ROOT, run_c, section
from test_pass457_xian_aftercare import entries,validate
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab
BASE='0d8243358305e79e36c8e34031e9a76c88db441d'
SHOP='games/tbs/src/shop/shop/artifacts.c'
SC='games/tbs/src/scene/northroad.c'
TABLE='games/tbs/src/scene/northroad_scene_tables.inc'
IMP='games/tbs/src/scene/import/northroad.s'
TEXT='games/tbs/text/en.po'
def before(p): return subprocess.check_output(['git','show',BASE+':'+p],cwd=ROOT,text=True)
def current(p): return (ROOT/p).read_text()

def test_event_offer_decline_retry():
    body=section('northroad.c','static void Northroad_TalkVeylanNetmaker','/* Handwritten follow-through')
    run_c('''#include <assert.h>
enum {MsgVeylanResidentialNetmakerTalk,MsgVeylanNetmakerSupplies};
static int phase,answer,visits;
static void Event_Start(void){assert(!phase);phase=1;}
static void QuestVeylanRegister_Say(int a,int m){assert(phase==1&&a==8&&m==MsgVeylanResidentialNetmakerTalk);phase=2;}
static int QuestVeylanRegister_Ask(int a,int m){assert(phase==2&&a==8&&m==MsgVeylanNetmakerSupplies);phase=3;return answer;}
static void Shop_Run(int row,int a){assert(phase==3&&answer&&row==38&&a==8);phase=4;visits++;}
static void Event_End(void){assert(phase==3+answer);phase=0;}
'''+body+'''
int main(void){for(int mask=0;mask<256;mask++){visits=0;int yes=0;
for(int i=0;i<8;i++){answer=(mask>>i)&1;yes+=answer;Northroad_TalkVeylanNetmaker();assert(visits==yes&&!phase);}}return 0;}
''')

def test_stock_table_and_artifact_flags():
    s=current(SHOP); old=before(SHOP)
    def rows(t):
        body=t.split('sStockTable[SHOP_STOCK_ROWS][SHOP_STOCK_COLUMNS] = {',1)[1].split('};',1)[0]
        return [[int(n) for n in re.findall(r'\b\d+\b',x)] for x in re.findall(r'\{([^{}]*)\}',body)]
    stock=rows(s);assert len(stock)==40 and stock[:38]==rows(old)
    assert stock[38]==[180,181,187,188,226,227]+[0]*27
    # Compile actual table and native stock helpers with stub flag/counter calls.
    a=s.index('enum {\n  SHOP_STOCK_ITEMS');b=s.index('/// Returns how many stock rows',a)
    c=s.index('s32 ShopStock_GetRowCount(void)',b); funcs=s[c:]
    run_c('''#include <assert.h>
typedef int s32;typedef short s16;
enum{FLAG_SHOP_ARTIFACTS_STOCKED=100};static int flags[200],read,write,items;
static int GameFlag_GetFar(int i){read++;return flags[i];}
static void GameFlag_SetFar(int i){write++;flags[i]=1;}
static void Item_AdjustCounterFar(int i,int n){assert(i>0&&n==1);items++;}
'''+s[a:b]+funcs+'''
int main(void){assert(ShopStock_GetRowCount()==40);s16 result[25];
for(int r=0;r<40;r++){int n=ShopStock_CopyItems(r,result);assert(n>=0&&n<=24&&result[n]==0);
for(int i=0;i<n;i++)assert(result[i]==sStockTable[r][i]);
assert(ShopStock_GetType(r)==sStockTable[r][32]);
int prev=write,pr=read,pi=items;ShopStock_AddArtifacts(r);int after=items;ShopStock_AddArtifacts(r);
if(r>=35){assert(read==pr&&write==prev&&items==pi);}else{assert(read==pr+2&&write==prev+1&&items==after);}}
assert(ShopStock_CopyItems(38,result)==6&&ShopStock_GetType(38)==0);assert(ShopStock_CopyItems(39,result)==5&&ShopStock_GetType(39)==0);return 0;}
''')
    header=current('games/tbs/include/item_ids.h');data=current('games/tbs/src/game/item_table.c')
    for name,value,price in [('HERB',180,10),('NUT',181,200),('ANTIDOTE',187,20),('ELIXIR',188,30),('SMOKE_BOMB',226,30),('SLEEP_BOMB',227,60)]:
        assert int(re.search(r'ITEM_'+name+r' = (0x[0-9a-f]+)',header)[1],16)==value
        item=re.search(r'// '+name.replace('_',' ').title()+r'\s*\{(.*?)\}',data,re.S)[1]
        assert f'.price = {price},' in item and '.flags = ITEM_STACKABLE,' in item

@anchored("56117a907ebf946859fba43b42c747506bc7632e")
def test_exact_scope_and_catalogue():
    marker='/* Handwritten follow-through to the generated register quest. No reward or travel gate. */'
    new=current(SC); old=before(SC); added=new[new.index('/* Local voyage supplies'):new.index(marker)]
    assert new==old.replace(marker,added+marker)
    assert current(TABLE)==before(TABLE).replace('TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgVeylanResidentialNetmakerTalk)','TRIGGER_TALK, 8, CONDITION_ALWAYS, EVENT(Northroad_TalkVeylanNetmaker)')
    assert current(IMP)==before(IMP).replace('\t.set import.Inn_CheckIn, 1\n','\t.set import.Inn_CheckIn, 1\n\t.set import.Shop_Run, 1\n')
    old_shop=before(SHOP);new_shop=current(SHOP);row=next(l for l in new_shop.splitlines(True) if 'Port Veylan voyage supplies' in l)
    assert new_shop==old_shop.replace('SHOP_STOCK_ROWS = 38','SHOP_STOCK_ROWS = 39').replace('};\n// clang-format on\n\n/// Returns how many stock rows',row+'};\n// clang-format on\n\n/// Returns how many stock rows').replace('/* Alderwatch rows have no local artifacts; do not allocate or write implicit flags. */\n  if (stockRow >= 35 && stockRow < 38)','/* Appended Ashfall rows have no local artifacts; do not allocate implicit flags. */\n  if (stockRow >= 35 && stockRow < 39)')
    cat=entries(current(TEXT));oldcat=entries(before(TEXT));assert set(cat)-set(oldcat)=={'13156'} and all(cat[k]==v for k,v in oldcat.items())
    ledger=json.loads(current('docs/ashfall-pass457-vanilla-revisions.json'));a=ledger['additions'][-1];assert a['id']=='13156' and cat['13156']==(a['context'],a['text'].replace('\n',r'\n'));validate('13156',cat['13156'][1],cat['13156'][1])
    for p in ['games/tbs/src/scene/world_map.c','games/tbs/include/flags.h','games/tbs/src/scene/quest_veylan_register.inc','games/tbs/src/game/item_table.c','games/tbs/src/shop/shop/run.c']:
        assert current(p)==before(p)
    assert not subprocess.check_output(['git','diff',BASE,'--','games/tbs/src/map'],cwd=ROOT)

def test_actual_workshop_route():
    d=mapfab.Source.get('fab_veylan_netmaker');assert (d.W,d.H)==(14,13)
    def floor(x,y):
        _,trigger,z=d.cell(0,x,y);return trigger==0 and tuple(d.d['shapes'][z])==(0,0,0,0)
    start=(8,10);target=(8,5);assert floor(*start) and floor(*target)
    seen={start};q=deque([start]);npc=(7,5)
    while q:
        x,y=q.popleft()
        for a,b in [(x+1,y),(x-1,y),(x,y+1),(x,y-1)]:
            if 0<=a<d.W and 0<=b<d.H and (a,b) not in seen and (a,b)!=npc and floor(a,b):seen.add((a,b));q.append((a,b))
    assert target in seen
    assert 'SCENE_EXIT(4, NorthroadVeylanNetmaker, 1)' in current(TABLE) and 'SCENE_EXIT(1, NorthroadPortVeylan, 4)' in current(TABLE)
