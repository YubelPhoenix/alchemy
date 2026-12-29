import sys,json,copy
from pathlib import Path
R=Path.cwd();sys.path.insert(0,str(R/'tools/ashfall_devkit/map_factory'));sys.path.insert(0,str(R/'tools/qa/collision'))
import mapfab as mf, assetforge as af, sim
D=Path('games/tbs/src/map/fab_caer_vareth');E=Path('/mnt/data/r333-capital');sp=mf.load_spec(Path('docs/round263-evidence/candidate.json')); actual=mf.parse_grid((D/'map.txt').read_text(),52,38); tab=mf.read_tables(D)
old=mf.Builder(sp,existing_tables=tab);old.build()
assert all((old.tables.mt[a[0]&4095],a[1:])==(old.tables.mt[c[0]&4095],c[1:]) for li in range(3) for a,c in zip(actual[li],old.m.layers[li]))
old.m.layers=copy.deepcopy(actual);mf.render(old,path=E/'Before.png')
sp2=copy.deepcopy(sp)
for sec in sp2['sections']:
 for op in sec['ops']:
  if op['op']=='scatter':op['count']=0
b=mf.Builder(sp2,existing_tables=tab);b.build();oldrects=[p for p in old.m.placements if p['prefab']=='palm'];allowed={(x,y) for p in oldrects for y in range(p['y'],p['y']+p['h']) for x in range(p['x'],p['x']+p['w'])}
print('old partial palms',oldrects)
# Retain exact source words everywhere except cells altered by removal of old palm donors.
for li in range(3):
 for i,(a,c) in enumerate(zip(actual[li],b.m.layers[li])):
  if (b.tables.mt[a[0]&4095],a[1:])==(b.tables.mt[c[0]&4095],c[1:]):b.m.layers[li][i]=a
  else:
   assert (i%52,i//52) in allowed,(li,i%52,i//52,a,c)
   if li==0:
    # newly opened lawn cells use the same verified seamless grass donor as R263.
    grass=b.tables.adopt(mf.Source.get('map_119'),mf.Source.get('map_119').cell(0,0,0),0)[0]
    b.m.layers[li][i]=((a[0]&0xf000)|(grass&4095),c[1],c[2])
# guard old actor/door anchors and route cells, including all scene paths.
prop=next(p for sec in json.load(open('docs/round322-evidence/Landscape-Spec.json'))['sections'] for op in sec['ops'] for p in op.get('props',[]) if p['name']=='complete_tolbi_palm');print('donor',af.verify_outdoor(prop)); records=[]
# Zone around formerly cropped trees; avoid shifting door/civic talk coordinates.
for rect,focus in [((9,0,11,7),(15,4)),((17,0,7,7),(21,4)),((28,2,12,10),(32,7)),((34,23,6,9),(37,28)),((42,21,10,7),(46,24))]:
 try:
  rr=af.furnish_outdoor(b,[prop],rect,0,1,seed=333,owner=('capital-gardens',0,'palm'),focus=focus,radius=5)
  records+=rr; print('placed',rr[0]['at'])
 except mf.FabError as ex:print('refused',rect,ex)
assert len(records)>=3
before,_=sim.reach(mf.FabMap(old),[(5,36)]);after,_=sim.reach(mf.FabMap(b),[(5,36)])
anchors={(n['x'],n['y']) for n in sp['entrances']+sp['npcs']}; assert anchors<=after,(anchors-after)
print('reach before after',len(before),len(after),'lost',sorted(before-after),'gained',sorted(after-before))
assert all((x,y) in {(r['at'][0]+dx,r['at'][1]+dy) for r in records for dx,dy in r['solid']} for x,y in before-after)
assert b.tables.shapes==old.tables.shapes
mf.render(b,path=E/'After.png')
(E/'Placements.json').write_text(json.dumps({'removed':oldrects,'placed':records,'reachable_before':len(before),'reachable_after':len(after),'lost':sorted(before-after),'gained':sorted(after-before)},indent=2))
# preserve source outside the three layer windows too (existing grid text uses same packed windows)
fill=b.tables.adopt(b.primary,mf.resolve_fill(b.primary)[0],0)
(E/'map.txt').write_text(mf.grid_text(b.m,fill));(E/'metatiles.tsv').write_text(mf.table_text((D/'metatiles.tsv').read_text().splitlines()[0],b.tables.mt,True))
