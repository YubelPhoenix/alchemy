"""Caer Vareth lower civic arcade: local live-map authoring, no shared changes."""
import json,sys,collections, pathlib
from pathlib import Path
R=Path.cwd(); O=Path('/mnt/data/r550');sys.path.insert(0,str(R/'tools/ashfall_devkit/map_factory'))
import mapfab as mf, assetforge as af, sim
S=mf.Source.get('fab_caer_vareth'); D=mf.Source.get('map_119'); W,H=S.W,S.H
P=R/'games/tbs/src/map/fab_caer_vareth'; original=mf.parse_grid((P/'map.txt').read_text(),W,H)
t=mf.Tables(S,existing=(S.d['mt'],S.d['shapes'])); b=mf.Builder.__new__(mf.Builder);b.primary=S;b.tables=t;b.composite=False;b.comp=None;b.elev=0;b.seed=550
b.spec=dict(label='CaerVarethR550',entrances=[dict(id=i,x=x//16,y=z//16) for i,(x,z) in enumerate([(88,584),(104,360),(248,360),(472,360),(584,360),(744,328),(104,552),(248,536),(472,552),(744,520)],1)],settlement_review=dict(entry_id=1,edge_exits=[]))
b.m=mf.Model(W,H,t,[a[0] for a in original]);b.m.layers=[a.copy() for a in original];b.m.solid=[c[1]==255 for c in original[0]]
base=mf.reachability(b);before=mf.composition(b)
lib=O/'civic-arcade.tsv';lib.write_text((R/'tools/ashfall_devkit/map_factory/prefabs/stucco.tsv').read_text()+'\nprefab\tcivic_arch\tmap_119\t17\t27\t4\t3\tarchitecture,arcade\t\t0\tNative arch and columns, transparent layers only\n')
b.lib=mf.Library(str(lib));sec=dict(name='lower_civic_arcade');review=af.donor_review(dict(source='map_119',origin=[17,27],w=4,h=3,cells=[],overhead=[]));
# Confirm actual indexed pixels and colors of every nontransparent donor tile.
for li in (1,2):
 for y in range(27,30):
  for x in range(17,21):
   c=D.cell(li,x,y)
   if D.transparent(li,c[0]&4095):continue
   for word in D.d['mt'][c[0]&4095]:
    a=D.d['header'][7+li]*512+(word&1023);q=S.d['header'][7+li]*512+(word&1023);v=mf.viewer.tile_pixels(D.d['art'],a,word)
    assert v==mf.viewer.tile_pixels(S.d['art'],q,word)
    assert all(D.d['palette'][(word>>12)*16+i]==S.d['palette'][(word>>12)*16+i] for i in v if i)
# Place the freestanding arch in the lower central boulevard. The center retains a 32px corridor.
for y in range(27,30):
 for x in range(23,27):
  assert original[0][y*W+x][1:]==(0,0)
  assert all(S.transparent(li,original[li][y*W+x][0]&4095) for li in (1,2))
b.op_overlay(sec,(0,0,W,H),0,dict(prefab='civic_arch',at=[23,27],layers=[1,2]),b.rng(sec,0))
# Upper-layer donor heights are irrelevant to the new flat location; retain live attributes.
for li in (1,2):
 for y in range(27,30):
  for x in range(23,27):
   k=y*W+x; b.m.layers[li][k]=(b.m.layers[li][k][0],*original[li][k][1:])
t.shapes=t.shapes[:len(S.d['shapes'])];t.shape_index={r:i for i,r in enumerate(t.shapes)}
for x in (23,26): b._collide(x,29,behavior=mf.MB_WALL,solid=True)
# Add a lower west courtyard path: connect the market-side lot to the main approach,
# preserving the shop, its awning and every existing collision/height. Use existing
# paving's native border pieces, not a new tile palette or a repeated furniture stamp.
# Full 4-cell strip with a left turn at the south and taper at the north.
path={(x,y) for y in range(27,32) for x in (20,21,22)} | {(x,y) for y in (30,31,32) for x in (19,20)}
# Keep a grass pocket by the shop and make the paving join the boulevard.
for x,y in sorted(path):
 k=y*W+x;_,beh,shape=original[0][k]
 assert beh==0 and shape==0
 assert all(S.transparent(li,original[li][k][0]&4095) for li in (1,2))
 if x==min(a for a,z in path if z==y):
  # The left border comes from the live lower street, including a staggered transition.
  p=original[0][(26+y%2)*W+23][0]
 elif y==27:
  # Top edge of the current southern approach, with an opening into the main road.
  p=original[0][33*W+19][0]
 else:p=original[0][(26+y%2)*W+(24+(x%2))][0]
 b.m.put(0,x,y,(p,beh,shape),(sec['name'],1,'native_courtyard'))
# Exact change audit. Exits and all original height shapes preserved. Only two new collision cells.
changed=[(li,x,y) for li in range(3) for y in range(H) for x in range(W) if original[li][y*W+x]!=b.m.layers[li][y*W+x]]
assert {(x,y) for y in range(H) for x in range(W) if original[0][y*W+x][1:]!=b.m.layers[0][y*W+x][1:]}=={(23,29),(26,29)}
assert collections.Counter(c[1] for c in original[0] if 1<=c[1]<=239)==collections.Counter(c[1] for c in b.m.layers[0] if 1<=c[1]<=239)
rep=mf.reachability(b);assert rep['status']=='passed',rep
fm=mf.FabMap(b);seen,_=sim.reach(fm,[(5,36)]);assert {(24,28),(24,29),(24,30),(25,29),(20,30),(21,28)}<=seen
# Preserve all grid entries outside visible three windows, including animation stashes.
raw=(P/'map.txt').read_text().splitlines();rows=[r.split() for r in raw[1:]]
for li,x,y in changed:rows[y+(H if li==2 else 0)][x+(W if li==1 else 0)]=mf.hexcell(b.m.layers[li][y*W+x])
C=O/'candidate';C.mkdir(exist_ok=True)
(C/'map.txt').write_text(raw[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
(C/'metatiles.tsv').write_text(mf.table_text((P/'metatiles.tsv').read_text().splitlines()[0],t.mt,True))
assert t.shapes==[tuple(r) for r in S.d['shapes']]
receipt=dict(before=base,after=rep,composition_before=before,composition_after=mf.composition(b),changes=changed,collision_changes=[[23,29],[26,29]],donor_review=review,metatiles_added=len(t.mt)-len(S.d['mt']),no_shape_or_palette_changes=True)
(O/'geometry.json').write_text(json.dumps(receipt,indent=2)+'\n')
mf.render(b,path=O/'candidate-preview.png',scale=1)
print('changed',len(changed),'reach',base['reachable_cells'],rep['reachable_cells'],'metatiles',receipt['metatiles_added'])
