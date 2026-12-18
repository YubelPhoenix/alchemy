#!/usr/bin/env python3
"""Detached Lower Varethia shoreline review; no game writes. Run from R609 checkout."""
import hashlib, json, sys
from collections import defaultdict, Counter
from pathlib import Path
import numpy as np
from scipy.ndimage import label, distance_transform_edt, binary_dilation
from PIL import Image, ImageDraw
root=Path.cwd()
sys.path[:0]=[str(root/'tools/ashfall_devkit/worldforge'),str(root/'tools/ashfall_devkit/runner')]
from coast import NativeModel, render_words
from native import stack_pixels
from naval_terrain import Terrain
from naval_extended_world import ExtendedTerrain
out=Path(sys.argv[1]); ref=Path(sys.argv[2]); out.mkdir(exist_ok=True,parents=True)
path=root/'games/tbs/src/map/lower_world/blocks.tsv'
original=path.read_bytes(); rows=[r.split() for r in original.decode().splitlines()]
def sha(b):return hashlib.sha256(b).hexdigest()
assert sha((ref/'games/tbs/src/map/world/blocks.tsv').read_bytes())=='61ad41d0264b39342a70a809401c5b3ed5a06a949b3a75aa9a9e6e5eb7fd0697'
t=ExtendedTerrain(root,block_rows=656); stock=Terrain(ref)
low,high=NativeModel.collision_banks(t); sl,sh=NativeModel.collision_banks(stock)
assert np.array_equal(low[:len(sl)],sl) and np.array_equal(high[:len(sh)],sh)
def readgrid(rows):
 w=np.empty((2,224,288),np.int64)
 for l in range(2):
  for y in range(14):
   for x in range(18):
    r,c=divmod(l*252+y*18+x,32)
    w[l,y*16:(y+1)*16,x*16:(x+1)*16]=[[int(v,16) for v in rr[c*16:c*16+16]] for rr in rows[r*16:r*16+16]]
 return w
