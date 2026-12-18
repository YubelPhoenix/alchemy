"""Read-only native cinematic replay for a single English TBS field diagnostic.

Uses a recorded Campaignforge controller route, exact ROM/ELF/save identities,
source-pinned FieldWork/Actor/Sprite/Window offsets, and decoded RGB checkpoints.
Sprite geometry is candidate geometry, not pixel segmentation or visibility proof.
"""
import argparse
from copy import deepcopy
import hashlib
import json
import math
from pathlib import Path
import struct
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'tools/ashfall_devkit/runner'))
sys.path.insert(0, str(ROOT / 'tools/qa'))
from ashfall_runner import Run, validate_replay_route, nm
from headless.headless_driver import HeadlessSession, host_path
from visual_pixels import pixel_hash
from narrative.catalogue import parse_po
from shot_review import intersects, contains
from native_obj_pixels import (sample_masks, summarize_masks, review_masks, refine_rectangles,
                               stage_contract_problems, review_stage_intervals)
import native_continuity

SCREEN = [0, 0, 240, 160]
SIZES = (((8,8),(16,16),(32,32),(64,64)),
         ((16,8),(32,8),(32,16),(64,32)),
         ((8,16),(8,32),(16,32),(32,64)))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def ptr_ok(p, size):
    return 0x02000000 <= p and p + size <= 0x02040000


def u32(data, offset=0):
    return struct.unpack_from('<I', data, offset)[0]


def xyz(data):
    return [v / 65536 for v in struct.unpack_from('<iii', data, 8)]


def sprite_rect(a0, a1):
    shape, size = a0 >> 14, a1 >> 14
    affine = (a0 >> 8) & 3
    if shape == 3 or affine == 2:
        return None
    w, h = SIZES[shape][size]
    if affine == 3:
        w *= 2; h *= 2
    x, y = a1 & 511, a0 & 255
    if x >= 256: x -= 512
    if y >= 160: y -= 256
    return [x, y, x + w, y + h]


