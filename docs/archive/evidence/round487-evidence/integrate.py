import pathlib,sys,json,re,shutil
R=pathlib.Path.cwd();O=R.parent/'round487';C=O/'capital-live-candidate';P=R/'games/tbs/src/map/fab_caer_vareth';Q=R/'games/tbs/src/scene';sys.path.insert(0,str(R/'tools/ashfall_devkit/map_factory'));import mapfab as mf
assert not __import__('subprocess').check_output(['git','status','--porcelain']).strip()
for name in ['map.txt','metatiles.tsv','shapes.tsv','tiles_a.png']: shutil.copy2(C/name,P/name)
# Preserve collision under every phase of the existing canopy copy operation. Art in stash remains unchanged.
p=P/'map.txt'; raw=p.read_text().splitlines();rows=[r.split() for r in raw[1:]]
for phase in range(3):
 for dy in range(3):
  for dx in range(3):
   x,y=80+phase*3+dx,100+dy; dest=mf.viewer.hexcell(rows[5+dy][3+dx],True); src=mf.viewer.hexcell(rows[y][x],True); rows[y][x]=mf.hexcell((src[0],dest[1],dest[2]))
p.write_text(raw[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
# Only two capital arrays in shared scene table. Preserve all IDs, triggers, interior return routes.
p=Q/'northroad_scene_tables.inc'; old=p.read_text();text=old
entries=json.loads((C/'report.json').read_text())['entries']
for e in entries:
 i=e['id'];x,z=e['pixel'];h=e['height']
 if i in (1,8,9,10):continue
 pattern=rf'(static struct SceneEntrance sNorthroadCaerVarethEntrances\[\] = \{{.*?\n\{{ {i}, CONDITION_ALWAYS, )\d+, \d+, \d+,'
 text,n=re.subn(pattern,lambda m:m[1]+f'{x}, {h}, {z},',text,count=1,flags=re.S);assert n==1
# first 4 formerly in lower-facing street remain at same x/z, on new raised street; move central resident away from stair mouth.
newpos=[(200,32,344),(728,32,344),(424,32,344),(296,32,344),(568,0,568),(424,0,568),(216,0,568),(360,0,568),(136,32,120),(168,32,152),(552,32,152),(680,32,120)]
m=re.search(r'(static struct ActorTemplate sNorthroadCaerVarethActors\[\] = \{)(.*?)(\n\};)',text,re.S);i=[0]
def rep(q):
 x,y,z=newpos[i[0]];i[0]+=1;y=0;return f'PIXELS({x}), PIXELS({y}), PIXELS({z})'
body=re.sub(r'PIXELS\(\d+\), PIXELS\(\d+\), PIXELS\(\d+\)',rep,m[2]);assert i[0]==12;text=text[:m.start()]+m[1]+body+m[3]+text[m.end():];p.write_text(text)
# Coordinate only capital-local runtime dependencies, not shared mechanics.
def edit(name,pairs):
 p=Q/name;t=p.read_text()
 for a,b in pairs:assert a in t,(name,a);t=t.replace(a,b)
 p.write_text(t)
edit('caer_vareth_resident_runtime.inc',[('PIXELS(CV_RESIDENT_DAY),0,','PIXELS(CV_RESIDENT_DAY),PIXELS(32),'),('PIXELS(CV_RESIDENT_HOME),0,','PIXELS(CV_RESIDENT_HOME),PIXELS(32),')])
edit('caer_vareth_ripple.inc',[('CV_RIPPLE_Z 72','CV_RIPPLE_Z 104')]);edit('caer_vareth_sound.inc',[('CV_SOUND_Z 72','CV_SOUND_Z 104')]);edit('caer_vareth_smoke.inc',[('CV_SMOKE_Z 216','CV_SMOKE_Z 248')]);edit('caer_vareth_particle_runtime.inc',[('PIXELS(CV_SMOKE_X),PIXELS(4),','PIXELS(CV_SMOKE_X),PIXELS(36),'),('PIXELS(CV_RIPPLE_X),0,','PIXELS(CV_RIPPLE_X),PIXELS(32),')]);edit('caer_vareth_reactive_vegetation.inc',[('leader->z.part.pixel-(z*16+28)','leader->z.part.pixel-(z*16+28+(i==0?32:0))')]);edit('caer_vareth_square_event.inc',[('? 112 : 160, 88)','? 112 : 160, 120)'),('PIXELS(128), 1','PIXELS(160), 1'),('136, 88)','136, 120)')])
# Eventforge plan rebinds actor and camera coordinates. Preserve existing choreography around generated base.
e=json.loads((R/'docs/round342-evidence/Square-event.json').read_text());e['scene']='SceneId_NorthroadCaerVareth';e['beats'][0]['camera']=[152,160]
for k,v in e['staging']['positions'].items():v[1]+=32
# Safe world rect uses updated actor-space coordinates; screen projection unchanged. Camera now 16px further south than old R342.
for v in e['staging']['speaker_safe_rects'].values():v[1]+=32;v[3]+=32
(O/'square-event.json').write_text(json.dumps(e,indent=2)+'\n')
