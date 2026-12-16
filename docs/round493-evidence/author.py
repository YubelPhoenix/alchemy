"""Blackmere raised civic court, native masonry and adapted Parish stair art.
Run from R492 source; outputs a detached candidate and append-only art resources.
"""
import pathlib,sys,json,collections
from PIL import Image
R=pathlib.Path.cwd();O=R.parent/'round493';sys.path[:0]=[str(R/'tools/ashfall_devkit/map_factory'),str(R/'tools/qa/collision')]
import mapfab as mf, assetforge as af, core,sim,townforge
from gaol_native_masonry import paint
S=mf.Source.get('map_editor_blackmere');W,H=S.W,S.H;P=R/'games/tbs/src/map/map_editor_blackmere';C=O/'candidate';C.mkdir(exist_ok=True)
original=[[S.cell(li,x,y) for y in range(H) for x in range(W)] for li in range(3)]
t=mf.Tables(S,existing=(S.d['mt'],S.d['shapes']));b=mf.Builder.__new__(mf.Builder);b.primary=S;b.tables=t;b.composite=False;b.comp=None;b.spec=dict(label='BlackmereR493');b.m=mf.Model(W,H,t,[a[0] for a in original]);b.m.layers=[a.copy() for a in original];b.elev=0;b.seed=493
# Existing local stone wall and paving; stair imagery from Parish's native donor.
D=mf.Source.get('map_editor_parishexterior')
receipts=[]
for src,name,org,w,h in [(S,'stone-wall',[10,0],2,1),(S,'blue-tree',[8,10],2,4),(S,'bench',[6,12],1,1),(S,'gate-cap',[12,23],1,1),(D,'stone-stair',[8,13],2,2)]:
 receipts.append(dict(name=name,review=af.donor_review(dict(source=src.ref,origin=org,w=w,h=h,cells=[],overhead=[]))))
(O/'donor-review.json').write_text(json.dumps(receipts,indent=2))
# A two-row native stone stair is reduced to one row for a 16px rise; adapt its
# grayscale shades to the existing Blackmere masonry palette without changing it.
img=Image.new('RGBA',(32,32))
for y in range(2):
 for x in range(2):
  for li in range(3): img.alpha_composite(paint(D.d,li,D.d['mt'][D.cell(li,8+x,13+y)[0]&4095]),(16*x,16*y))