w=readgrid(rows); base=w.copy()
a,b=low[w[0]&65535],high[w[1]&65535]
col=np.where(b,b,np.where(a,a,7)); v=col.transpose(0,2,1,3).reshape(1792,2304)
land=np.isin(v,[5,7,8,9,10,11,12,14,15]); wet=np.isin(v,[1,2,3,4,6]); lab,_=label(land)
main=lab==lab[3928//4,(7912-5120)//4]; assert main.sum()>200000
# Coastal scope: mixed shore cells and sea shelf only. No inland mountains, paths, or other continents.
maincell=main.reshape(224,8,288,8).any((1,3)); other=(land&~main).reshape(224,8,288,8).any((1,3));
wetcell=wet.reshape(224,8,288,8).all((1,3)); dist=distance_transform_edt(~maincell); distother=distance_transform_edt(~other)
mixed=maincell & np.isin(col,[1,2,3,4,6]).any((2,3)) & ~other
ocean_labels,_=label(wetcell)
ocean_counts=np.bincount(ocean_labels.ravel()); ocean_counts[0]=0
ocean=ocean_labels==ocean_counts.argmax()
scope=((mixed & binary_dilation(ocean)) | (ocean & (dist<=4) & (dist<distother)))
# Do not alter inland rivers, blocked rocks, metadata, or collision in either bank.
scope &= ~np.isin(col,[14,15]).any((2,3)); scope[[0,-1]]=False;scope[:,[0,-1]]=False
pairs=Counter((stock.cell(x,z,0)&65535,stock.cell(x,z,1)&65535) for z in range(0,8192,32) for x in range(0,8192,32))
existing=list(set(zip((w[0]&65535).ravel(),(w[1]&65535).ravel())))
keys=sorted(set(pairs)|set(existing)); ids={p:i for i,p in enumerate(keys)}
lo,up=np.array(keys).T
rgb=stack_pixels(t,lo,up); edges=[rgb[:,:2].reshape(len(keys),-1),rgb[:,-2:].reshape(len(keys),-1),rgb[:,:,:2].reshape(len(keys),-1),rgb[:,:,-2:].reshape(len(keys),-1)]
mean=rgb.mean((1,2)); groups=defaultdict(list)
for pair in pairs:
 i=ids[pair]; groups[(low[pair[0]].tobytes(),high[pair[1]].tobytes())].append(i)
grid=np.array([ids[p] for p in zip((w[0]&65535).ravel(),(w[1]&65535).ravel())]).reshape(224,288); oldgrid=grid.copy()
# Measured native adjacency, ignoring encounter flags (never copy those).
slgrid=np.array([[ids[(stock.cell(x,z,0)&65535,stock.cell(x,z,1)&65535)] for x in range(0,8192,32)] for z in range(0,8192,32)])
observed=[set(zip(slgrid[:-1].ravel(),slgrid[1:].ravel())),set(zip(slgrid[:,:-1].ravel(),slgrid[:,1:].ravel()))]
candidates={}
for j,i in zip(*np.where(scope)):
 old=grid[j,i]; l,u=keys[old]; c=np.array(sorted(set(groups[(low[l].tobytes(),high[u].tobytes())]+[old])))
 # Preserve upper layer and all metadata exactly; prioritize compatible native coast art.
 c=c[up[c]==u]; c=c[np.linalg.norm(mean[c]-mean[old],axis=1)<.23]
 if len(c)>1:candidates[j,i]=c
neighbors=[(-1,0,0,1),(1,0,1,0),(0,-1,2,3),(0,1,3,2)]
def cost(c,j,i):
 old=oldgrid[j,i]; result=.0008*(c!=old)+.012*np.sum((mean[c]-mean[old])**2,axis=1)
 for dj,di,side,op in neighbors:
  n=grid[j+dj,i+di]; result+=np.mean((edges[side][c]-edges[op][n])**2,axis=1)
  s=observed[0 if dj else 1]; native=np.array([(int(k),int(n)) in s if dj+di>0 else (int(n),int(k)) in s for k in c]);result+=.003*(~native)
 return result
for iteration in range(8):
 changes=0
 for j,i in (candidates if iteration%2==0 else reversed(list(candidates))):
  c=candidates[j,i]; costs=cost(c,j,i); curr=grid[j,i]; best=int(c[costs.argmin()]);
  if costs.min()+1e-10<costs[c==curr][0]:grid[j,i]=best;changes+=1
 if changes==0:break
changes=[]
for j,i in zip(*np.where(grid!=oldgrid)):
 new=int(lo[grid[j,i]]); old=int(w[0,j,i]); new=(old&~65535)|new
 assert scope[j,i] and np.array_equal(low[old&65535],low[new&65535])
 w[0,j,i]=new; q=(j//16)*18+i//16; r,c=divmod(q,32); rr=r*16+j%16;cc=c*16+i%16; assert int(rows[rr][cc],16)==old;rows[rr][cc]=format(new,'x');changes.append([5120+int(i)*32,int(j)*32,old,new])
newdata=('\n'.join('\t'.join(r) for r in rows)+'\n').encode(); result=readgrid(rows)
assert np.array_equal(result,w) and np.array_equal(w[1],base[1]) and np.array_equal(w[0]&~65535,base[0]&~65535)
assert np.array_equal(low[w[0]&65535],a) and np.array_equal(high[w[1]&65535],b)
assert np.array_equal(w[:,~scope],base[:,~scope]) and path.read_bytes()==original
# Metrics over all edges incident to the coastal scope, independent of the edit count.
def seam(g):
 values=[]; bad=0
 for axis,side,op in [(0,1,0),(1,3,2)]:
  if axis==0: p,q=g[:-1],g[1:];m=scope[:-1]|scope[1:]
  else:p,q=g[:,:-1],g[:,1:];m=scope[:,:-1]|scope[:,1:]
  pp,qq=p[m],q[m]; values.extend(np.sqrt(np.mean((edges[side][pp]-edges[op][qq])**2,axis=1)).tolist());bad+=sum((int(i),int(j)) not in observed[axis] for i,j in zip(pp,qq))
 return {'edges':len(values),'mean_rgb_edge_rmse':float(np.mean(values)),'non_native_pairs':int(bad)}
before=seam(oldgrid);after=seam(grid);assert after['mean_rgb_edge_rmse']<=before['mean_rgb_edge_rmse']
y,x=np.where(maincell);j0,j1=int(y.min())-5,int(y.max())+6;i0,i1=int(x.min())-5,int(x.max())+6
pics=[]
for name,words in [('before',base),('candidate',w)]:
 im=render_words(t,words[0,j0:j1,i0:i1],words[1,j0:j1,i0:i1],scale=1);im.save(out/(name+'.png'));pics.append(im)
# Mark only the affected cells; exact world-coordinate mapping.
marked=pics[1].copy();draw=ImageDraw.Draw(marked)
for x,z,_,_ in changes:
 i=(x-5120)//32-i0;j=z//32-j0;draw.rectangle((i*16,j*16,i*16+15,j*16+15),outline=(255,90,90))
marked.save(out/'changed-cells.png')
(out/'blocks.candidate.tsv').write_bytes(newdata)
report={'base_commit':'5711c7ac18a15dce2580618f965841aa0d5828a8','original_sha256':sha(original),'candidate_sha256':sha(newdata),'scope':'detached Lower Varethia coast/shelf, surface unchanged, exact two-bank collision and high metadata preserved','scope_cells':int(scope.sum()),'eligible_cells':len(candidates),'changed_cells':len(changes),'collision_samples_preserved':int(v.size),'before':before,'after':after,'edits':changes,'native_runtime':'not tested; Claude terrain reservation remains in force'}
(out/'report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='edits'},indent=2))
