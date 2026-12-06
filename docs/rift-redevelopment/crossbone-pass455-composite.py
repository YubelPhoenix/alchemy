"""Rebuild the Pass454 Crossbone using Map Factory's native composite tile packer.
Preserve the active map's collision, triggers, actor coordinates and dimensions. Deliberately
retain its blend script. The donor fragments are visual only, not new explorable worlds.
Run on the pinned base before changing the map's registry.
"""
import collections, json, pathlib, subprocess, sys
sys.path.insert(0,'tools/ashfall_devkit/map_factory')
import mapfab, composite
from types import SimpleNamespace
p=pathlib.Path('games/tbs/src/map/map_191')
for n in ('map.s','map.txt','metatiles.tsv','shapes.tsv'):
    assert (p/n).read_bytes()==subprocess.check_output(['git','show','b1aab8b888:'+str(p/n)])
s=mapfab.Source.get('map_191'); k=mapfab.Source.get('map_093'); d=mapfab.Source.get('map_106')
# Tint donor fragments only; original Rift palette remains exact. Quantize to GBA colour steps.
for src in (k,d):
    def shade(rgb):
        r,g,b=rgb; l=(r*3+g*6+b)//10
        return tuple(max(0,min(248,round((0.55*v+0.19*l+shift)/8)*8)) for v,shift in zip((r,g,b),(0,4,12)))
    src.d['palette']=[shade(rgb) if i%16 else tuple(rgb) for i,rgb in enumerate(src.d['palette'])]
c=composite.Composite(); t=mapfab.Tables(s,comp=c)
# Preserve original shape indices byte-for-byte, including unused entries.
t.shapes=[tuple(r) for r in s.d['shapes']]; t.shape_index={r:i for i,r in enumerate(t.shapes)}
# Paving and timber fragments are irregular and terminate in stone rather than replacing whole rooms.
# Only unoccupied flat floor cells are eligible. Original wall, statue, trace and door art is retained.
patches=[('paving',k,[(6,8,7,2),(5,10,7,2),(7,12,5,2),(8,14,2,1)],(6,16,4,2)),
         ('timber',d,[(25,7,8,2),(26,9,7,2),(28,11,5,2),(28,13,3,2)],(22,14,2,2)),
         ('paving',k,[(5,26,6,2),(6,28,5,2),(9,30,3,1)],(6,16,4,2)),
         ('timber',d,[(26,26,7,2),(27,28,7,2),(29,30,3,1)],(22,14,2,2))]
protected={(10,8),(29,7)} # trace actor cells
changes={};counts=collections.Counter()
for name,src,rects,(sx,sy,sw,sh) in patches:
    for ax,ay,w,h in rects:
        for y in range(ay,ay+h):
            for x in range(ax,ax+w):
                orig=s.cell(0,x,y)
                if orig!=(14,0,0) or (x,y) in protected or s.cell(1,x,y)[0]!=0 or s.cell(2,x,y)[0]!=0: continue
                donor=src.cell(0,sx+x%sw,sy+y%sh)
                # Imported art only: no foreign search triggers, elevation, or collision bits.
                changes[(x,y)]=(src,donor);counts[name]+=1
# Fractured street facade and dock mooring silhouette occupy ONLY existing blocked wall cells.
# Full three-layer source art, no foreign interactions and no new doors. Keep the original actors and exits.
architecture={}
for name,src,(dx,dy),(sx,sy,w,h) in [
    ('street_facade',k,(6,0),(2,7,4,5)),
    ('mooring_fragment',d,(30,0),(26,16,2,4)),
    ('cargo_fragment',d,(33,2),(22,12,2,2))]:
    for yy in range(h):
        for xx in range(w):
            x,y=dx+xx,dy+yy
            assert s.cell(0,x,y)[1]==255,(name,x,y)
            for li in range(3): architecture[(li,x,y)]=(src,src.cell(li,sx+xx,sy+yy))
            counts[name]+=1