img=img.resize((32,16),Image.Resampling.NEAREST);img.save(O/'adapted-stair.png')
palette=S.d['palette'][9*16:10*16]; usable=range(1,16)
# Protect all existing metatiles, including unused strip resources and animated slots.
busy={base*512+(w&1023) for r in S.d['mt'] for w in r for base in (0,2)};busy.update(512+i for i in S.d['animationInventory']['destinationTiles'])
slots=iter(i for i in range(512,1024) if i not in busy);sheet=Image.open(P/'tiles_a.png').copy();stored={}
def pack(im):
 words=[]
 for k in range(4):
  ox,oy=k%2*8,k//2*8;pix=[]
  for r,g,bb,a in im.crop((ox,oy,ox+8,oy+8)).getdata():
   v=(2*r+4*g+bb)//7; rgb=(v*.68+8,v*.65+8,v*.60+8);pix.append(min(usable,key=lambda i:sum((palette[i][j]-rgb[j])**2 for j in range(3))))
  px=tuple(pix)
  if px not in stored:
   slot=next(slots);stored[px]=slot;z=slot-512;tile=Image.new('P',(8,8));tile.putdata(px);sheet.paste(tile,(z%32*8,z//32*8))
  words.append(9<<12|stored[px])
 row=tuple(words);i=t.mt_index.get(row)
 if i is None:i=len(t.mt);t.mt.append(row);t.mt_index[row]=i
 return i
stairs=[pack(img.crop((x*16,0,x*16+16,16))) for x in range(2)];sheet.save(C/'tiles_a.png')
# Source renderer must see the candidate's new tile art. Preserve the actual original data.
lib=O/'native.tsv';lib.write_text('prefab\tstairs\tmap_editor_blackmere\t14\t8\t2\t1\tstairs,terrace\t\t0\n');b.lib=mf.Library(str(lib),mixed=True)
def idx(x,y):return y*W+x
def old(li,x,y):return original[li][idx(x,y)]
def get(li,x,y):return b.m.layers[li][idx(x,y)]
def put(li,x,y,c):b.m.layers[li][idx(x,y)]=c
def art(li,x,y,p):_,be,sh=get(li,x,y);put(li,x,y,(p,be,sh))
def ground(x,y,be,sh,p=None):a=get(0,x,y);put(0,x,y,(a[0] if p is None else p,be,sh))
def floor(x,y):return 906+(13*x+7*y+x*y%5)%6
def clear(x,y,p=3):art(0,x,y,p);art(1,x,y,26);art(2,x,y,26)
# West civic court. Leave the north frontage, west bypass, lower south road and
# depot / family-house footprints untouched. Picture occupies one row north of ground.
for y in range(10,14):
 for x in range(2,12):clear(x,y,3);ground(x,y,0,0)
# South row at y=13 is the retaining face; the floor above is y=10..12.
for y in range(10,13):
 for x in range(2,11):clear(x,y,floor(x,y));ground(x,y,0,17)
# Keep a dark masonry lip to communicate the northern and lateral drop.
# Ground-height mismatch blocks stepping down; explicit solid edge on x2 and x10.
for y in range(10,13):
 for x in (2,10):ground(x,y,255,17);art(1,x,y,807 if x==2 else 807|0x1000)
# South stairs use actual Map Factory collision op and native adapted two-column art.
for x in range(2,11):ground(x,13,255,0);art(0,x,13,3);art(1,x,13,805+(x%2));art(2,x,13,26)
b.op_terrace({'name':'raised-civic-court'},(0,0,W,H),0,dict(height=2,edge_y=13,x0=2,x1=11,stairs=[7],ramp_rows=1,treads=[0,1]),b.rng({'name':'raised-civic-court'},0))
for x,mid in zip((7,8),stairs):art(0,x,13,mid);art(1,x,13,26);art(2,x,13,26)
for x in (7,8,9,10):clear(x,14,floor(x,14));ground(x,14,0,0)
# North edge is a height discontinuity, not an invisible fence; place its picture
# on the raised deck's north row, leaving the lower house frontage unchanged.
# Replant one complete blue tree in unused northeastern corner (not the door path).
for y in range(4):
 for x in range(2):
  for li in range(3):art(li,27+x,1+y,old(li,8+x,10+y)[0])
  ground(27+x,1+y,255,0)
# Bring a bench and planter to the upper court (picture one row above collision base).
art(1,4,10,old(1,6,12)[0]);ground(4,11,255,17)
art(1,9,10,old(1,10,14)[0]);ground(9,11,255,17)
# Close two untriggered gate-edge cells with visible native cap posts. Original trigger positions stay.
for x,src in [(13,12),(16,17)]:
 for li in range(3):art(li,x,23,old(li,src,23)[0])
 ground(x,23,255,0)
for x in (12,17):art(1,x,23,805+(x%2))
# Existing stock strip and all event triggers remain exact.
oldtr=collections.Counter(c[1] for c in original[0] if 1<=c[1]<=239);newtr=collections.Counter(c[1] for c in b.m.layers[0] if 1<=c[1]<=239);assert oldtr==newtr
entries=[]
for i,e in enumerate(next(r for r in json.loads((R/'docs/round484-evidence/exterior-reach.json').read_text()) if r['row']==216)['entries'],1):
 x,z=e['pixel'];entries.append(dict(id=i,x=x//16,y=z//16,pixel=[x,z],height=e['height']))
b.spec['entrances']=entries;b.spec['settlement_review']=dict(entry_id=1,edge_exits=[dict(cell=[x,23],id=1) for x in (14,15)])
fm=mf.FabMap(b);seen,_=sim.reach(fm,[(14,22)],strict=True); heights=collections.Counter(fm.cell(x,y)['shape_def'][1]*8 for x,y in seen if fm.cell(x,y)['shape_def'][0]&15==0)
report=mf.reachability(b);print('reach',report,'heights',heights,flush=True)
raw=(P/'map.txt').read_text().splitlines();rows=[r.split() for r in raw[1:]]
for li in range(3):
 ox,oy=S.offs[li]
 for y in range(H):
  for x in range(W):
   if get(li,x,y)!=original[li][idx(x,y)]:rows[y+oy][x+ox]=mf.hexcell(get(li,x,y))
(C/'map.txt').write_text(raw[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
for name,rows_,hex_ in [('metatiles.tsv',t.mt,True),('shapes.tsv',t.shapes,False)]:(C/name).write_text(mf.table_text((P/name).read_text().splitlines()[0],rows_,hex_))
(C/'report.json').write_text(json.dumps(dict(reach=report,heights=heights,entries=entries,trigger_ids=oldtr,changes=[sum(a!=c for a,c in zip(original[i],b.m.layers[i])) for i in range(3)],new_stair_tiles=sorted(stored.values())),indent=2)+'\n')
for y in range(9,16):print(y,[(x,get(0,x,y)[1:],(x,y) in seen) for x in range(1,13)])
for x in (7,8):print("probe",x,sim.walk(fm,x*16+8,14*16+8,12,32),sim.edge(fm,x,14,"N"))
assert report['status']=='passed' and not report['settlement']['undeclared_open_edges'] and not report['settlement']['unreachable_entrances'] and not report['unreachable_triggers'];assert heights[16]>0
assert townforge.connected_public_ground(seen,set(),{(14,22)})
