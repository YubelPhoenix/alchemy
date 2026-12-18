"""R337 scoped optional alignment: append-only flags/text, native state strips and independent half-paths."""
from pathlib import Path
import subprocess, re, sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab as m
import statepack as sp
BASE='2cfeaf8835'
MAP='games/tbs/src/map/fab_rift_nexus/map.txt'
STRIPS='games/tbs/src/scene/rift_nexus_strips.inc'
SCENE='games/tbs/src/scene/umbral_rift.c'
def old(path):
 return subprocess.check_output(['git','show',f'{BASE}:{path}'],cwd=ROOT,text=True)
def table(text,name):
 return [v for a in re.findall(r'\{(-?\d+), (\d+), (\d+), (\d+), (\d+)\}',text.split(name+'[] = {')[1].split('};')[0]) if (v:=tuple(map(int,a)))[0]>=0]
def states():
 s=m.Source.get('fab_rift_nexus'); base=[[s.cell(li,x,y) for y in range(s.H) for x in range(s.W)] for li in range(3)]
 text=(ROOT/STRIPS).read_text(); groups=[table(text,n) for n in ('sNexusWestSignal','sNexusEastSignal','sNexusConvergenceBridge','sNexusLateralWest','sNexusLateralEast')]
 spare={(sx+i,sy):s.d['cells'][sy*128+sx+i] for group in groups for sx,sy,w,dx,dy in group for i in range(w)}
 return s,base,groups,spare

def test_exact_base_and_existing_donors():
 s,base,groups,spare=states(); _,before,_=m.viewer.grid(old(MAP));
 changed={(i%128,i//128) for i,(a,b) in enumerate(zip(before,s.d['cells'])) if a!=b}
 assert changed <= {(15,22),(24,22)}|{(sx+i,sy) for group in groups[3:] for sx,sy,w,dx,dy in group for i in range(w)}
 assert {(15,22),(24,22)}<=changed
 assert (ROOT/STRIPS).read_text().startswith(old(STRIPS))
 assert all(before[y*128+x]==(0,0,0) for group in groups[3:] for sx,y,w,dx,dy in group for x in range(sx,sx+w))

def test_each_half_is_independent_and_both_orders_exact():
 s,b,g,p=states(); a=sp.replay(b,p,g,s.W,s.H); z=sp.replay(b,p,g[:3]+g[3:][::-1],s.W,s.H)
 assert a[-1]==z[-1]
 for prior,after,xs in [(a[2],a[3],range(16,18)),(a[3],a[4],range(22,24)),(z[2],z[3],range(22,24))]:
  added={k for k in prior if k[0]<s.W and k[1]<s.H and prior[k][1]==255 and after[k][1]==0}
  assert added=={(x,y) for x in xs for y in (20,21)}
 assert all(a[2][(x,y)][1]==255 for x in [16,17,22,23] for y in [20,21])

def test_append_only_flags_and_dialogue():
 for p in ('games/tbs/include/flags.h','games/tbs/text/en.po'):
  assert (ROOT/p).read_text().startswith(old(p))
 for name,value in [('WEST','0xbb2'),('EAST','0xbb3')]:
  assert re.search(r'^#define FLAG_RIFT_NEXUS_SUPPORT_'+name+' '+value+'$',(ROOT/'games/tbs/include/flags.h').read_text(),re.M)

def test_existing_gate_and_reveal_unchanged():
 cur=(ROOT/SCENE).read_text(); prior=old(SCENE)
 for start,end in [('static void UmbralRift_NexusReveal(void)', '// Optional lateral shortcuts'),('static void UmbralRift_NexusGate(void)','static struct SceneEntrance sUmbralNexusEntrances[]')]:
  old_end='static void UmbralRift_NexusWest(void)' if 'Reveal' in start else end
  assert cur[cur.index(start):cur.index(end)]==prior[prior.index(start):prior.index(old_end)]
 assert 'support->x.fixed == PIXELS(248) && support->z.fixed == PIXELS(360)' in cur
 assert 'leader->x.part.pixel <= 408' in cur