def matching_oam_slots(attrs, oam):
    if len(oam) != 1024:
        raise ValueError('full OAM snapshot required')
    return [i//8 for i in range(0,len(oam),8) if struct.unpack_from('<3H',oam,i)==tuple(attrs)]


def mark_shared_oam(actors):
    """One unique hardware slot cannot establish two different actor identities."""
    owners={}
    for name,a in actors.items():
        if a and a.get('oam_matches')==1:
            owners.setdefault(a['oam_slots'][0],[]).append(name)
    for names in owners.values():
        if len(names)>1:
            for name in names: actors[name]['oam_identity_conflict']=sorted(n for n in names if n!=name)


def render_context(bus, sym):
    """Read queued OAM only if the source's frame scratch is still owned.

    This is temporal diagnostic evidence, not a substitute for hardware masks.
    WaitFrames builds slot 52, sets gFrameRenderPending, then the VBlank handler
    copies the buffer and clears pending; a later frame can update software
    sprites before hardware OAM is replaced. Never assign a queued mask.
    """
    names=('gFrameRenderPending','gTasksRunning','gOamCopyEnabled','gHeapSlots')
    if any(n not in sym for n in names): return {'status':'unavailable'},None
    pending,tasks,copy=(bus.read(sym[n],1)[0] for n in names[:3])
    info=dict(status='observed',pending=pending,tasks_running=tasks,copy_enabled=copy,
              vcount=int.from_bytes(bus.read(0x04000006,2),'little'))
    if pending!=1 or tasks or copy!=1: return info,None
    p=u32(bus.read(sym['gHeapSlots']+52*4,4))
    if not (ptr_ok(p,1024) or 0x03000000<=p<=0x03008000-1024) or p%4:
        info['queued_status']='invalid_scratch';return info,None
    info['queued_status']='observed'
    return info,bus.read(p,1024)


def actor(bus, p, oam):
    if not p: return None
    if not ptr_ok(p, 0x70): raise ValueError('invalid native actor pointer')
    raw = bus.read(p, 0x70)
    out = dict(xyz=xyz(raw), facing=struct.unpack_from('<H',raw,6)[0], kind=raw[0x54]&15)
    # struct Actor (include/actor.h): velocity 0x24, speedLimit 0x30, target 0x38, paused 0x5b.
    target=struct.unpack_from('<iii',raw,0x38)
    out.update(velocity=[v/65536 for v in struct.unpack_from('<iii',raw,0x24)],
               speed_limit=struct.unpack_from('<i',raw,0x30)[0]/65536, paused=raw[0x5b],
               target=None if target[0]==-2**31 else [v/65536 for v in target])
    sp = u32(raw,0x50)
    if out['kind'] == 1 and (ptr_ok(sp,0x38) or 0x03000000 <= sp <= 0x03008000-0x38):
        data = bus.read(sp,0x38)
        attrs = struct.unpack_from('<3H',data,4)
        slots=matching_oam_slots(attrs,oam)
        out.update(oam_attrs=list(attrs), sprite_rect=sprite_rect(*attrs[:2]), sprite_size=list(data[0x20:0x22]),
                   oam_matches=len(slots),oam_slots=slots)
        # Sprite.lastNo and Sprite.entries[0] are source-pinned in animspr.h.
        # Facing-only changes are not a walk cycle: record frameBase as well.
        anim = u32(data, 0x28)
        if ptr_ok(anim, 0x18) or 0x03000000 <= anim <= 0x03008000 - 0x18:
            layer = bus.read(anim, 0x18)
            if layer[4] and layer[22] != 255 and layer[23] != 255:
                out['animation'] = dict(number=data[0x24], resource=struct.unpack_from('<h',layer)[0],
                                        frame=layer[22], base=layer[23], timer=struct.unpack_from('<H',layer,2)[0])
    return out


def window(bus, p, work):
    # WindowWork.windows: exact pool membership, not arbitrary pointer reads.
    if not ptr_ok(work, 0x620) or not work+0x500 <= p < work+0x620 or (p-work-0x500)%0x24:
        return None
    raw=bus.read(p,0x24)
    w,h,x,y,opened,anim,state,flags,frame=struct.unpack_from('<9H',raw,8)
    if not flags or not opened or not w or not h or x+w>30 or y+h>20:
        return None
    return dict(rect=[8*x,8*y,8*(x+w),8*(y+h)],state=state,frame=frame,flags=flags)


def event_running(bus,sym):
    """FLAG_FIELD_HANDLING_REQUESTS: the field sets it while a trigger's event runs."""
    f=native_continuity.EVENT_FLAG
    return bool(bus.read(sym['gGameFlagBytes']+f//8,1)[0]>>(f&7)&1) if 'gGameFlagBytes' in sym else None


def sample(session,sym,actor_ids):
    bus=session.gdb()
    fw=u32(bus.read(sym['gFieldWork'],4))
    if not ptr_ok(fw,0x200): raise ValueError('not a live field scene')
    raw=bus.read(fw,0x200)
    oam=bus.read(0x07000000,1024)
    camera=u32(raw,0x1e0)
    if not ptr_ok(camera,0x70): raise ValueError('invalid native camera pointer')
    ww=u32(bus.read(sym['gWindowWork'],4))
    mw=window(bus,u32(raw,0x1f8),ww)
    printers=[]
    if ptr_ok(ww,0x698):
        for i in range(3):
            p=u32(bus.read(ww+0x620+0x28*i,4))
            win=window(bus,p,ww)
            if win is not None and win['state']==0:
                printers.append(dict(win,pointer=p))
    # Active printer is a stronger observation than a stale FieldWork handle.
    # Only use a unique typing window. A completed live handle is separate.
    typing=printers[0] if len(printers)==1 else None
    live_windows=[w for i in range(8) if (w:=window(bus,ww+0x500+i*0x24,ww)) is not None]
    context,queued=render_context(bus,sym)
    context['hardware_sha256']=hashlib.sha256(oam).hexdigest()
    if queued is not None:context['queued_sha256']=hashlib.sha256(queued).hexdigest()
    if 'gVBlankCount' in sym:context['vblank']=u32(bus.read(sym['gVBlankCount'],4))
    actors={name:actor(bus,u32(raw,0x14+4*i),oam) for name,i in actor_ids.items()}
    mark_shared_oam(actors)
    if queued is not None:
        for a in actors.values():
            if a and 'oam_attrs' in a:a['queued_oam_slots']=matching_oam_slots(a['oam_attrs'],queued)
    # FieldMessage_ShowAtActor increments the cursor after typing; this is a
    # candidate for a settled ordinary message only, not a universal message ID.
    return dict(frame=session.frames,scene=struct.unpack('<H',bus.read(sym['gSaveBlock']+0x1c0,2))[0],
                camera_xyz=xyz(bus.read(camera,0x70)),
                camera_limit=struct.unpack_from('<i',bus.read(camera,0x70),0x30)[0]/65536,
                event_running=event_running(bus,sym),
                speaker=u32(raw,0x1f4),next_message=struct.unpack_from('<h',raw,0x1d8)[0],
                message_window=mw,typing_window=typing,live_windows=live_windows,portrait_window=window(bus,u32(raw,0x1fc),ww),
                actors=actors,render_context=context)


def align_hardware_actors(previous, current):
    """Use previous software actor identity only after an exact queued transfer.

    Current coordinates/animation remain software observations. Rectangles and
    masks refer to the displayed OAM; do not infer identity from coincident
    current attributes when the prior queue is known but ambiguous.
    """
    x,y=previous.get('render_context',{}),current.get('render_context',{})
    if (previous.get('scene')!=current.get('scene') or current['frame']!=previous['frame']+1
            or 'vblank' not in x or 'vblank' not in y or (y['vblank']-x['vblank'])%2**32!=1
            or not x.get('queued_sha256') or x['queued_sha256']!=y.get('hardware_sha256')):
        return {'status':'unproven_transfer','resolved':0}
    owners={}
    for name,a in previous['actors'].items():
        if a:
            for slot in a.get('queued_oam_slots',[]): owners.setdefault(slot,[]).append(name)
    resolved=0
    for name,a in current['actors'].items():
        if not a: continue
        old=previous['actors'].get(name) or {}
        slots=old.get('queued_oam_slots',[])
        a['software_oam']={k:a[k] for k in ('oam_attrs','sprite_rect','oam_matches','oam_slots','oam_identity_conflict') if k in a}
        for k in ('oam_attrs','sprite_rect','oam_matches','oam_slots','oam_identity_conflict'): a.pop(k,None)
        a.update(oam_matches=0,oam_slots=[],hardware_identity='unresolved_prior_queue')
        if len(slots)!=1 or owners.get(slots[0])!=[name] or not old.get('oam_attrs'): continue
        attrs=old['oam_attrs']
        a.update(oam_attrs=attrs,sprite_rect=sprite_rect(*attrs[:2]),oam_matches=1,oam_slots=slots,
                 hardware_identity='previous_queue_exact_transfer',hardware_identity_frame=previous['frame'])
        resolved+=1
    return {'status':'exact_transfer','resolved':resolved}


def queued_transfer_summary(samples):
    """Prove buffer equality only across adjacent emulator frames and VBlanks.

    This is not actor-mask recovery: an actor's RAM coordinates or tiles may
    already have advanced, and previous attributes are not current geometry.
    """
    eligible=matches=0; mismatches=[]; skipped=0
    for a,b in zip(samples,samples[1:]):
        x,y=a.get('render_context',{}),b.get('render_context',{})
        if (b['frame']!=a['frame']+1 or 'vblank' not in x or 'vblank' not in y
                or (y['vblank']-x['vblank'])%2**32!=1 or not x.get('queued_sha256')
                or not y.get('hardware_sha256')):
            skipped+=1;continue
        eligible+=1
        if x['queued_sha256']==y['hardware_sha256']:matches+=1
        else:mismatches.append([a['frame'],b['frame']])
    return dict(eligible=eligible,exact_matches=matches,mismatches=mismatches,skipped=skipped,
                scope='consecutive queued/hardware OAM byte equality only; no actor mask acceptance')


def review(plan, entries, samples, ids):
    """Linear say-only proof scope; choice paths require separate contracts."""
    expected=[]
    for i,b in enumerate(plan['beats']):
        if 'ask' in b: raise ValueError('branching plans need a selected path contract')
        if 'say' in b: expected.append((i,entries[b['msg']][0],b['say']))
    results=[]; prev=-1
    for beat,mid,speaker in expected:
        candidates=[s for s in samples if s['frame']>prev and s['speaker']==ids[speaker]
                    and ((s['next_message']==mid and s['typing_window'] and s['typing_window']['frame']==0)
                         or (s['next_message']==mid+1 and not s['typing_window'] and s['message_window'] and s['message_window']['state']==1 and s['message_window']['frame']==0))]
        if not candidates:
            results.append(dict(beat=beat,message=mid,speaker=speaker,status='unobserved')); continue
        # Keep the entire contiguous matching interval, not a single lucky shot.
        s=candidates[-1]; prev=s['frame']; problems=set(); unknown=set(); boxes={}; overlap_frames=[]
        required=set(plan.get('native_visible',[]))|set(plan.get('shots',{}).get('beats',{}).get(str(beat),{}).get('visible',[]))|{speaker}
        for obs in candidates:
            local={}
            for name in sorted(required):
                a=obs['actors'].get(name)
                if not a or not a.get('sprite_rect') or a.get('oam_matches')!=1 or a.get('oam_identity_conflict'):
                    unknown.add(name+': missing or ambiguous OAM match'); continue
                box=a['sprite_rect'];local[name]=box
                if not contains(SCREEN,box): problems.add(name+': sprite rectangle outside viewport')
                for win in obs['live_windows']:
                    if intersects(box,win['rect']): problems.add(name+': rectangle overlaps live window')
            if any(intersects(local[a],local[b]) for a in local for b in local if a<b): overlap_frames.append(obs['frame'])
            if obs is s: boxes=local
        if overlap_frames: unknown.add('principal sprite rectangles intersect; inspect opaque pixels')
        results.append(dict(beat=beat,message=mid,speaker=speaker,frame=prev,boxes=boxes,
                            first_sample=candidates[0]['frame'],last_sample=prev,sample_count=len(candidates),
                            actor_rectangle_overlap_frames=overlap_frames,problems=sorted(problems),unknown=sorted(unknown),
                            status='candidate' if not (problems or unknown) else 'review'))
    return results


def gait_review(samples, contracts):
    """Measure sustained horizontal translation, not mere facing changes.

    Review contiguous movement runs of >=24 frames; boundary idle samples
    do not count as sliding. Gaps, missing resources and short captures are
    explicitly inconclusive. This is gait evidence, not pixel visibility.
    """
    results={}
    for name,c in contracts.items():
        runs=[]; run=[]; problems=[]; unknown=[]
        def finish():
            if not run or run[-1]['frame']-run[0]['frame']<24: return
            # Exclude two boundary samples (start/stop animation may settle).
            interior=run[1:-1]
            anims=[x['actors'][name].get('animation') for x in interior]
            if not anims or any(a is None for a in anims):
                unknown.append('animation unavailable during sustained movement');return
            bases={a['base'] for a in anims if a['number'] in c['walk_animations']}
            if any(a['resource']!=c['resource'] for a in anims):
                problems.append('unexpected sprite resource during motion')
            if any(a['number'] not in c['walk_animations'] for a in anims):
                problems.append('non-walk animation during sustained movement')
            full_cycle=run[-1]['frame']-run[0]['frame']>=c.get('min_cycle_frames',60)
            if len(bases)<2 or (full_cycle and len(bases)<c['min_distinct_poses']):
                problems.append('insufficient distinct walk poses during sustained movement')
            runs.append(dict(first=run[0]['frame'],last=run[-1]['frame'],poses=sorted(bases),full_cycle=full_cycle))
        for a,b in zip(samples,samples[1:]):
            x=a['actors'].get(name);y=b['actors'].get(name)
            delta=b['frame']-a['frame']
            if x and y and math.hypot(x['xyz'][0]-y['xyz'][0],x['xyz'][2]-y['xyz'][2])>=1:
                if not 0<delta<=4:
                    finish();run=[];unknown.append('moving interval sampled too sparsely');continue
                if not run:run=[a]
                run.append(b)
            else:
                finish();run=[]
        finish()
        if not any(r['full_cycle'] for r in runs):unknown.append('no complete cycle-length movement evidence')
        results[name]=dict(status='rejected' if problems else 'unresolved' if unknown else 'candidate',
                           problems=sorted(set(problems)),unknown=sorted(set(unknown)),runs=runs)
    return results


def background_review(samples, beats, principal, background, clearance):
    """World-space proximity candidates during observed dialogue only.
    Visible pixel overlap and artistic distraction still require inspection.
    """
    observed=set(); close=[]; unknown=[]
    for s in samples:
        if not any(b.get('first_sample',-1)<=s['frame']<=b.get('last_sample',-2) for b in beats):continue
        observed.add(s['frame']); actors=s['actors']
        for name in principal:
            a=actors.get(name)
            if not a:unknown.append(name+' missing');continue
            for n in background:
                if n not in actors:unknown.append(n+' not sampled');continue
                b=actors[n]
                if b and math.hypot(a['xyz'][0]-b['xyz'][0],a['xyz'][2]-b['xyz'][2])<clearance:
                    close.append(dict(frame=s['frame'],principal=name,background=n))
    if not observed:unknown.append('no observed dialogue intervals')
    return dict(status='review' if close else 'unresolved' if unknown else 'candidate',
                proximity=close,unknown=sorted(set(unknown)),dialogue_samples=len(observed),clearance_px=clearance)


def capture(args,plan,route,scenario):
    # Reject a declared map that does not match the actual diagnostic scene.
    if plan.get('map'):
        from eventforge import scene_map_problem
        problem=scene_map_problem(plan['map'],scenario['start']['scene'])
        if problem: raise ValueError(problem)
    out=Path(args.out);out.mkdir(parents=True,exist_ok=False)
    ident={k:sha(getattr(args,k)) for k in ('rom','elf','save','plan','route','scenario')}
    scsha=hashlib.sha256(json.dumps(scenario,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    validate_replay_route(route,scenario,dict(scenario_sha256=scsha))
    if route['start'].get('mode')!='diagnostic' or len(route['sessions'])!=1:
        raise ValueError('only single-session seeded diagnostic routes supported')
    sess=route['sessions'][0]
    if (ident['rom'],ident['elf'],ident['save'])!=(route['rom_sha256'],route['elf_sha256'],sess['save_sha256']):
        raise ValueError('exact ROM/ELF/start save required')
    if not 0<=args.first<=args.last<=sess['frames'] or not 1<=args.stride<=60 or args.last-args.first>10800:
        raise ValueError('invalid capture interval')
    ids=json.loads(Path(args.actors).read_text())
    if set(ids)!=set(plan['actors']) or any(type(i)!=int or not 0<=i<66 for i in ids.values()) or len(set(ids.values()))!=len(ids):
        raise ValueError('explicit unique actor bindings required')
    if Path(args.rom).read_bytes()[0xac:0xb0]!=b'AGSE': raise ValueError('English field layout required')
    cuts=plan.get('native_cuts',[])
    if problems:=native_continuity.cut_problems(cuts,ids): raise ValueError('; '.join(problems))
    background=plan.get('native_background',{})
    if not isinstance(background,dict) or any(n in ids and ids[n]!=v for n,v in background.items()) or any(type(i)!=int or not 0<=i<66 for i in background.values()) or len(set(dict(ids,**background).values()))!=len(dict(ids,**background)):
        raise ValueError('invalid background actor bindings')
    stage_intervals=plan.get('native_stage_intervals')
    if 'native_stage_intervals' in plan:
        problems=stage_contract_problems(stage_intervals,set(ids))
        if problems: raise ValueError('; '.join(problems))
        if not getattr(args,'obj_pixels',False): raise ValueError('native stage intervals require --obj-pixels')
        if any(c['first']<args.first or c['last']>args.last for c in stage_intervals):
            raise ValueError('capture must contain every stage interval')
    sym=nm(args.elf)
    entries=parse_po((ROOT/'games/tbs/text/en.po').read_text())
    checkpoints={b['frame']:b['visual_sha256'] for b in route['boundaries'] if 'visual_sha256' in b}
    samples=[]; verified=[]; previous_raw=None
    with HeadlessSession(args.rom,out/'session',args.save) as s:
        pos=0
        frames=sorted(set(range(args.first,args.last+1,args.stride))|{args.last}|set(checkpoints)|
                      {f for c in stage_intervals or [] for f in (c['first'],c['last'])})
        for f in frames:
            pos=s.replay_until(sess['timeline'],f,pos)
            im=s.frame()
            digest=pixel_hash(im)
            if f in checkpoints:
                if digest!=checkpoints[f]: raise ValueError(f'RGB checkpoint divergence at frame {f}')
                verified.append(f)
            if args.first<=f<=args.last:
                obs=sample(s,sym,dict(ids,**background))
                raw_obs=deepcopy(obs)
                if previous_raw is not None:
                    obs['hardware_alignment']=align_hardware_actors(previous_raw,obs)
                previous_raw=raw_obs
                if getattr(args, "obj_pixels", False):
                    obs["obj_pixels"]=summarize_masks(sample_masks(s.gdb(),{n:obs["actors"].get(n) for n in ids}))
                if obs['scene']!=sym[scenario['start']['scene']]: raise ValueError('scene changed during capture')
                path=f'frame-{f:05d}.png';im.save(out/path)
                samples.append(dict(obs,png=path,pixel_sha256=digest))
    results=review(plan,entries,samples,ids)
    obj_review=None
    if getattr(args,"obj_pixels",False):
        obj_review=review_masks(samples,results,plan.get("native_visible",list(ids)),plan.get("shots",{}).get("beats",{}))
        refine_rectangles(results,obj_review)
    source_link=None
    if args.trace:
        tr=json.loads(Path(args.trace).read_text())
        rel=str(Path(args.plan).resolve().relative_to(ROOT))
        expected=[(b['msg'],b['say']) for b in plan['beats'] if 'say' in b]
        linked=[a for a in tr['alignment'] if a['plan']==rel and any(v['status']=='ordered_match' and
                [tuple(x) for x in v['expected']]==expected for v in a['variants'])]
        if not linked: raise ValueError('no matching ordered Narrativeforge source trace')
        inputs=[rel,'games/tbs/text/en.po']+[f'games/tbs/src/scene/{a["scene"]}' for a in linked]
        if any(tr['inputs'].get(p)!=sha(ROOT/p) for p in inputs): raise ValueError('stale trace input')
        source_link=dict(trace_sha256=sha(args.trace),matches=linked,scope='ordered source candidates only')
    motion={}
    for name in ['camera']+list(ids):
        points=[(s['frame'],s['camera_xyz'] if name=='camera' else s['actors'][name]['xyz'] if s['actors'][name] else None) for s in samples]
        motion[name]=dict(observed_distance_px=round(sum(math.dist(p,q) for (_,p),(_,q) in zip(points,points[1:]) if p is not None and q is not None),3),
                          first=points[0],last=points[-1],absent_samples=sum(p is None for _,p in points))

    receipt=dict(identity=ident,actor_bindings_sha256=sha(args.actors),catalogue_sha256=sha(ROOT/'games/tbs/text/en.po'),
                 host_sha256=sha(host_path()),reviewer_sha256=sha(__file__),actors=ids,checkpoints_verified=verified,
                 obj_pixel_review=obj_review,
                 native_stage_intervals=stage_intervals,
                 native_stage_review=review_stage_intervals(samples,stage_intervals) if stage_intervals is not None else None,
                 obj_decoder_sha256=sha(Path(__file__).with_name("native_obj_pixels.py")) if obj_review is not None else None,
                 continuity=native_continuity.review(samples,list(ids),cuts),
                 native_cuts=cuts,
                 continuity_sha256=sha(native_continuity.__file__),
                 motion_review=gait_review(samples,plan.get('native_motion',{})),
                 background_review=background_review(samples,results,plan.get('native_visible',list(ids)),background,plan.get('native_clearance_px',18)) if background else None,
                 interval=[args.first,args.last,args.stride],samples=samples,beats=results,motion=motion,source_link=source_link,
                 queued_transfer=queued_transfer_summary(samples),
                 hardware_alignment=dict(exact_frames=sum(s.get("hardware_alignment",{}).get("status")=="exact_transfer" for s in samples), resolved_actor_observations=sum(s.get("hardware_alignment",{}).get("resolved",0) for s in samples)),
                 evidence='seeded native replay; OAM rectangles and optional opaque OBJ masks, not complete PPU visibility; environmental occlusion, timing quality, exact message identity beyond ordinary settled cursor, unsampled frames and other routes require review')
    (out/'cinematic.json').write_text(json.dumps(receipt,indent=2)+'\n')
    return receipt


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('plan','route','scenario','rom','elf','save','actors','out'): p.add_argument('--'+k,required=True)
    for k in ('first','last'): p.add_argument('--'+k,type=int,required=True)
    p.add_argument('--stride',type=int,default=1,help='frames between samples; only 1 can prove continuity')
    p.add_argument('--obj-pixels',action='store_true',help='Decode actual opaque OBJ masks; not full PPU visibility')
    p.add_argument('--trace',help='Narrativeforge trace JSON for source-order provenance')
    a=p.parse_args(argv)
    r=capture(a,json.loads(Path(a.plan).read_text()),json.loads(Path(a.route).read_text()),json.loads(Path(a.scenario).read_text()))
    print(json.dumps(dict(samples=len(r['samples']),checkpoints=r['checkpoints_verified'],beats=r['beats'],native_stage_review=r['native_stage_review'],
                          continuity=r['continuity']),indent=2))
    return int(r['continuity']['status']!='continuous' or
               any(m['status']=='rejected' for m in r['motion_review'].values()) or
               any(b['status']!='candidate' for b in r['beats']) or
               any(c['status']!='disjoint_obj_masks' for c in r['native_stage_review'] or []))


if __name__ == "__main__":
    sys.exit(main())
