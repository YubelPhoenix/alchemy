from pathlib import Path
import collections,subprocess,sys
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/map_factory'),str(ROOT/'tools/qa/collision')]
import mapfab,core,sim,townforge
BASE='453bceaa91';REL='games/tbs/src/map/map_editor_parishexterior/map.txt'
def test_native_scope_and_exit_contract():
 s=mapfab.Source.get('map_editor_parishexterior'); old=mapfab.viewer.grid(subprocess.check_output(['git','show',BASE+':'+REL],cwd=ROOT,text=True))[1];new=s.d['cells']
 assert len(new)==len(old)==16384
 changes=[i for i,(a,b) in enumerate(zip(old,new)) if a!=b];assert len(changes)==137
 assert collections.Counter(c[1] for c in new if 1<=c[1]<=239)==collections.Counter(c[1] for c in old if 1<=c[1]<=239)
 edge={(x,y) for x in range(s.W) for y in range(s.H) if x in (0,s.W-1) or y in (0,s.H-1)}
 assert {(x,y) for x,y in edge if s.cell(0,x,y)[1]!=255}=={(17,31),(18,31)}
 assert all(s.cell(0,x,31)[1]==1 and s.cell(0,x,30)[1]==0 for x in (17,18))
 for rel in subprocess.check_output(['git','ls-tree','-r','--name-only',BASE,'--',str(Path(REL).parent)],cwd=ROOT,text=True).splitlines():
  if rel!=REL: assert (ROOT/rel).read_bytes()==subprocess.check_output(['git','show',BASE+':'+rel],cwd=ROOT)
 assert (ROOT/'games/tbs/src/scene/gaol.c').read_bytes()==subprocess.check_output(['git','show',BASE+':games/tbs/src/scene/gaol.c'],cwd=ROOT)
def test_reachable_terraces_and_public_network():
 m=core.Map(ROOT,'Field_EditorParishExterior');seen,_=sim.reach(m,[(17,29)],strict=True)
 assert len(seen)==489
 assert all(p in seen for p in [(17,29),(17,10),(7,11),(27,12),(6,25),(28,25),(6,14),(13,13)])
 assert collections.Counter(m.cell(x,y)['shape_def'][1]*8 for x,y in seen if m.cell(x,y)['shape_def'][0]&15==0)=={0:269,32:208}
 # Townforge's cardinal public-ground check supplements (does not replace) the native terrain model.
 reserved={(12,16),(21,17),(8,16),(11,23)}
 assert townforge.connected_public_ground(seen,reserved,{(17,29)})
