#!/usr/bin/env python3
"""Detached targeted north inlet repair over the exact-collision candidate.
No writes to games/. Invoke with output directory and pinned stock reference.
"""
from pathlib import Path
import sys
review = Path(sys.argv[1])
exec(compile((review/'refit.py').read_text().split('for iteration in range(8):')[0], 'refit.py','exec'))
rows=[r.split() for r in (review/'blocks.candidate.tsv').read_text().splitlines()]; w=readgrid(rows); orig=w.copy()
grid=np.array([ids[p] for p in zip((w[0]&65535).ravel(),(w[1]&65535).ravel())]).reshape(224,288)
oldgrid=grid.copy()
# Visible angular deep-blue intrusion into the northern shallow inlet; coordinates
# in the local grid, fixed by the inspected R609 tile render. Limit to open sea.
window=np.zeros((224,288),bool);window[107:111,101:107]=True
sea=np.isin(low[w[0]&65535],[1,2,3]).all((2,3)) & ((w[1]&65535)==0xc80)
# Select cells whose art is conspicuously deep amidst the bright shelf, not the
# mixed riverbank or grass edges. Lock every other cell.
mask=window & sea & ((col==1).mean((2,3))>=.4)
pool=np.array([ids[p] for p in pairs if p[1]==0xc80 and p[0]<=0x15 and np.isin(low[p[0]],[1,2,3]).all()])
# The native shore family uses a gradual deep -> middle -> shallow palette.
# Give the selected anomaly a mostly shallow target. Native joins and texture
# continuity still win over forcing a single full-bright tile everywhere.
opts={}; unary={}
for j,i in zip(*np.where(mask)):
 old=grid[j,i]; c=np.unique(np.r_[pool,old]);opts[j,i]=c
 target=2.85 if (j,i) in [(107,105),(107,106),(108,103),(109,103)] else 2.45
 unary[j,i]=.025*np.mean((low[lo[c]].astype(float)-target)**2,axis=(1,2))+.001*(c!=old)
def score(c,j,i):
 val=unary[j,i].copy()
 for dj,di,side,op in neighbors:
  n=grid[j+dj,i+di];val+=np.mean((edges[side][c]-edges[op][n])**2,axis=1)
  s=observed[0 if dj else 1];val+=.005*np.array([(int(k),int(n)) not in s if dj+di>0 else (int(n),int(k)) not in s for k in c])
 return val
for it in range(8):
 for j,i in (opts if it%2==0 else reversed(list(opts))):
  c=opts[j,i];grid[j,i]=int(c[score(c,j,i).argmin()])
edits=[]
for j,i in zip(*np.where(grid!=oldgrid)):
 old=int(w[0,j,i]);new=(old&~65535)|int(lo[grid[j,i]]);assert mask[j,i];assert np.isin(low[new&65535],[1,2,3]).all()
 w[0,j,i]=new;q=(j//16)*18+i//16;r,c=divmod(q,32);rr=r*16+j%16;cc=c*16+i%16;assert int(rows[rr][cc],16)==old;rows[rr][cc]=format(new,'x');edits.append([5120+int(i)*32,int(j)*32,old,new])
a2,b2=low[w[0]&65535],high[w[1]&65535];col2=np.where(b2,b2,np.where(a2,a2,7));different=col!=col2
assert np.array_equal(w[1],base[1]) and np.array_equal(w[0]&~65535,base[0]&~65535)
assert np.isin(col[different],[1,2,3]).all() and np.isin(col2[different],[1,2,3]).all()
assert np.array_equal(np.isin(col,[1,2,3,4,6]),np.isin(col2,[1,2,3,4,6])) and np.array_equal(np.isin(col,range(5,13)),np.isin(col2,range(5,13)))
assert np.array_equal(w[:,~mask],orig[:,~mask]);assert path.read_bytes()==original
newdata=('\n'.join('\t'.join(r) for r in rows)+'\n').encode();assert np.array_equal(readgrid(rows),w)
y,x=np.where(maincell);j0,j1=int(y.min())-5,int(y.max())+6;i0,i1=int(x.min())-5,int(x.max())+6
im=render_words(t,w[0,j0:j1,i0:i1],w[1,j0:j1,i0:i1],scale=1);im.save(review/'north-candidate.png');
im.crop((960,320,1120,480)).resize((480,480),Image.Resampling.NEAREST).save(review/'north-candidate-detail.png')
(review/'blocks.north-candidate.tsv').write_bytes(newdata)
report={'base_commit':'5711c7ac18a15dce2580618f965841aa0d5828a8','original_sha256':sha(original),'candidate_sha256':sha(newdata),'scope':'detached northern inlet local depth correction over candidate A; all land codes invariant','additional_changed_cells':len(edits),'changed_depth_samples':int(different.sum()),'walkability_and_sailing_mask_samples_unchanged':int(v.size),'edits':edits,'native_runtime':'not tested; depth codes change, requires coordinated native tests'}
(review/'north-report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
