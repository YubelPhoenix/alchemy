"""R498: gated prisoner departure, exact staged route and unchanged neighboring content."""
from pathlib import Path
import json, re, subprocess, sys
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tools/qa/collision'),str(ROOT/'tools/ashfall_devkit/scene'),str(ROOT/'tools/ashfall_devkit/quest')]
import core, sim, eventforge, solve
BASE='f5a784b951d0f265c8f69cc275047e879597a01c'
P='games/tbs/src/scene/northroad.c'
PLAN=ROOT/'tools/ashfall_devkit/scene/plans/round498-dunrath-departure.json'
FLAG='FLAG_DUNRATH_PRISONER_DEPARTED'
def old(p): return subprocess.check_output(['git','show',BASE+':'+p],cwd=ROOT,text=True)
def current(p): return (ROOT/p).read_text()
def section(s, a,b):return s[s.index(a):s.index(b,s.index(a))]
def test_scope():
 a='static void Northroad_DunrathTalkWarder(';b='/* Eldermere choice consequences: generated quest remains unchanged. */'
 oldtext,new=old(P),current(P)
 assert oldtext[:oldtext.index(a)]==new[:new.index(a)]
 assert oldtext[oldtext.index(b):]==new[new.index(b):]
 for p in ['games/tbs/src/scene/northroad_scene_tables.inc','games/tbs/src/scene/quest_dunrath_records.inc','games/tbs/src/map/fab_dunrath_citadel_f3/map.txt','games/tbs/include/ashfall_day_night.h']:
  assert old(p)==current(p)
 for p in ('games/tbs/include/flags.h','games/tbs/text/en.po'):assert current(p).startswith(old(p))
 assert re.findall(r'#define '+FLAG+r' (0x[0-9a-f]+)',current('games/tbs/include/flags.h'))==['0xbd7']
 added=current('games/tbs/text/en.po')[len(old('games/tbs/text/en.po')):]
 assert added.count('msgctxt ')==3
 for msg in re.findall(r'^msgstr "(.*)\{end_wait\}"$',added,re.M):assert len(msg.split(r'\n'))<=3 and all(len(x)<=27 for x in msg.split(r'\n'))
def test_departure_is_gated_and_persists():
 s=current(P); talk=section(s,'static void Northroad_DunrathTalkPrisoner','static void Northroad_DunrathRestore');
 assert talk.index('FLAG_DUNRATH_CELL_RELEASED')<talk.index('FLAG_DUNRATH_PRISONER_RESCUED')<talk.index(FLAG)<talk.index('AshfallClock_Phase(gSaveBlock.ashfallDayClock) >= ASHFALL_DUSK_START')<talk.index('Northroad_DunrathDeparture();')
 depart=section(s,'static void Northroad_DunrathDeparture','static void Northroad_DunrathTalkPrisoner')
 assert depart.index('Actor_WalkToAndWait(ACTOR_DUNRATH_PRISONER, route[i][0]')<depart.index('GameFlag_Set('+FLAG+')')<depart.index('Actor_ReleaseById(ACTOR_DUNRATH_PRISONER)')<depart.index('Event_End()')
 restore=section(s,'static void Northroad_DunrathRestore','/* Eldermere choice consequences')
 assert restore.index('Northroad_DunrathOpenCell()')<restore.index('GameFlag_Get('+FLAG+')')<restore.index('Actor_ReleaseById(ACTOR_DUNRATH_PRISONER)')
 warder=section(s,'static void Northroad_DunrathTalkWarder','/// Lead the freed prisoner')
 assert warder.count('PartyInventory_Add(ITEM_SLEEP_BOMB)')==1
 assert warder.index('GameFlag_Get(FLAG_DUNRATH_RESCUE_SUPPLIES)')<warder.index('PartyInventory_Add(ITEM_SLEEP_BOMB) == -1')<warder.index('GameFlag_Set(FLAG_DUNRATH_RESCUE_SUPPLIES)')
def test_route_and_map_solver():
 plan=json.loads(PLAN.read_text()); way=[tuple(b['to']) for b in plan['beats'] if b.get('walk')=='ACTOR_DUNRATH_PRISONER'];assert len(way)==8 and way[-1]==(408,680)
 s=section(current(P),'static void Northroad_DunrathDeparture','static void Northroad_DunrathTalkPrisoner');assert tuple(map(int,re.search(r'Actor_WalkToAndWait\(ACTOR_DUNRATH_PRISONER, (\d+), (\d+)\);',s).groups()))==way[0]
 route=re.search(r'route\[\]\[2\] = \{(.*?)\};',s).group(1);assert [tuple(map(int,p)) for p in re.findall(r'\{(\d+),(\d+)\}',route)]==way[1:]
 m=core.Map(str(ROOT),'Field_FabDunrathCitadelF3')
 for start in ((616,520),(664,520)):
  a=start
  for b in way:
   dx,dz=b[0]-a[0],b[1]-a[1];assert not dx or not dz
   heading=0 if dx>0 else 8 if dx<0 else 4 if dz>0 else 12
   res=sim.walk(m,*a,heading,abs(dx)+abs(dz));assert res['final']==b and res['blocked_at'] is None,(a,b,res)
   a=b
 # Quest Factory checks local prerequisites, not time advancement or actor movement.
 walk={(x,z) for z in range(m.gz0,m.gz1) for x in range(m.gx0,m.gx1) if m.kind(m.cell(x,z)) in ('walkable','event')}
 model={'start':['f3',38,32],'goal':['f3',25,42],'blocked':{'f3':[[25,42,1,1]]},'puzzles':[{'key':'rescued','floor':'f3','at':[38,32]},{'key':'dusk','floor':'f3','at':None},{'key':'depart','floor':'f3','at':[25,41],'requires':['rescued','dusk'],'opens':{'f3':[[25,42,1,1]]}}]}
 # The gate here is a static abstract objective, not a physical new cell in the game.
 assert solve.solve(model,{'f3':walk})['solvable']
 for key in ('rescued','dusk'):
  blocked=json.loads(json.dumps(model));blocked['puzzles']=[p for p in blocked['puzzles'] if p['key']!=key]
  # solve checks references; a missing prerequisite cannot yield a valid route.
  try: result=solve.solve(blocked,{'f3':walk})
  except (KeyError,ValueError):continue
  assert not result['solvable']
