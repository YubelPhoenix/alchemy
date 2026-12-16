"""Targeted Caer Vareth enclosure using exact matching Tolbi ground art.
Never regenerate the existing capital or install its deferred public route.
"""
import argparse,json
from pathlib import Path
import mapfab as mf
import assetforge as af
import townforge
P=Path('games/tbs/src/map/fab_caer_vareth')
SPEC=Path('docs/maritime-redevelopment/round220/caer-vareth-town.json')

def author(out):
    out.mkdir(parents=True,exist_ok=True)
    s=mf.Source.get('fab_caer_vareth'); d=mf.Source.get('map_119'); w,h=s.W,s.H
    assert (w,h)==(52,38)
    plan=townforge.Plan(json.loads(SPEC.read_text()));plan.layout()
    # Native cliff faces: alternating light upper faces on north, darker lower
    # faces on south, vertical dark face on sides. No palette or sheet edits.
    donors={'north':[(9,1),(10,1)],'south':[(9,2),(10,2)],'west':[(1,12),(33,13)],'east':[(33,13),(1,12)]}
    reviews={};t=mf.Tables(s,existing=(s.d['mt'],s.d['shapes']))
    for x,y in set(p for v in donors.values() for p in v):
        reviews[f'{x},{y}']=af.donor_review(dict(source='map_119',origin=[x,y],w=1,h=1,cells=[],overhead=[]))
        for word in d.d['mt'][d.cell(0,x,y)[0]&4095]:
            a=d.d['header'][7]*512+(word&1023);b=s.d['header'][7]*512+(word&1023)
            v=mf.viewer.tile_pixels(d.d['art'],a,word)
            assert v==mf.viewer.tile_pixels(s.d['art'],b,word)
            assert all(d.d['palette'][(word>>12)*16+i]==s.d['palette'][(word>>12)*16+i] for i in v)
    raw=(P/'map.txt').read_text().splitlines();rows=[r.split() for r in raw[1:]];changes=[]
    for y in range(h):
        for x in range(w):
            if y==0:side,k='north',x
            elif y==h-1:side,k='south',x
            elif x==0:side,k='west',y
            elif x==w-1:side,k='east',y
            else:continue
            old=s.cell(0,x,y);assert old[1:]==(0,0)
            assert all(s.transparent(li,s.cell(li,x,y)[0]&4095) for li in (1,2))
            dx,dy=donors[side][k%2]
            new=t.adopt(d,((old[0]&0xf000)|(d.cell(0,dx,dy)[0]&4095),mf.MB_WALL,(0,0,0,0)),0)
            rows[y][x]=mf.hexcell(new);changes.append(dict(cell=[x,y],side=side,donor=[dx,dy],before=old,after=new))
    grid=raw[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n'
    old_layers=mf.parse_grid((P/'map.txt').read_text(),w,h);new_layers=mf.parse_grid(grid,w,h)
    assert len(changes)==176 and t.shapes==[tuple(r) for r in s.d['shapes']]
    assert old_layers[1:]==new_layers[1:]
    assert {i for i,(a,b) in enumerate(zip(old_layers[0],new_layers[0])) if a!=b}=={c['cell'][1]*w+c['cell'][0] for c in changes}
    (out/'map.txt').write_text(grid);(out/'metatiles.tsv').write_text(mf.table_text((P/'metatiles.tsv').read_text().splitlines()[0],t.mt,True))
    receipt=dict(source=s.dir,donor_reviews=reviews,changes=changes,tiles_added=0,palette_rows_added=0,metatiles_added=len(t.mt)-len(s.d['mt']),townforge_upper_y=plan.upper_y,public_access='unchanged and deferred')
    (out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print('perimeter cells',len(changes),'metatiles added',receipt['metatiles_added'])
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);author(p.parse_args().out)
