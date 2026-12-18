"""Detached regional atmosphere authoring, deterministic preview, resource allocation.
No runtime registration. Estimates are authored budgets, not measured GBA load.
"""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import math
import re
import subprocess
import sys
from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit'))
import atmosphereforge as base

# Each family has explicit rendering ownership; no unrestricted overlay or global tint.
FAMILIES={
 'window':'lighting','lantern':'lighting','shadow':'lighting','light_shaft':'lighting','bioluminescence':'lighting',
 'reflection':'fieldfx','ripple':'fieldfx','footprint':'fieldfx','dust':'fieldfx','grass':'fieldfx','psynergy':'fieldfx',
 'smoke':'life','ember':'life','leaf':'life','firefly':'life','bird':'life','butterfly':'life','fish':'life','animal':'life','machinery':'life','vegetation':'life',
 'rain':'weather','mist':'weather','wind':'weather','parallax':'depth','heat':'depth','distortion':'depth',
 'routine':'worldstate','quest_visual':'worldstate','soundscape':'audio','battle_ambience':'battle',
}
RES=('obj','tiles','palette','blend','audio','work')
# Deliberately conservative detached incremental budgets, not total hardware capacities.
MAX={'obj':24,'tiles':128,'palette':32,'blend':1,'audio':1,'work':120}
POLICIES={'outdoor','interior','permanent_night','special_battle','ordinary_battle'}
TRIGGERS={'ambient','walk','water','psynergy','event','quest','battle'}

def need(ok,msg):
    if not ok: raise ValueError(msg)

def integer(v,lo,hi):return type(v) is int and lo<=v<=hi

def phase_grade(phase):
    """30-minute authored phase, 60 engine ticks/sec. Continuous RGB555 grade."""
    need(integer(phase,0,107999),'phase out of range')
    if phase<10800:return 256-phase*256//10800
    if phase<64800:return 0
    if phase<75600:return (phase-64800)*256//10800
    return 256

def blend_level(a,b,t,duration):
    need(integer(duration,1,3600) and integer(t,0,duration),'bad transition')
    # Bounded integer smoothstep, endpoint exact.
    q=t*256//duration; w=q*q*(768-2*q)//65536
    return (a*(256-w)+b*w+128)//256

def clock_grade(policy,phase):
    return 256 if policy=='permanent_night' else phase_grade(phase) if policy in ('outdoor','ordinary_battle') else 0

def _symbols(root):
    flags=set(re.findall(r'^#define\s+(FLAG_\w+)\b',(root/'games/tbs/include/flags.h').read_text(),re.M))
    songs=set(re.findall(r'^#define\s+(SE_\w+)\s+\d+',(root/'games/tbs/include/songs.h').read_text(),re.M))
    return flags,songs