layers=[]
for li in range(3):
    out=[]
    for y in range(s.H):
        for x in range(s.W):
            orig=s.cell(li,x,y)
            if (li,x,y) in architecture or (li==0 and (x,y) in changes):
                src,donor=architecture[(li,x,y)] if (li,x,y) in architecture else changes[x,y]
                new=t.adopt(src,donor,li)
                out.append(((orig[0]&0xf000)|(new[0]&0xfff),orig[1],orig[2]))
            else:
                new=t.adopt(s,orig,li);out.append((new[0],orig[1],orig[2]))
    layers.append(out)
# The inherited Rift blend targets overhead BG1. Move opaque imported roof pixels
# to BG2, where the base map's solid walls are rendered, without altering behavior.
def mtidx(row):
    row=tuple(row)
    i=t.mt_index.get(row)
    if i is None:
        i=len(t.mt); t.mt.append(row); t.mt_index[row]=i
    return i
blank=mtidx((0,0,0,0))
for y in range(3):
    for x in range(6,10):
        idx=y*s.W+x; a,b=layers[1][idx],layers[2][idx]
        r1=t.mt[a[0]&4095]; r2=t.mt[b[0]&4095]
        assert not any(u and v for u,v in zip(r1,r2)), (x,y,r1,r2)
        layers[1][idx]=((a[0]&0xf000)|mtidx([v or u for u,v in zip(r1,r2)]),a[1],a[2])
        layers[2][idx]=((b[0]&0xf000)|blank,b[1],b[2])
# Include the original fill before finalizing.
fill=t.adopt(s,(0,0,0),0)
t.finalize(layers); fill=(t.fill_remap[fill[0]&0xfff],0,0)
for li in range(3):
    for y in range(s.H):
        for x in range(s.W):
            a=s.cell(li,x,y);b=layers[li][y*s.W+x]
            assert a[1:]==b[1:] and a[0]&0xf000==b[0]&0xf000
assert counts['paving']>20 and counts['timber']>20
report=c.report(); assert report['unresolved_tile_words']==0 and report['rows_beyond_map_palette']==0, report
(p/'map.txt').write_text(mapfab.grid_text(SimpleNamespace(W=s.W,H=s.H,layers=layers),fill))
(p/'metatiles.tsv').write_text(mapfab.table_text((p/'metatiles.tsv').read_text().splitlines()[0],t.mt,True))
c.write(p)
# Freeze donor animation at imported first frames until native destination remapping is verified.
(p/'tileset_anims.tsv').unlink(missing_ok=True)
# Existing palette ID is local to Crossbone; four new sheets use appended resources.
a=(p/'map.s').read_text().replace('3, 1, 1, 0, 2, 2, 0, 0','3, 1, 1, 1, 1, 1, 0, 0').replace('games/tbs/src/graphics/tileset/palettes/pal_umbral_cross.gbapal.lz','games/tbs/src/map/map_191/palette.gbapal.lz')
# Composite remaps any animations it actually uses. Do not retain obsolete shared animation tile indices.
if (p/'tileset_anims.tsv').exists():
    a=a.replace('games/tbs/src/map/map_054/tileset_anims.script.lz','games/tbs/src/map/map_191/tileset_anims.script.lz')
else:
    a=a.replace('map_offset Field_Map191, .LField_Map191_ANIMATION','map_offset Field_Map191').replace('.LField_Map191_ANIMATION:\n\t.incbin "games/tbs/src/map/map_054/tileset_anims.script.lz"\n\t.balign 4, 0\n','')
for letter in 'ABCD':
    a+=f'\t.global Tileset_UmbralCrossComposite{letter}\nTileset_UmbralCrossComposite{letter}:\n\t.incbin "{p}/tiles_{letter.lower()}.4bpp.mtf"\n\t.balign 4, 0\n'
(p/'map.s').write_text(a)
print(json.dumps({'base':'b1aab8b888','fragments':dict(counts),'all_layer_collision_and_high_bits_preserved':True,'budget':report},indent=2))
