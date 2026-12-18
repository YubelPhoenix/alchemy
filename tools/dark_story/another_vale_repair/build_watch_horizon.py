#!/usr/bin/env python3
"""Remap the old horizontal haze strips into a muted uneven distant slope.

Uses the R626 indexed source and both existing warm/cold palettes. House
indices, transparent skyline, foreground and shared palette are unchanged.
"""
from pathlib import Path
import subprocess, sys
import numpy as np
ROOT = Path(__file__).resolve().parents[3]
ART = Path('games/tbs/src/graphics/another_vale_film')
BASE = 'a01750488a'

def build():
    p = ART / 'fgB_til.gfx'
    data = subprocess.check_output(['git','show',f'{BASE}:{p}'],cwd=ROOT)
    t = np.frombuffer(data,dtype=np.uint8).reshape(20,30,8,8).transpose(0,2,1,3).reshape(160,240).copy()
    pal=[]
    for suffix in ('A','B'):
        a=np.frombuffer((ROOT/ART/f'fgB_pal{suffix}.gfx').read_bytes(),dtype='<u2').astype(np.int32)
        pal.append(np.stack([a&31,(a>>5)&31,(a>>10)&31],axis=1)*255/31)
    palette=np.concatenate(pal,axis=1)
    # These are precisely the seven old solid strip colours, not the house
    # groups (1..84) or the textured terrain at the lower end of the picture.
    mask=np.isin(t,[90,91,147,148,172,173,174])
    y,x=np.mgrid[:160,:240]
    slope=(y-8+4*np.sin(x/22)+2*np.sin(x/9))/48
    slope=np.clip(slope,0,1)
    texture=2.2*np.sin(x/7+y/5)+2.5*np.sin(x/19-y/8)
    top=np.array([57,25,28,65,65,66]); bottom=np.array([65,48,53,61,55,59])
    rgb=top+slope[...,None]*(bottom-top)+texture[...,None]
    eligible=np.arange(85,len(palette))
    # No intensely lit fire pixels from terrain's warm palette.
    eligible=eligible[(palette[eligible,:3].max(1)<100)&(palette[eligible,3:].max(1)<100)]
    choices=eligible[((rgb[mask,None,:]-palette[None,eligible,:])**2).sum(-1).argmin(-1)]
    t[mask]=choices.astype(np.uint8)
    out=t.reshape(20,8,30,8).transpose(0,2,1,3).tobytes()
    if '--check' in sys.argv:
        assert (ROOT/p).read_bytes()==out
    else:(ROOT/p).write_bytes(out)
    print(f'{mask.sum()} distant-strip pixels remapped; house and palette unchanged')
if __name__=='__main__':build()
