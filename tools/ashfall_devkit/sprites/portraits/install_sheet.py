"""The author's own portraits (30 December 2026: "review mugshots i made for the new characters"), kept in sheet/ as he drew them, but for the ground behind each ("back grounds for mugshot need chagning") and the
Wraith, made to look like Karis (the version he picked: "wait this one is good! i like this for wraith"). A portrait in the game has fifteen colours; where a sheet has sixteen, the two nearest become one.
Icons 74 on, in this order; who speaks with which: Portrait_GetForSpeaker (window/messages.c).   install_sheet.py write"""
import sys; from pathlib import Path
import numpy as np; from PIL import Image
H=Path(__file__).resolve().parent; ICONS=H.parents[3]/'games/tbs/src/graphics/ui/icons'; FIRST=74
ORDER=('achlys','lethe','nemesis','vaelen','makaria','keres','melinoe','alecto','wraith','maelis','veyra','persephone','kaelen','brenna')
def write():
    names=[n for n in ORDER if (H/'sheet'/f'{n}.png').is_file()]; rows=(ICONS/'icons.tsv').read_text().split('\n')
    while rows and not rows[-1]: rows.pop()
    for k,n in enumerate(names):
        a=np.asarray(Image.open(H/'sheet'/f'{n}.png').convert('RGB')); u,i,c=np.unique(a.reshape(-1,3),axis=0,return_inverse=True,return_counts=True); u=u.astype(int); i=i.reshape(-1).copy(); live=list(range(len(u)))
        while len(live)>15:
            p,q=min(((p,q) for p in live for q in live if p<q),key=lambda z:(((u[z[0]]-u[z[1]])*(.55,.77,.33))**2).sum()*min(c[z[0]],c[z[1]])**.5); keep,go=(p,q) if c[p]>=c[q] else (q,p); i[i==go]=keep; c[keep]+=c[go]; live.remove(go)
        s=np.zeros(32*32,'uint8'); pal=[0,0,0]
        for z,v in enumerate(live): s[i==v]=z+1; pal+=[int(min(31,(t+4)//8)*8) for t in u[v]]
        im=Image.fromarray(s.reshape(32,32),'P'); im.putpalette(pal+[0]*(48-len(pal))); im.save(ICONS/f'icon_{FIRST+k}.png')
        while len(rows)<=FIRST+k: rows.append('-')
        rows[FIRST+k]=f'ICON_{FIRST+k}'
    (ICONS/'icons.tsv').write_text('\n'.join(rows)+'\n'); print(len(names),'portraits')
if __name__=='__main__' and sys.argv[1:]==['write']: write()
