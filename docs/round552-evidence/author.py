"""R552 local Eldermere composition. Preserve native tiles, stairs and all interiors."""
import collections, json, pathlib, sys, subprocess
R=pathlib.Path.cwd(); O=R.parent/'r552'; P=R/'games/tbs/src/map/fab_eldermere'
sys.path.insert(0,str(R/'tools/ashfall_devkit/map_factory'))
import mapfab as mf, townforge as tf, sim, core
S=mf.Source.get('fab_eldermere'); W,H=S.W,S.H
old=mf.parse_grid((P/'map.txt').read_text(),W,H)
t=mf.Tables(S,existing=(S.d['mt'],S.d['shapes']))
b=mf.Builder.__new__(mf.Builder); b.primary=S; b.tables=t; b.composite=False; b.comp=None
b.spec=dict(label='EldermereR552'); b.m=mf.Model(W,H,t,[a[0] for a in old]); b.m.layers=[a.copy() for a in old]
assert subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()=='dfd5bf01d8deebb9a283b09b1e42c44e93a5714a'
assert (P/'map.txt').read_bytes()==subprocess.check_output(['git','show','HEAD:games/tbs/src/map/fab_eldermere/map.txt'])
plan=tf.Plan(json.loads(subprocess.check_output(['git','show','HEAD:docs/maritime-redevelopment/round218/eldermere-town.json']))); plan.layout()
L=b.m.layers
clear=next(i for i in range(len(S.d['mt'])) if S.transparent(1,i) and S.transparent(2,i))
def idx(x,y): return y*W+x
def grass(x,y): return old[0][idx(2+(x+3*y)%6,7)][0]
def picture(x,y,p):
 k=idx(x,y); _,beh,shape=L[0][k]; L[0][k]=(p,beh,shape)
def flat(x,y,h):
 k=idx(x,y); p,_,_=L[0][k]; L[0][k]=(p,0,3 if h==32 else 0)
def vacant(x,y): return all(S.transparent(li,L[li][idx(x,y)][0]&4095) for li in (1,2))
def relocate(x0,y0,w,h,dx,dy,geom):
 src={(x,y) for y in range(y0,y0+h) for x in range(x0,x0+w)}
 dst={(x+dx,y+dy) for x,y in src}
 for x,y in dst-src: assert vacant(x,y),(x,y,'art')
 snap={(li,x,y):L[li][idx(x,y)] for x,y in src for li in range(3)}
 for x,y in src:
  picture(x,y,grass(x,y))
  for li in (1,2): L[li][idx(x,y)]=(clear,0,0)
 for x,y in src:
  picture(x+dx,y+dy,snap[0,x,y][0])
  for li in (1,2): L[li][idx(x+dx,y+dy)]=snap[li,x,y]
 gx,gy,gw,gh=geom
 geo={(x,y) for y in range(gy,gy+gh) for x in range(gx,gx+gw)}
 moves={(x,y):old[0][idx(x,y)][1:] for x,y in geo if old[0][idx(x,y)][1:]!=(0,3)}
 for (x,y),(beh,shape) in moves.items():
  xx,yy=x+dx,y+dy
  assert (xx,yy) in geo or old[0][idx(xx,yy)][1:]==(0,3),(xx,yy,'geometry')
  flat(x,y,32)
 for (x,y),(beh,shape) in moves.items():
  k=idx(x+dx,y+dy); p,_,_=L[0][k]; L[0][k]=(p,beh,shape)
 return moves
relocate(3,8,4,7,4,-1,(3,12,4,6))
relocate(23,9,6,7,-1,-2,(23,13,6,5))
# A second smallholding, cut into the vacated western house lot. Reuse the native
# crop tile vocabulary; the ground is flat, and the plot is not a collision wall.
for dy in range(6):
 for dx in range(4):
  x,y=2+dx,8+dy
  assert vacant(x,y) and L[0][idx(x,y+2)][1:]==(0,3),(x,y)
  picture(x,y,old[0][idx(36+dx,6+dy)][0])
# Replace disconnected vertical road stripes and the oversized lower cross with
# grass verges. Keep authored doorsteps, terrace stairs, farm plots and props.
for y in range(5,32):
 for x in range(1,W-1):
  k=idx(x,y); p,beh,sh=L[0][k]
  if p&4095!=14 or not vacant(x,y): continue
  if y<=15 or y>=20:
   if beh==0: picture(x,y,grass(x,y))
