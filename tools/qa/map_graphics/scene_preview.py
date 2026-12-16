"""Read-only, explicitly selected scene-grid scenarios; not a scene interpreter."""
import hashlib
import json
import re

# Each operation is normalized to (kind, source x/y, width/height, destination x/y).
# All coordinates are absolute cells in the shared 128 x 128 RAM grid.
LIMIT=128

def copy_rect(cells, op):
    kind,sx,sy,w,h,dx,dy=op
    if kind not in ('indices','attributes','cells') or any(type(n) is not int for n in (sx,sy,w,h,dx,dy)) or not (1<=w<=LIMIT and 1<=h<=LIMIT and 0<=sx<=LIMIT-w and 0<=dx<=LIMIT-w and 0<=sy<=LIMIT-h and 0<=dy<=LIMIT-h):
        raise ValueError('Unsupported rectangle operation or bounds')
    if len(cells)!=LIMIT*LIMIT: raise ValueError('Invalid scene grid size')
    # The engine reads and writes forward, not a snapshot/memmove: overlaps propagate.
    for y in range(h):
        for x in range(w):
            a=(sy+y)*LIMIT+sx+x;b=(dy+y)*LIMIT+dx+x
            sp,sb,ss=cells[a];dp,db,ds=cells[b]
            if kind=='indices': cells[b]=((dp&0xf000)|(sp&0xfff),db,ds)
            elif kind=='attributes': cells[b]=((dp&0xfff)|(sp&0xf000),sb,ss)
            else: cells[b]=cells[a]

# Deliberately narrow source contract, generated from the supplied checkout.
SOURCE_HASHES = {'games/tbs/include/event_layer.h': '9737b5089c7870aff4c2e1c8b0a0f4a5263671c1869e23b36b3b11b0ac91df6e', 'games/tbs/src/field/field/map_grid.c': '319a5751d022c5a74ba12de0eecef5b2484dab00de8c65992fa5ffdd7e32456b', 'games/tbs/src/scene/altin.c': 'e3ae5732d7451941a3aa4672d8a8a7bb1c6e6881926a55c5f5884741aa22b4ef', 'games/tbs/src/scene/lunpa.c': 'e8eeeb2bdf7ef65defdb6bdb0ca16d7eda24aa0d78397f4847f2b14cac1e228c', 'games/tbs/src/scene/sol_sanctum_statue.c': 'b55bb062dccc733f5e0d2eeb6ed14a9dfca79d7ce4a7323af45a0abc613d9f53', 'games/tbs/src/scene/vault.c': 'a48c0dbda2536d18a65dd260a21e9e6b6ba3c1458122a78dc50b4fb06fde35bb'}
# id, scene, name, source file, operations. Each is a conditional alternative
# starting from the source grid; no assertion that the save flags actually hold.
GRID_HASHES = {'SolSanctumStatue': 'a0c60abc40e2e62f9f74bb2227ab3f363cc9d1a3f3021181d4ca5f757c649666', 'Vault': 'c98446eee7e4658b17cb9c74dd588713205934435bbab59fedcdbb89ce1786f6', 'Altin': 'a075bfb46e193c565e6f6931dcf5db09bb8db02aaa2937f6004804987474b7f0', 'Lunpa': '7f4e32710b9946d592757a62e07b6a9ca1b879184880929c2aeb04517f847f33'}
SCENARIOS=[]
def add(id,scene,name,file,ops):
    SCENARIOS.append(dict(id=id,scene=scene,name=name,file=file,steps=[(0,op) for op in ops],duration=0))
def I(sx,sy,dx,dy,w,h):return ('indices',sx,sy,w,h,dx,dy)
def A(sx,sy,w,h,dx,dy):return ('attributes',sx,sy,w,h,dx,dy)
def C(sx,sy,w,h,dx,dy):return ('cells',sx,sy,w,h,dx,dy)
for suffix,title,src in [('full','Full water (default branch)',None),('once','Water dropped once',(0,64)),('twice','Water dropped twice',(64,0)),('drained','Water drained',(64,32))]:
    ops=[A(0,32,32,32,0,0)] if src is None else [I(*src,0,32,32,32),A(*src,32,32,0,0)]
    add('altin-'+suffix,'Altin',title,'altin.c',ops+[A(0,33,4,3,20,41)])
add('lunpa-hidden','Lunpa','Hide secrets — grid writes only','lunpa.c',[C(38,38,1,1,46,4),A(37,37,3,3,13,3),A(37,37,1,1,14,2),A(8,16,1,1,7,16),C(32,42,3,2,1,15)])
add('lunpa-frost','Lunpa','Frozen puddle — collision writes only','lunpa.c',[A(17,4,1,1,14,4),A(15,3,1,1,15,4),A(15,3,1,1,13,4)])
left=I(0,59,15,38,4,3);right=I(4,59,17,38,4,3);center=I(8,60,17,39,2,2)
add('sol-left','SolSanctumStatue','Left beam active — grid writes','sol_sanctum_statue.c',[left])
add('sol-right','SolSanctumStatue','Right beam active — grid writes','sol_sanctum_statue.c',[right])
add('sol-both','SolSanctumStatue','Both beams active — grid writes','sol_sanctum_statue.c',[I(0,28,17,8,2,1),left,right,center,A(0,0,2,1,17,8)])
add('sol-center','SolSanctumStatue','Center statue moved — grid writes','sol_sanctum_statue.c',[left,right,center,A(0,1,2,1,17,7)])
VAULT=[('GemOwnersHouse',56,19),('ChildsHouse',50,18),('Inn',44,17),('ItemShop',54,13),('WeaponAndArmorShop',49,10),('MayorsHouse',38,6),('Jail',35,9)]

