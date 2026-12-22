"""Installed hall geometry, native donors, and relay dependency contract."""
import subprocess,sys
from test_pass295_continuity import ROOT
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import observatory_archive as a
import mapfab as m
import solve
BASE='35c613448d36af559d07cc11ebf00243de057218'
P='games/tbs/src/map/fab_observatory_desert_hall/map.txt'
def read(t):return [r.split() for r in t.splitlines()[1:]]
def test_original_collision_and_state_donors():
 old=read(subprocess.check_output(['git','show',BASE+':'+P],cwd=ROOT,text=True));new=read((ROOT/P).read_text());assert len(new)==len(old) and all(len(r)==len(s) for r,s in zip(new,old))
 walk=lambda rows:{(x,y) for y in range(32) for x in range(48) if int(rows[y][x].split(':')[1],16)!=255}
 before,after=walk(old),walk(new);assert before<=after and len(after-before)==49
 assert new[32][48:52]==old[32][48:52] and new[0][96:123]==old[0][96:123]
 assert new[32][52:54]==old[17][14:16]; assert all(new[y][x].split(':')[1]=='ff' for x,y in a.GATE)
 assert all(new[y][x].split(':')[1:]==old[y][x].split(':')[1:] for x,y in before-{(29,19)})
 assert int(new[19][29].split(':')[1],16)==54
 assert int(new[24][32].split(':')[1],16)==52 and int(new[27][27].split(':')[1],16)==53
 plan=dict(start=['hall',17,29],goal=['hall',32,24],puzzles=[dict(key='move',floor='hall',at=[6,14]),dict(key='force',floor='hall',at=[40,12]),dict(key='reveal',floor='hall',at=[40,26]),dict(key='relay',floor='hall',at=[29,19],requires=['move','force','reveal'],opens={'hall':[[29,21,2,1]]})])
 for subset in [[],['move'],['force'],['reveal'],['move','force'],['move','reveal'],['force','reveal'],['move','force','reveal']]:
  assert ('hall',32,24) not in solve.reach(solve.walkable_now({'hall':after},plan,subset),plan)
  assert ('hall',17,29) in solve.reach(solve.walkable_now({'hall':after},plan,subset),plan)
 assert solve.solve(plan,{'hall':after})['order'][-1]=='relay'
 assert ('hall',27,27) in solve.reach({'hall':after|a.GATE},plan)
def test_source_restore_and_original_summit_gate():
 s=(ROOT/'games/tbs/src/scene/observatory_desert.inc').read_text();assert '#include "observatory_hall_gates.inc"' in s
 assert 'if (GameFlag_Get(FLAG_OBSERVATORY_ARCHIVE_OPEN)) Observatory_OpenArchive();' in s
 assert 'GameFlag_Get(FLAG_OBSERVATORY_ALIGNED) && !GameFlag_Get(FLAG_OBSERVATORY_ARCHIVE_OPEN)' in s
 assert '{TRIGGER_EXIT,2,IF_FLAG_SET(FLAG_OBSERVATORY_ALIGNED),2}' in s
 assert 'FLAG_OBSERVATORY_ARCHIVE_OPEN 0xb94' in (ROOT/'games/tbs/include/flags.h').read_text()
def test_native_renderer_and_budget():
 s=m.Source.get(a.REF);assert not s.d['issues'];_,missing,_=m.project().render_detailed(s.row);assert not missing
