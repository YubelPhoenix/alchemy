"""Exact scene helper and actual generated collision; no native claims."""
from pathlib import Path
import json, re, sys
from test_pass295_continuity import ROOT, run_c, section


def test_shore_reward_prerequisites_capacity_and_repeat():
    body=section('lalivero.c','static void Lalivero_SarahShoreReward(void) {','static void Lalivero_SarahReliefHandover(void) {')
    names=sorted(set(re.findall(r'Msg\w+',body)))
    run_c('''#include <assert.h>
#include <string.h>
enum {FLAG_WEYARD_SARAH_OIL_DELIVERED, FLAG_WEYARD_SARAH_LALIVERO_RELIEF, FLAG_WEYARD_SARAH_RELIEF_DELIVERED, FLAG_WEYARD_SARAH_OIL_CARRIED, FLAG_WEYARD_SARAH_SHORE_REWARD};
enum {ACTOR_OLD_WOMAN_EARLIER_EARTHQUAKE=15, ITEM_WATER_OF_LIFE=189};
'''+ 'enum{'+','.join(names)+'};\n'+'''
static int f[5],msg,full,count,attempts,seen[8],start,end;
static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){assert(x==4);f[x]=1;}
static void Event_Start(void){start++;}static void Event_End(void){end++;}
static void Event_SetMessageId(int x){msg=x;}
static void Event_ShowMessageAndWait(int a,int b){assert(a==15&&!b);seen[msg]++;}
static int PartyInventory_GiveItem(int item,int unused){assert(item==189&&!unused);attempts++;if(full)return -1;count++;return 0;}
'''+body+'''
int main(void){for(int mask=0;mask<32;mask++)for(int pack=0;pack<2;pack++){
 memset(seen,0,sizeof(seen));for(int i=0;i<5;i++)f[i]=(mask>>i)&1;
 full=pack;count=attempts=start=end=0;int eligible=(mask&15)==15,claimed=!!(mask&16);
 Lalivero_SarahShoreReward();assert(count==(eligible&&!claimed&&!pack));assert(attempts==(eligible&&!claimed));assert(f[4]==(claimed||(eligible&&!pack)));assert(start==1&&end==1);
 assert(seen[MsgSarahShoreRewardGiven]==(eligible&&!claimed&&!pack));assert(seen[MsgSarahShoreRewardFull]==(eligible&&!claimed&&pack));assert(seen[MsgSarahShoreRewardRepeat]==(eligible&&claimed));
 full=0;Lalivero_SarahShoreReward();Lalivero_SarahShoreReward();assert(count==(eligible&&!claimed));assert(start==3&&end==3);
 }return 0;}
''')


def test_hollow_roots_required_path():
    sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/quest'))
    import solve
    base=ROOT/'tools/ashfall_devkit/map_factory/specs/hollow_roots'
    plan=json.loads((base/'hr_solve.json').read_text())
    grids={k:solve.load_grid(base/v) for k,v in plan['floors'].items()}
    for a,x,y,b,u,v in plan['links']:
        assert (x,y) in grids[a] and (u,v) in grids[b]
    seen=solve.reach(solve.walkable_now(grids,plan,set()),plan)
    assert ('f2',10,4) in seen and ('f2',42,2) not in seen
    assert solve.solve(plan,grids)['order']==['west_root','east_root','frost_crossing','root_warden']
    for p in plan['puzzles']:
        pruned={**plan,'puzzles':[x for x in plan['puzzles'] if x['key']!=p['key']]}
        assert not solve.solve(pruned,grids)['solvable']
    assert len(grids['f3'])==364
