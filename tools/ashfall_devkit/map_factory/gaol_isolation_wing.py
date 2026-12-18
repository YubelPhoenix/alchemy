#!/usr/bin/env python3
"""Expand ward eastwards, preserving old save coordinates and packed gate donors.
Dunforge room graph with explicitly authored rooms; Map Factory native hall brush
and prefabs. Original release and marks move into the service/isolation wing.
Run once against the 28x24 ward. No other location or shared assets changed.
"""
import json, random
from pathlib import Path
import mapfab as m
import dunforge as df
import assetforge as af

REF='map_editor_gaolward'

def build():
    s=m.Source.get(REF); assert (s.W,s.H,s.offs)==(28,24,[(0,0),(28,0),(0,24)])
    p=m.ROOT/m.MAPDIR/REF
    # Explicit graph instead of Dunforge's generic keeper/boss rooms.
    f=df.Floor.__new__(df.Floor); f.rooms=[(30,3,11,6),(30,15,11,6)];f.edges=[(0,1)]
    rects=f.rooms+f.corridors()+[(24,12,12,3)]
    # Hall brush is the native Gaol Archive nine-slice; individual native props from Ward.
    ops=[dict(op='fill',terrain='void'),dict(op='slice',autotile='hall',rects=rects,strict_wall=True)]
    for name,x,y in [('bed',31,4),('bed',39,4),('crate_pair',31,17),('shelves',38,16),('grate',34,7),('grate',36,11),('crack',32,19),('torch',30,2),('torch',40,2),('torch',40,14),('torch',30,21),('bars2',31,6),('bars2',39,6)]:
        ops.append(dict(op='place',prefab=name,at=[x,y],replace_upper=True))
    spec=dict(id='gaol_isolation_wing',label='GaolIsolationWing',library='gaol',size=[44,24],seed=188,sections=[dict(name='ward_extension',ops=ops)])
    b=m.Builder(spec,existing_tables=(s.d['mt'],s.d['shapes'])); b.build()
    # Use original six floor patterns instead of repeated brush floor tile.
    floors=[(s.cell(0,x,y),s.cell(1,x,y)) for x,y in [(19,8),(20,8),(21,8),(22,8),(23,8),(24,8)]]
    for y in range(24):
        for x in range(26,44):
            i=y*44+x
            if b.m.layers[0][i][1]==0 and b.m.layers[2][i][0]&4095==0:
                c,overlay=floors[(x+3*y)%len(floors)];b.m.layers[0][i]=c;b.m.layers[1][i]=overlay
    lines=(p/'map.txt').read_text().splitlines();old=[r.split() for r in lines[1:]];rows=[r[:] for r in old]
    assert len(rows)==128 and all(len(r)==128 for r in rows)
    # Layer1 moves right, layer2 keeps y24. The 90+ strip templates are outside both new windows.
    for y in range(24):
        for x in range(44):
            rows[y][x]='0:ff:0';rows[y][44+x]='0:0:0';rows[y+24][x]='0:0:0'
        for x in range(28):
            rows[y][x]=old[y][x];rows[y][44+x]=old[y][28+x];rows[y+24][x]=old[y+24][x]
        for x in range(26,44):
            if x<28 and not 10<=y<=16:continue
            for li,(ox,oy) in enumerate([(0,0),(44,0),(0,24)]):
                rows[y+oy][x+ox]=m.hexcell(b.m.layers[li][y*44+x])
    # Restore a clean uninterrupted threshold, old x25 untouched.
    for y in (12,13,14):
        for x in (26,27,28,29):
            for li,(ox,oy) in enumerate([(0,0),(44,0),(0,24)]):
                rows[y+oy][x+ox]=m.hexcell(s.cell(li,25,y))
    # Copy whole native switch and tally mark, including shape and overhead art.
    for sx,sy,dx,dy in [(16,7,39,19),(23,10,37,5)]:
        for li,(ox,oy) in enumerate([(0,0),(44,0),(0,24)]):
            rows[dy+oy][dx+ox]=m.hexcell(s.cell(li,sx,sy))
        # Original spots remain inspectable hints, not duplicate release/evidence.
        word,beh,shape=s.cell(0,sx,sy);rows[sy][sx]=m.hexcell((word,56 if beh==53 else 57,shape))
    def walk(g):return {(x,y) for y in range(24) for x in range(44) if int(g[y][x].split(':')[1],16)==0}
    new={q for q in walk(rows) if q[0]>=26};assert len(new)>100 and af._connected(new),len(new)
    for y in range(48):assert rows[y][90:]==old[y][90:]
    # Protect original ground, except two deliberately reassigned interaction cells and wall opening.
    for y in range(24):
        for x in range(26):
            if (x,y) not in [(16,7),(23,10)]:assert rows[y][x]==old[y][x]
    (p/'map.txt').write_text(lines[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
    (p/'map.s').write_text((p/'map.s').read_text().replace('map_header 0, 0, 56, 48','map_header 0, 0, 88, 48').replace('map_layer 56, 0','map_layer 88, 0'))
    (p/'metatiles.tsv').write_text(m.table_text('top_left:u16\ttop_right:u16\tbottom_left:u16\tbottom_right:u16',b.tables.mt,True))
    (p/'shapes.tsv').write_text(m.table_text((p/'shapes.tsv').read_text().splitlines()[0],b.tables.shapes,False))
    print('new connected ordinary floor cells:',len(new),'rooms:',f.rooms,'edges:',f.edges)
if __name__=='__main__':build()