# Draw paths only on clear ground, using the existing native road metatile;
# elevated collision is evaluated two cells south of its screen projection.
paths=[[(9,14),(9,15),(8,15),(9,16),(10,15),(10,16)],[(9,15),(11,15),(12,15),(13,15),(14,15),(15,15),(16,15)],[(16,15),(17,15),(18,15),(19,15),(20,15)],[(25,13),(25,14),(25,15),(24,15),(23,15),(22,15),(21,15)],[(25,15),(26,15),(27,15),(28,15),(29,15),(30,15),(31,15),(32,15),(33,15),(34,15),(35,15)],[(2,30),(3,30),(4,30),(5,30),(6,30),(7,30),(8,30),(9,30),(10,30),(11,30),(12,30),(13,30),(14,30),(15,30),(16,30),(16,29),(16,28)],[(16,30),(17,30),(18,30),(19,30),(20,30),(21,30),(22,30),(23,30),(24,30),(25,30),(26,30),(27,30),(28,30),(29,30),(30,30),(31,30),(32,30),(33,30),(34,30),(35,30),(36,30),(37,30),(37,29),(37,28)],[(8,20),(8,21),(8,22),(8,23),(8,24),(8,25),(8,26),(8,27),(8,28),(8,29),(8,30)],[(20,23),(20,24),(20,25),(20,26),(20,27),(20,28),(20,29),(20,30)],[(35,20),(35,21),(34,21),(33,21),(32,21),(32,22),(32,23),(32,24),(32,25),(32,26),(32,27),(32,28),(32,29),(32,30)],[(24,29),(24,30)]]
for points in paths:
 for x,y in points:
  if vacant(x,y) and (y<18 or L[0][idx(x,y)][1]!=255):
   picture(x,y,14)
# Preserve broad, asymmetrical working aprons outside the mill and inn.
for x,y in [(15,29),(16,29),(17,29),(18,29),(19,29),(20,29),(21,29),(22,29),(23,29),(24,29),(25,29),(26,29),(27,29),(18,28),(19,28),(20,28),(21,28),(2,29),(3,29),(4,29),(5,29),(6,29),(7,29)]:
 if vacant(x,y) and L[0][idx(x,y)][1]==0: picture(x,y,14)
# Preserve the exact doorway trigger inventory, including inherited specials.
tr=lambda l:collections.Counter(c[1] for c in l if 0<c[1]<255)
assert tr(old[0])==tr(L[0]),(tr(old[0]),tr(L[0]))
entries=[(24,488,0),(152,280,32),(264,296,32),(408,264,32),(264,456,0),(392,472,0),(600,456,0)]
b.spec['entrances']=[dict(id=i+1,x=x//16,y=z//16,pixel=[x,z],height=h) for i,(x,z,h) in enumerate(entries)]
b.spec['settlement_review']=dict(entry_id=1,edge_exits=[])
report=mf.reachability(b); print(report); assert report['status']=='passed' and not report['settlement']['unreachable_entrances'] and not report['settlement']['undeclared_open_edges']
fm=mf.FabMap(b); seen,_=sim.reach(fm,[(1,30)],strict=True)
assert all((x//16,z//16) in seen for x,z,h in entries)
# Save positions newly inside a house or on a moved exit are relocated to the
# nearest verified walkable cell on the same terrace, avoiding doors and slopes.
repair=[]
for y in range(H):
 for x in range(W):
  a=old[0][idx(x,y)]; c=L[0][idx(x,y)]
  if a[1]==0 and a[2]==3 and c[1:]!=(0,3):
   repair.append((x,y))
assert all(y<18 for x,y in repair)
raw=(P/'map.txt').read_text().splitlines(); rows=[r.split() for r in raw[1:]]
for li in range(3):
 ox,oy=S.offs[li]
 for y in range(H):
  for x in range(W):
   if L[li][idx(x,y)]!=old[li][idx(x,y)]: rows[y+oy][x+ox]=mf.hexcell(L[li][idx(x,y)])
(O/'candidate-map.txt').write_text(raw[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
mf.render(b,path=O/'candidate-static.png',scale=2)
(O/'candidate-receipt.json').write_text(json.dumps(dict(entries=entries,repair=repair,reach=report,strict_reached=len(seen),changes=[sum(a!=c for a,c in zip(old[i],L[i])) for i in range(3)]),indent=2)+'\n')
print('repair',repair,'strict',len(seen))
