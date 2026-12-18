"""Scoped R343 annex guards: no change to legacy terrain, rewards, or neighboring scene tables."""
from pathlib import Path
import subprocess,sys,json
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/map_factory'),str(ROOT/'tools/ashfall_devkit/quest')]
import mapfab as m
import solve
BASE='9511d8e2ac'
MAP='games/tbs/src/map/fab_dunrath_citadel_f3/map.txt'
SCENE='games/tbs/src/scene/northroad.c'
TABLES='games/tbs/src/scene/northroad_scene_tables.inc'
def old(p):return subprocess.check_output(['git','show',f'{BASE}:{p}'],cwd=ROOT,text=True)
def current(p):return (ROOT/p).read_text()
def test_legacy_walkable_ground_and_scope():
 s=m.Source.get('fab_dunrath_citadel_f3');prior=m.parse_grid(old(MAP),s.W,s.H);now=m.parse_grid(current(MAP),s.W,s.H)
 changed={(i%s.W,i//s.W) for a,b in zip(prior,now) for i,(x,y) in enumerate(zip(a,b)) if x!=y}
 assert changed and changed <= {(x,y) for x in range(29,36) for y in range(26,35)}
 assert all(a==b for a,b in zip(prior[0],now[0]) if a[1]==0)
 assert all(s.cell(0,35,y)[1]==255 for y in (30,31))
 assert all(s.cell(0,36,y)[1]==0 for y in (30,31))
def test_cell_requires_release_and_admission():
 s=m.Source.get('fab_dunrath_citadel_f3'); model=json.loads((ROOT/'docs/round343-evidence/Annex-model.json').read_text());walk={(x,y) for y in range(s.H) for x in range(s.W) if s.cell(0,x,y)[1]==0}; plan=model['plan']
 assert ('citadel',33,30) not in solve.reach(solve.walkable_now({'citadel':walk},plan,set()),plan)
 assert solve.solve(plan,{'citadel':walk})['solvable']
 assert not any(v['solvable'] for v in model['controls'].values())
def test_append_only_flags_and_messages():
 for p in ('games/tbs/include/flags.h','games/tbs/text/en.po'):assert current(p).startswith(old(p))
 assert '#define FLAG_DUNRATH_CELL_RELEASED 0xbb6' in current('games/tbs/include/flags.h')
 assert '#define FLAG_DUNRATH_PRISONER_RESCUED 0xbb7' in current('games/tbs/include/flags.h')
def test_existing_shared_sections_and_royal_quest_unchanged():
 before=old(TABLES); after=current(TABLES);a='static struct ActorTemplate sNorthroadDunrathCitadelF3Actors[]';b='/* NorthroadHollowCrownF1'
 assert before[:before.index(a)]==after[:after.index(a)] and before[before.index(b):]==after[after.index(b):]
 assert current('games/tbs/src/scene/quest_dunrath_records.inc')==old('games/tbs/src/scene/quest_dunrath_records.inc')
 before=old(SCENE);after=current(SCENE);mark='/* Eldermere choice consequences: generated quest remains unchanged. */';start='#define ACTOR_DUNRATH_POST 9';end='Northroad_DunrathRestore(); '
 stripped=after[:after.index(start)]+after[after.index(mark):]; stripped=stripped.replace(end,'',1)
 assert stripped==before