def validate(plan,root=ROOT,bounds=None):
    need(plan.get('schema')==2,'schema 2 required'); need(plan.get('policy') in POLICIES,'invalid scene policy')
    need(isinstance(plan.get('id'),str) and re.fullmatch(r'[a-z0-9_-]+',plan['id']),'invalid profile id')
    need(isinstance(plan.get('map'),str) and re.fullmatch(r'[a-zA-Z0-9_]+(?:@\d+)?',plan['map']),'invalid native map ref')
    need(plan.get('ownership')=='detached','production renderer registration is not authorized by authoring')
    need(plan.get('clock')==('cycle' if plan['policy'] in ('outdoor','ordinary_battle') else 'fixed'),'clock policy mismatch')
    if 'nythera' in plan['map'].lower():need(plan['policy']=='permanent_night','Nythera must remain permanently dark')
    budget=plan.get('budget',{});need(set(budget)==set(RES) and all(integer(budget[k],0,MAX[k]) for k in RES),'invalid incremental budgets')
    flags,songs=_symbols(root);seen=set()
    need(isinstance(plan.get('effects'),list) and len(plan['effects'])<=64,'effect list exceeds authoring budget')
    for e in plan['effects']:
        ident=e.get('id');kind=e.get('kind');need(isinstance(ident,str) and re.fullmatch(r'[a-z0-9_-]+',ident) and ident not in seen,'duplicate or invalid effect id');seen.add(ident)
        need(kind in FAMILIES,'unknown effect family');need(e.get('trigger') in TRIGGERS,'unknown trigger')
        need(e.get('layer') in ('ground','behind_actors','field_palette','audio','battle_background'),'unsafe layer')
        need(e.get('blocks_player') is False,'ambient effect must never block gameplay')
        need(integer(e.get('priority'),0,100) and integer(e.get('count'),1,24),'invalid priority/count')
        need(integer(e.get('radius'),1,160) and integer(e.get('transition_frames'),1,3600),'invalid radius/transition')
        need(isinstance(e.get('at'),list) and len(e['at'])==2 and all(integer(v,0,2047) for v in e['at']),'invalid map placement')
        if bounds:need(e['at'][0]<bounds[0] and e['at'][1]<bounds[1],f'{ident}: outside native map')
        need(isinstance(e.get('phases'),list) and e['phases'] and set(e['phases'])<=set(('dawn','day','dusk','night','fixed')),'invalid phases')
        need(integer(e.get('intensity'),0,255),'invalid intensity')
        need(isinstance(e.get('rgb'),list) and len(e['rgb'])==3 and all(integer(c,0,248) and c%8==0 for c in e['rgb']),'RGB555 color required')
        need(set(e.get('cost',{}))==set(RES) and all(integer(e['cost'][k],0,MAX[k]) for k in RES) and e['cost']['work']>0,'invalid cost vector')
        family=FAMILIES[kind]
        if family not in ('audio','battle') and e['layer'] in ('ground','behind_actors'):need(e['cost']['obj']>=1,'drawable effects must reserve a sprite slot')
        if e['layer']=='field_palette':need(family in ('lighting','weather','depth','worldstate') and e['cost']['palette']>=1,'palette owner missing')
        if family=='audio':need(e['layer']=='audio' and e.get('song') in songs and e['cost']['audio']==1,'native SE soundscape only')
        else:need(e['layer']!='audio' and 'song' not in e and e['cost']['audio']==0,'audio owner mismatch')
        if family=='battle':need(plan['policy']=='ordinary_battle' and e['layer']=='battle_background','ordinary battles only')
        else:need(e['layer']!='battle_background','battle owner mismatch')
        if plan['policy']=='special_battle':need(False,'special superboss backgrounds are immutable')
        if kind in ('reflection','ripple','footprint','dust','grass'):need(e['layer']=='ground','field reactions stay below actors')
        if kind=='quest_visual' or e['trigger']=='quest':need(e.get('flag') in flags,'quest effect needs existing flag')
        if 'flag' in e:need(e['flag'] in flags,'unknown persistent flag')
        if e['trigger']=='event':need(isinstance(e.get('event'),str) and re.fullmatch(r'[A-Za-z0-9]+_[A-Za-z0-9_]+',e['event']),'event cue needs a named Eventforge plan')
        if kind=='routine':need('actor' in e and re.fullmatch(r'ACTOR_\w+',e['actor']) and isinstance(e.get('route'),list) and len(e['route'])>=2,'routine requires actor and route');need(all(isinstance(p,list) and len(p)==2 and all(integer(v,0,2047) for v in p) for p in e['route']),'invalid routine route')
        if kind=='routine' and bounds:need(all(p[0]<bounds[0] and p[1]<bounds[1] for p in e['route']),'routine leaves map')
        if e['trigger']=='ambient':need('event' not in e,'ambient cue cannot reference event')
    need(plan.get('artistic_review') not in ('accepted','native_pass'),'authoring cannot assert acceptance')
    return plan

def phase_name(phase,policy):
    if policy=='permanent_night':return 'night'
    if policy not in ('outdoor','ordinary_battle'):return 'fixed'
    return 'dawn' if phase<10800 else 'day' if phase<64800 else 'dusk' if phase<75600 else 'night'

