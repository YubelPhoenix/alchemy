#!/usr/bin/env python3
"""Round232: repair explicitly surveyed internal masonry gaps, never exterior void."""
from pathlib import Path
import mapfab as m
REF='fab_gaol_service_lower'
PATCH = {(10,4):2,(16,4):2,(10,5):2,(11,5):2,(16,5):2,(17,5):2,
         (10,10):1,(11,10):1,(16,10):1,(17,10):1,
         **{(x,11):2 for x in (*range(2,6),*range(8,17))},
         (20,17):1,(21,19):2,**{(x,21):2 for x in range(9,14)}}

def apply():
    s=m.Source.get(REF)
    p=m.ROOT/m.MAPDIR/REF/'map.txt'
    lines=p.read_text().splitlines(); rows=[r.split() for r in lines[1:]]
    for (x,y),tile in PATCH.items():
        assert s.cell(0,x,y)==(0,255,0) and s.cell(1,x,y)[0]==0 and s.cell(2,x,y)[0]==0,(x,y)
        ox,oy=s.offs[2]
        rows[y+oy][x+ox]=m.hexcell((tile,*s.cell(2,x,y)[1:]))
    p.write_text(lines[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
    print(f'{len(PATCH)} blocked masonry cells restored; no ground or collision writes')
if __name__=='__main__':apply()