# Pass21 reviewed both complete source snapshots; the water initialization and
# layout-copy routines are unchanged between them. Other revisions fail closed.
ADDITIONAL_AUDITED_SOURCE_HASHES = {
    'games/tbs/src/scene/altin.c': {
        'f726775c5a14984de92dc6581c7bfe7ad449c9284a8448df29fc547fc918e491',
        '85dec12e7253c1d390f9f6ed2e72b20f105081cb1faae2a6a745faa768c66b1b',
    },
}

def verify_source(project,file):
    path='games/tbs/src/scene/'+file if '/' not in file else file
    data=project.path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() not in ({SOURCE_HASHES.get(path)} | ADDITIONAL_AUDITED_SOURCE_HASHES.get(path,set())):
        raise ValueError('Scene preview source differs from audited snapshot: '+path)
    return data.decode('utf-8')

def vault_steps(text,symbol,dx,dy):
    match=re.search(r'\bu16\s+'+re.escape(symbol)+r'\[\]\s*=\s*\{([^}]+)\};',text)
    if not match:raise ValueError('Missing sequence '+symbol)
    if not re.search(r'MapGrid_PlayMetatileCopySequence\(\s*'+re.escape(symbol)+rf'\s*,\s*{dx}\s*,\s*{dy}\s*\)',text):raise ValueError('Sequence destination mismatch')
    parts=[v.strip() for v in match[1].strip().splitlines() if v.strip()];steps=[];t=0
    if not parts or parts.pop()!='MAPGRID_ANIMATION_STEPS_END,':raise ValueError('Missing end marker')
    for p in parts:
        m=re.fullmatch(r'MAPGRID_ANIMATION_STEP\((\d+),\s*(\d+),\s*(\d+),\s*(\d+),\s*(\d+)\),',p)
        if not m:raise ValueError('Unsupported sequence command '+p)
        sx,sy,w,h,delay=map(int,m.groups());steps.append((t,I(sx,sy,dx,dy,w,h)));t+=delay
    return steps,t

def choices(scenes):
    results=[{k:s[k] for k in ('id','name','scene','duration')} for s in SCENARIOS if s['scene'] in scenes]
    if 'Vault' in scenes:
        results.extend(dict(id='vault-'+symbol,name=symbol+' door opening (isolated sequence)',scene='Vault',duration=8) for symbol,_,_ in VAULT)
    return results

def apply(project,d,id,tick):
    if type(tick) is not int or not 0<=tick<=600:raise ValueError('Invalid scene elapsed frame')
    options={s['id']:s for s in choices(d['scenes'])}
    if id not in options:raise ValueError('Scene scenario not available on this map row')
    if hashlib.sha256(json.dumps(d['cells'],separators=(',',':')).encode()).hexdigest()!=GRID_HASHES[options[id]['scene']]:raise ValueError('Scene grid differs from audited layout')
    for path in ('games/tbs/include/event_layer.h','games/tbs/src/field/field/map_grid.c'):
        verify_source(project,path)
    if id.startswith('vault-'):
        symbol,dx,dy=next(v for v in VAULT if 'vault-'+v[0]==id);file='vault.c';text=verify_source(project,file)
        steps,duration=vault_steps(text,'gVault_'+symbol+'DoorCells',dx,dy)
    else:
        s=next(s for s in SCENARIOS if s['id']==id);file=s['file'];verify_source(project,file);steps=s['steps'];duration=s['duration']
    cells=list(d['cells']);applied=[]
    for t,op in steps:
        if t<=tick:copy_rect(cells,op);applied.append(dict(frame=t,operation=op))
    if any(p&4095>=len(d['mt']) or z>=len(d['shapes']) for p,b,z in cells):raise ValueError('Scenario references unavailable metatile or shape')
    changed=[i for i,(a,b) in enumerate(zip(d['cells'],cells)) if a!=b]
    return dict(d,cells=cells),dict(scenario=id,scene=options[id]['scene'],name=options[id]['name'],source='games/tbs/src/scene/'+file,elapsedFrames=tick,sequenceDuration=duration,applied=applied,changedCells=len(changed),changedMetatiles=sum((d['cells'][i][0]&4095)!=(cells[i][0]&4095) for i in changed),changedAttributes=sum((d['cells'][i][0]>>12,*d['cells'][i][1:])!=(cells[i][0]>>12,*cells[i][1:]) for i in changed),assumption='Conditional grid-only snapshot from initial source. No actors, flags, prior events, scene execution, camera screen updates, or timed tasks. Not a gameplay state or editing operation.')