def govern(plan,phase,flags=(),events=(),triggers=(),load='normal',owner='ambient',camera=None):
    """Deterministic bounded allocation, ambient yields to script/UI/battle transitions.
    Drops counts, not essential gameplay or authored actors. Does not allocate a real OAM slot.
    """
    need(integer(phase,0,107999),'phase out of range');need(load in ('normal','strained','critical'),'bad governor load');need(owner in ('ambient','script','ui','transition'),'bad renderer owner')
    budget={k:(v if load=='normal' else v//2 if load=='strained' else 0) for k,v in plan['budget'].items()}
    if owner!='ambient':budget={k:0 for k in RES}
    remaining=dict(budget);active=[];dropped=[];phase_id=phase_name(phase,plan['policy'])
    for e in sorted(plan['effects'],key=lambda x:(-x['priority'],x['id'])):
        if phase_id not in e['phases'] or e.get('flag') and e['flag'] not in flags or e['trigger']=='event' and e['event'] not in events or e['trigger'] not in ('ambient','event','quest') and e['trigger'] not in triggers:continue
        if camera is not None:
            x,y,w,h=camera;r=e['radius'];a,b=e['at']
            if not (x-r<=a<x+w+r and y-r<=b<y+h+r):continue
        count=e['count'] if owner=='ambient' and load!='critical' else 0
        for k in RES:
            if e['cost'][k]:count=min(count,remaining[k]//e['cost'][k])
        if count:
            active.append({'id':e['id'],'kind':e['kind'],'count':count,'priority':e['priority']})
            for k in RES:remaining[k]-=count*e['cost'][k]
        if count<e['count']:dropped.append({'id':e['id'],'requested':e['count'],'granted':count,'reason':'budget or renderer ownership'})
    return dict(phase=phase_id,grade=clock_grade(plan['policy'],phase),owner=owner,load=load,active=active,dropped=dropped,budget=budget,used={k:budget[k]-remaining[k] for k in RES},remaining=remaining,status='static_budget_only')

def preview(plan,out,root=ROOT):
    """Map-backed placement preview, not a GBA renderer. Shapes are symbolic guides."""
    source=base.m.Source.get(plan['map']);p=base.m.project();im,missing=p.render(source.row)
    need(not missing and not source.d['issues'],'native map dependencies unresolved')
    validate(plan,root,im.size);out.mkdir(parents=True,exist_ok=False)
    im.save(out/'Map.png');results=[]
    for label,phase in [('dawn',5400),('day',30000),('dusk',70200),('night',90000)]:
        variants=[]
        for load in ('normal','strained','critical'):
            variants.append(govern(plan,phase,load=load))
        results.extend(variants)
        a=variants[0];canvas=im.convert('RGBA');overlay=Image.new('RGBA',canvas.size);draw=ImageDraw.Draw(overlay)
        active={e['id']:e['count'] for e in a['active']}
        for e in plan['effects']:
            if e['id'] not in active:continue
            x,y=e['at'];r=e['radius'];c=tuple(e['rgb']);alpha=min(120,e['intensity']//2)
            if FAMILIES[e['kind']] in ('lighting','weather','depth'):draw.ellipse((x-r,y-r,x+r,y+r),fill=(*c,alpha),outline=(*c,220))
            else:
                for i in range(active[e['id']]):
                    # deterministic preview positions, not runtime particle behavior
                    ang=(i*2.39996323);px=x+round(math.cos(ang)*r*i/max(1,active[e['id']]));py=y+round(math.sin(ang)*r*i/max(1,active[e['id']]))
                    draw.rectangle((px-1,py-1,px+1,py+1),fill=(*c,220))
            draw.text((x+4,y-8),e['id'],fill=(255,255,255,255),stroke_width=1,stroke_fill=(0,0,0,255))
        Image.alpha_composite(canvas,overlay).save(out/f'{label.title()}-Placement.png')
    # Source map inventory and resource estimates are explicit. Existing map assets untouched.
    receipt=dict(status='detached_static_pass',profile=plan['id'],map=plan['map'],map_row=source.row,bounds=list(im.size),clock_enabled_source=bool(re.search(r'^#define ASHFALL_DAY_NIGHT 1$',(root/'games/tbs/include/ashfall_day_night.h').read_text(),re.M)),dependencies=source.d['dependencies'],allocations=results,owners=[govern(plan,70200,owner=x) for x in ('script','ui','transition')],runtime_status='not_registered',native_status='unverified',preview_scope='symbolic placement overlay on real source map; not native rendering',profile_sha256=hashlib.sha256(json.dumps(plan,sort_keys=True).encode()).hexdigest())
    (out/'Profile.json').write_text(json.dumps(plan,indent=2)+'\n');(out/'Receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');editor(plan,out);return receipt

def editor(plan,out):
    # Local offline editor: map click selects anchor, JSON import/export, no source writes.
    data=json.dumps(plan).replace('<','\\u003c')
    html='''<!doctype html><meta charset="utf-8"><title>Atmosphereforge placement editor</title><style>body{font:15px system-ui;background:#18202a;color:#eee;margin:20px}main{display:flex;gap:20px;align-items:start;flex-wrap:wrap}canvas{max-width:100%;height:auto;image-rendering:pixelated;border:1px solid #718095;cursor:crosshair}textarea{width:420px;max-width:90vw;height:480px;background:#0d131b;color:#ddd;padding:12px}button,select{padding:8px;margin:4px}small{color:#bbc6d2}</style><h1>Atmosphereforge — placement editor</h1><p>Detached authoring only. Map positions and symbolic effect radii, not native rendering. Export and run <code>atmosphereforge.py profile</code> to validate.</p><main><div><select id="effect"></select><button id="export">Export profile</button><button id="apply">Apply JSON edits</button><p><small>Choose an effect then click its new location.</small></p><canvas id="map"></canvas></div><textarea id="json" spellcheck="false"></textarea></main><p id="status"></p><script>let profile=PROFILE;const sel=document.getElementById('effect'),c=document.getElementById('map'),g=c.getContext('2d'),ta=document.getElementById('json'),status=document.getElementById('status'),im=new Image();function sync(){let old=sel.value;sel.replaceChildren(...profile.effects.map(e=>new Option(e.id,e.id)));if(profile.effects.some(e=>e.id===old))sel.value=old;ta.value=JSON.stringify(profile,null,2);draw()}function draw(){if(!im.complete||!im.naturalWidth)return;g.drawImage(im,0,0);for(const e of profile.effects){g.beginPath();g.strokeStyle=e.id===sel.value?'#fff':'#ffc45c';g.arc(...e.at,e.radius,0,Math.PI*2);g.stroke();g.fillStyle='#fff';g.fillText(e.id,e.at[0]+4,e.at[1]-4)}}im.onload=()=>{c.width=im.naturalWidth;c.height=im.naturalHeight;sync()};im.src='Map.png';sel.onchange=draw;c.onclick=ev=>{let e=profile.effects.find(e=>e.id===sel.value);if(!e)return;let r=c.getBoundingClientRect();e.at=[Math.floor((ev.clientX-r.left)*c.width/r.width),Math.floor((ev.clientY-r.top)*c.height/r.height)];sync()};document.getElementById('apply').onclick=()=>{try{let p=JSON.parse(ta.value);if(!Array.isArray(p.effects)||p.effects.some(e=>typeof e.id!=='string'||!Array.isArray(e.at)||e.at.length!==2||!e.at.every(Number.isFinite)||!Number.isFinite(e.radius)||e.radius<1))throw Error('Invalid placement');profile=p;sync();status.textContent='Edited; CLI validation required.'}catch(e){status.textContent=e.message}};document.getElementById('export').onclick=()=>{const u=URL.createObjectURL(new Blob([JSON.stringify(profile,null,2)+'\\n'],{type:'application/json'}));const a=document.createElement('a');a.href=u;a.download=profile.id+'.json';a.click();URL.revokeObjectURL(u)};</script>'''.replace('PROFILE',data,1)
    (out/'Editor.html').write_text(html)

def event_bind(plan,paths,root=ROOT):
    """Check named atmosphere cues against real Eventforge plans. A separate
    renderer integration is required; Eventforge C is not patched here."""
    plans={};receipts=[]
    for path in paths:
        path=path.resolve();ev=json.loads(path.read_text());name=ev['name']
        need(name not in plans,'duplicate Eventforge cue plan');plans[name]=ev
        runs=[]
        for op in ('check','c'):
            r=subprocess.run([sys.executable,str(root/'tools/ashfall_devkit/scene/eventforge.py'),op,str(path)],cwd=root,capture_output=True,text=True,timeout=60)
            runs.append(dict(op=op,returncode=r.returncode,stdout=r.stdout,stderr=r.stderr))
            if r.returncode:break
        receipts.append(dict(name=name,path=str(path.relative_to(root)),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),commands=runs))
    errors=[];bindings=[]
    for e in plan['effects']:
        if e['trigger']!='event':continue
        ev=plans.get(e['event'])
        if not ev:errors.append(f"{e['id']}: missing named Eventforge plan");continue
        r=next(r for r in receipts if r['name']==e['event'])
        if any(c['returncode'] for c in r['commands']):errors.append(f"{e['id']}: Eventforge validation failed");continue
        # map aliases are not guessed. Explicitly require the same authored map reference.
        if ev.get('map') not in (plan['map'],base.m.Source.get(plan['map']).labels[0]):errors.append(f"{e['id']}: map identity differs or is unbound");continue
        bindings.append(dict(effect=e['id'],event=e['event'],transition_frames=e['transition_frames'],status='detached_cue_contract'))
    return dict(status='failed' if errors else 'detached_static_pass',bindings=bindings,errors=errors,eventforge=receipts,runtime_status='not_registered')

def compile_profile(plan,out,root=ROOT):
    """Export deterministic C89 descriptors for the detached allocator. The
    renderer adapter must supply visibility, flags, triggers, and real budget.
    No game registration and no automatic source writes."""
    src=base.m.Source.get(plan['map']);validate(plan,root,(src.W*16,src.H*16))
    out.mkdir(parents=True,exist_ok=False)
    flag_ids=dict(re.findall(r'^#define\s+(FLAG_\w+)\s+(0x[0-9a-fA-F]+|[0-9]+)\b',(root/'games/tbs/include/flags.h').read_text(),re.M))
    songs=dict(re.findall(r'^#define\s+(SE_\w+)\s+([0-9]+)\b',(root/'games/tbs/include/songs.h').read_text(),re.M))
    phase_ids={v:i for i,v in enumerate(('dawn','day','dusk','night','fixed'))};trigger_ids={v:i for i,v in enumerate(sorted(TRIGGERS))};kind_ids={v:i for i,v in enumerate(sorted(FAMILIES))};layer_ids={v:i for i,v in enumerate(('ground','behind_actors','field_palette','audio','battle_background'))}
    rows=sorted(plan['effects'],key=lambda x:x['id']);lines=['/* Detached profile, NOT registered in game. */','#ifndef AF_PROFILE_DATA_H','#define AF_PROFILE_DATA_H','#include "governor.h"','struct AfPlacement { unsigned short x,y,radius,transition,flag,song,rgb; unsigned char kind,layer,trigger,phases,intensity; const char *event,*actor; };',f'#define AF_PROFILE_COUNT {len(rows)}',f'#define AF_PROFILE_MAP_ROW {src.row}', 'static const unsigned short afBudget[6] = {'+','.join(str(plan['budget'][k]) for k in RES)+'};','static const struct AfDemand afDemands[AF_PROFILE_COUNT ? AF_PROFILE_COUNT : 1] = {']
    for e in rows:lines.append('  {'+f"{e['count']},{e['priority']},0,"+'{'+','.join(str(e['cost'][k]) for k in RES)+'}}, /* '+e['id']+' */')
    if not rows:lines.append('  {0,0,0,{0,0,0,0,0,0}},')
    lines.extend(['};','static const struct AfPlacement afPlacements[AF_PROFILE_COUNT ? AF_PROFILE_COUNT : 1] = {'])
    for e in rows:
        flag=flag_ids.get(e.get('flag'), '65535');song=songs.get(e.get('song'),'65535')
        need('flag' not in e or flag!='65535','flag requires numeric definition for compiled descriptor')
        vals=[*e['at'],e['radius'],e['transition_frames'],flag,song,base.rgb555(e['rgb']),kind_ids[e['kind']],layer_ids[e['layer']],trigger_ids[e['trigger']],sum(1<<phase_ids[x] for x in set(e['phases'])),e['intensity']]
        lines.append('  {'+','.join(map(str,vals))+','+json.dumps(e.get('event',''))+','+json.dumps(e.get('actor',''))+'}, /* '+e['id']+' */')
    if not rows:lines.append('  {0,0,0,0,65535,65535,0,0,0,0,0,0,"",""},')
    lines.extend(['};','#endif','']);(out/'Profile.h').write_text('\n'.join(lines));(out/'governor.h').write_bytes((Path(__file__).parent/'governor.h').read_bytes())
    receipt=dict(status='detached_static_pass',profile=plan['id'],map_row=src.row,ids=[e['id'] for e in rows],kind_ids=kind_ids,phase_ids=phase_ids,layer_ids=layer_ids,trigger_ids=trigger_ids,files={n:hashlib.sha256((out/n).read_bytes()).hexdigest() for n in ('Profile.h','governor.h')},runtime_status='not_registered',uncompiled_fields=['routine route; retained in Profile.json for adapter and collision review'],native_status='unverified')
    (out/'Profile.json').write_text(json.dumps(plan,indent=2)+'\n');(out/'Receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');return receipt

def native_gate(receipts,rom_hash,elf_hash):
    """Fail closed on mismatched build, failed diagnostics or missing coverage.
    Receipts must come from native harness; this cannot authenticate a fabricated receipt.
    """
    required={'day','night','dawn','dusk','menu','save_reload','scene_transfer','script_tint','actor_ui','ordinary_battle','special_battle'};observed=set();errors=[]
    need(all(isinstance(h,str) and re.fullmatch(r'[0-9a-f]{64}',h) for h in (rom_hash,elf_hash)),'exact ROM and ELF hashes required')
    for r in receipts:
        label=r.get('case') or r.get('scenario','unknown')
        if r.get('rom_sha256')!=rom_hash or r.get('elf_sha256')!=elf_hash:errors.append(f'{label}: exact build mismatch');continue
        if r.get('ok') is not True:errors.append(f'{label}: native diagnostic failed');continue
        sample=r.get('performance_sample',{});e=sample.get('emulated_frames');n=sample.get('engine_frames')
        if type(e) is not int or type(n) is not int or e<600 or n!=e or sample.get('threshold_pass') is not True:errors.append(f'{label}: frame budget not demonstrated');continue
        if label in required:observed.add(label)
    missing=sorted(required-observed)
    return dict(status='blocked' if errors or missing else 'native_receipts_pass',errors=errors,missing=missing,observed=sorted(observed),visual_acceptance='not_evaluated')

def main(argv):
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('command',choices=['profile','preview','govern','native-gate','event-bind','compile']);p.add_argument('plan',type=Path);p.add_argument('--out',type=Path);p.add_argument('--phase',type=int,default=30000);p.add_argument('--flag',action='append',default=[]);p.add_argument('--event',action='append',default=[]);p.add_argument('--trigger',action='append',default=[]);p.add_argument('--load',choices=['normal','strained','critical'],default='normal');p.add_argument('--owner',choices=['ambient','script','ui','transition'],default='ambient');p.add_argument('--event-plan',type=Path,action='append',default=[]);p.add_argument('--rom-hash');p.add_argument('--elf-hash');a=p.parse_args(argv)
    try:
        plan=json.loads(a.plan.read_text())
        if a.command=='native-gate':r=native_gate(plan if isinstance(plan,list) else [plan],a.rom_hash,a.elf_hash)
        else:
            validate(plan)
            if a.command=='event-bind':r=event_bind(plan,a.event_plan)
            elif a.command=='compile':
                need(a.out is not None,'compile requires --out directory');r=compile_profile(plan,a.out)
            elif a.command=='preview':
                need(a.out is not None,'preview requires --out directory');r=preview(plan,a.out)
            elif a.command=='govern':r=govern(plan,a.phase,a.flag,a.event,a.trigger,a.load,a.owner)
            else:
                src=base.m.Source.get(plan['map']);validate(plan,bounds=(src.W*16,src.H*16));r=dict(status='detached_static_pass',profile=plan['id'],families=sorted({FAMILIES[e['kind']] for e in plan['effects']}),effects=len(plan['effects']),native_status='unverified',runtime_status='not_registered')
    except (ValueError,OSError,KeyError,TypeError,subprocess.SubprocessError) as e:r=dict(status='failed',errors=[str(e)])
    print(json.dumps(r,indent=2));return int(r['status'] in ('failed','blocked'))
