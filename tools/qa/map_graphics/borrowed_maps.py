'''How much of each map we added is an original map, tile for tile, at one shift. Run it before calling a new place finished.'''
import sys,re,pickle,os
from collections import Counter,defaultdict
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import viewer
from pathlib import Path
R=Path(__file__).resolve().parents[3]; P=viewer.Project(R)
sc=re.findall(r'^\s*scene (\w+),.*?(\w+)$',(R/'games/tbs/src/field/scenes.s').read_text().split('gScenes:')[1],re.M)
i0=[a for a,_ in sc].index('UmbralThrone'); 
import collections
new={}
for a,m in sc[i0:]:
    if m.startswith('0x') and 'Spare' not in a and a not in('EditorExportTrial','AnotherVale'): new.setdefault(int(m,16),a)
old=[r for r in range(2,0xba)]
def sig(im):
    a=np.array(im.convert('RGB')).astype(np.int32); a=(a[...,0]<<16)|(a[...,1]<<8)|a[...,2]; h,w=a.shape; o={}
    for y in range(0,h-15,16):
        for x in range(0,w-15,16):
            c=a[y:y+16,x:x+16].ravel(); u,f,inv=np.unique(c,return_index=True,return_inverse=True)
            if len(u)<4: continue
            rk=np.argsort(np.argsort(f)); o[x//16,y//16]=hash(rk[inv].astype(np.uint8).tobytes())
    return o
def get(r):
    try: im=P.render(r)
    except Exception as e: print('skip',r,str(e)[:60]); return {}
    if isinstance(im,tuple): im=im[0]
    return sig(im)
O={r:get(r) for r in old}
idx=defaultdict(list)
for r,o in O.items():
    c=Counter(o.values())
    for k,s in o.items():
        if c[s]<=6: idx[s].append((r,k))
res=[]
for r,name in new.items():
    n=get(r)
    if not n: continue
    v=Counter()
    for (x,y),s in n.items():
        for (q,(a,b)) in idx.get(s,()): v[q,x-a,y-b]+=1
    if not v: res.append((0,name,'',0,len(n),0)); continue
    (q,dx,dy),k=v.most_common(1)[0]
    full=sum(1 for (x,y),s in n.items() if O[q].get((x-dx,y-dy))==s)
    # by any offset of the same source
    res.append((full/len(n),name,P.rows[q][0] if hasattr(P,'rows') else q,q,len(n),full/max(1,len(O[q]))))
res.sort(reverse=True)
for f,nm,s,q,n,g in res: print(f'{f:.0%} of {nm} ({n}) = {s} [{q:#x}], {g:.0%} of that map')
