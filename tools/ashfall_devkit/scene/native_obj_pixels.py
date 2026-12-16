"""Read-only GBA OBJ opaque-pixel geometry, not a full PPU compositor.

Normal and affine non-mosaic tiled sprites in display modes 0–2 are supported.
Coordinates, flip bits, colour depth and 1D/2D mapping come from hardware.
Index zero is transparent regardless of its palette colour. Unmodeled modes
fail closed; masks do not establish visibility behind BGs or windows.
"""
from itertools import combinations


def opaque_pixels(attrs, rect, dispcnt, read_tile, matrix=None):
    a0,a1,a2=attrs
    if (dispcnt & 7) > 2 or not dispcnt & 0x1000 or dispcnt & 0x80:
        return None
    if ((a0 >> 8) & 3) == 2 or (a0 >> 10) & 3 or a0 & 0x1000 or not rect:
        return None
    x0,y0,x1,y1=rect; dw,dh=x1-x0,y1-y0
    affine=bool(a0&0x100)
    if affine and matrix is None:return None
    w,h=(dw//2,dh//2) if affine and a0&0x200 else (dw,dh)
    depth=2 if a0 & 0x2000 else 1
    start=(a2 & 1023) & ~(depth-1)
    stride=w//8*depth if dispcnt & 0x40 else 32
    pixels=set()
    for ty in range(h//8):
        for tx in range(w//8):
            tile=(start+ty*stride+tx*depth)&1023
            raw=read_tile(tile,depth)
            if len(raw)!=32*depth: return None
            for j in range(8):
                for i in range(8):
                    if depth==2: index=raw[j*8+i]
                    else: index=(raw[j*4+i//2]>>(4*(i%2)))&15
                    if index:
                        x,y=tx*8+i,ty*8+j
                        pixels.add((x,y))
    if affine:
        pa,pb,pc,pd=matrix
        return {(x0+x,y0+y) for y in range(dh) for x in range(dw)
                if (((pa*(x-dw//2)+pb*(y-dh//2))>>8)+w//2,
                    ((pc*(x-dw//2)+pd*(y-dh//2))>>8)+h//2) in pixels}
    return {(x0+(w-1-x if a1&0x1000 else x),y0+(h-1-y if a1&0x2000 else y)) for x,y in pixels}


def sample_masks(bus, actors):
    """Unique OAM identities only. Read hardware tile bytes without writes."""
    dispcnt=int.from_bytes(bus.read(0x04000000,2),'little')
    cache={}
    oam=bus.read(0x07000000,1024)
    def tile(n,depth):
        key=(n,depth)
        if key not in cache:cache[key]=bus.read(0x06010000+n*32,depth*32)
        return cache[key]
    masks={}
    for name,a in actors.items():
        if not a or a.get('oam_matches')!=1 or a.get('oam_identity_conflict') or not a.get('oam_attrs'):continue
        attrs=a['oam_attrs']; matrix=None
        if attrs[0]&0x100:
            offset=((attrs[1]>>9)&31)*32+6
            matrix=tuple(int.from_bytes(oam[offset+i:offset+i+2],'little',signed=True) for i in (0,8,16,24))
        mask=opaque_pixels(attrs,a.get('sprite_rect'),dispcnt,tile,matrix)
        if mask is not None:masks[name]=mask
    return masks


def summarize_masks(masks):
    # Store counts, not full masks, in the receipt. Offscreen pixels are
    # retained so clipping can be distinguished from transparent padding.
    return dict(actors={n:dict(opaque=len(m),onscreen=sum(0<=x<240 and 0<=y<160 for x,y in m)) for n,m in masks.items()},
                pairs=[dict(actors=[a,b],overlap=sum(0<=x<240 and 0<=y<160 for x,y in masks[a]&masks[b])) for a,b in combinations(sorted(masks),2)])


def review_masks(samples,beats,required,shot_visible=None):
    output=[]
    for beat in beats:
        frames=[s for s in samples if beat.get('first_sample',1)<=s['frame']<=beat.get('last_sample',0)]
        names=set(required)|{beat['speaker']}|set((shot_visible or {}).get(str(beat['beat']),{}).get('visible',[])); pairs={tuple(p) for p in combinations(sorted(names),2)}
        unknown=[];hits=[];clipped=[]
        for s in frames:
            data=s.get('obj_pixels',{}); actors=data.get('actors',{})
            if any(not actors.get(n,{}).get('opaque') for n in names):unknown.append(s['frame']);continue
            pmap={tuple(p['actors']):p['overlap'] for p in data['pairs']}
            if not pairs<=pmap.keys():unknown.append(s['frame']);continue
            for p in sorted(pairs):
                if pmap[p]:hits.append(dict(frame=s['frame'],actors=list(p),pixels=pmap[p]))
            for n in sorted(names):
                if actors[n]['onscreen']<actors[n]['opaque']:clipped.append(dict(frame=s['frame'],actor=n))
        output.append(dict(beat=beat['beat'],samples=len(frames),unknown_frames=unknown,overlaps=hits,clipped=clipped,
                           status='review' if hits or clipped else 'unresolved' if unknown or not frames else 'disjoint_obj_masks'))
    return output


def refine_rectangles(beats,pixels):
    """Only discharge padding uncertainty; never override window or identity checks."""
    by_beat={p['beat']:p for p in pixels}
    for beat in beats:
        p=by_beat.get(beat['beat'])
        if not p or beat['status']=='unobserved':continue
        if p['status']=='disjoint_obj_masks':
            beat['unknown']=[x for x in beat['unknown'] if x!='principal sprite rectangles intersect; inspect opaque pixels']
        elif p['status']=='review':
            beat['problems'].append('opaque actor pixel overlap or clipping requires review')
        else:
            beat['unknown'].append('opaque actor mask evidence incomplete')
        beat['status']='review' if beat['problems'] or beat['unknown'] else 'candidate'


def stage_contract_problems(intervals, declared):
    """Explicit replay-frame intervals; no automatic phase inference."""
    if not isinstance(intervals, list) or not intervals:
        return ['native_stage_intervals must be a nonempty list']
    problems=[]; seen=set()
    for i,c in enumerate(intervals):
        if not isinstance(c,dict) or set(c)!={'id','first','last','actors','max_gap'}:
            problems.append(f'native stage {i}: invalid fields');continue
        label=c['id']; names=c['actors']; first,last,gap=c['first'],c['last'],c['max_gap']
        if not isinstance(label,str) or not label.strip() or label in seen:
            problems.append(f'native stage {i}: missing or duplicate id')
        else:seen.add(label)
        if any(type(n) is not int for n in (first,last,gap)) or not (0<=first<last and last-first<=3600 and 1<=gap<=4):
            problems.append(f'native stage {i}: invalid frame interval or max_gap')
        if not isinstance(names,list) or len(names)<2 or any(not isinstance(n,str) or n not in declared for n in names) or len(set(names))!=len(names):
            problems.append(f'native stage {i}: require distinct declared actors')
    return problems


def review_stage_intervals(samples, intervals):
    """Inspect approach, movement or dialogue windows independently of message recognition.

    This is sampled OBJ geometry, not rendered visibility. Preserve observed overlaps
    even if a different actor is absent or capture coverage is incomplete.
    """
    reports=[]
    for c in intervals:
        first,last=c['first'],c['last']; names=sorted(c['actors'])
        rows=[s for s in samples if first<=s['frame']<=last]
        frames=[s['frame'] for s in rows]; gaps=[]; unknown=[]; hits=[]; clipped=[]
        if not frames or frames[0]!=first or frames[-1]!=last:gaps.append('missing interval endpoint')
        if any(not 0<b-a<=c['max_gap'] for a,b in zip(frames,frames[1:])):gaps.append('invalid or sparse sample spacing')
        pairs=list(combinations(names,2))
        # Pair-local denominators matter: an unknown third actor must not hide
        # a known intersection or make an incomplete pair look clear.
        pair_counts={pair:dict(actors=list(pair),known_samples=0,unknown_samples=0,
                               overlap_samples=0,max_overlap_pixels=0,peak_frames=[])
                     for pair in pairs}
        for s in rows:
            data=s.get('obj_pixels') or {}; actors=data.get('actors',{})
            pmap={tuple(p['actors']):p['overlap'] for p in data.get('pairs',[])}
            known={n for n in names if actors.get(n,{}).get('opaque',0)>0}
            missing=sorted(set(names)-known)
            if missing:
                # Preserve the fail-closed verdict, but distinguish absent actors
                # from live sprite identities that could not be tied to hardware.
                reasons={}
                for name in missing:
                    actor=(s.get('actors') or {}).get(name)
                    if 'actors' not in s: reason='actor_observation_missing'
                    elif actor is None: reason='actor_absent'
                    elif actor.get('oam_identity_conflict'): reason='shared_hardware_oam_identity'
                    elif actor.get('oam_matches')==0 and len(actor.get('queued_oam_slots',[]))==1: reason='queued_only_exact_oam_match'
                    elif actor.get('oam_matches')==0: reason='no_exact_oam_match'
                    elif actor.get('oam_matches',0)>1: reason='ambiguous_oam_match'
                    elif actor.get('oam_matches')==1: reason='mask_empty_or_unsupported'
                    else: reason='sprite_identity_unavailable'
                    reasons[name]=reason
                unknown.append(dict(frame=s['frame'],actors=missing,reason='missing or empty mask',actor_reasons=reasons))
            for n in sorted(known):
                if actors[n]['onscreen']<actors[n]['opaque']:clipped.append(dict(frame=s['frame'],actor=n))
            for pair in pairs:
                counts=pair_counts[pair]
                if not set(pair)<=known or pair not in pmap:
                    counts['unknown_samples']+=1
                    if set(pair)<=known:unknown.append(dict(frame=s['frame'],actors=list(pair),reason='pair evidence missing'))
                    continue
                counts['known_samples']+=1
                pixels=pmap[pair]
                if pixels>0:
                    hits.append(dict(frame=s['frame'],actors=list(pair),pixels=pixels))
                    counts['overlap_samples']+=1
                    if pixels>counts['max_overlap_pixels']:
                        counts['max_overlap_pixels']=pixels;counts['peak_frames']=[]
                    if pixels==counts['max_overlap_pixels']:counts['peak_frames'].append(s['frame'])
        # Do not silently interpret zero detected pixels as clearance when any
        # sample, endpoint, or required mask is unknown.
        for counts in pair_counts.values():
            counts['status']='review' if counts['overlap_samples'] else 'unresolved' if gaps or counts['unknown_samples'] or not rows else 'no_observed_overlap'
        reports.append(dict(id=c['id'],first=first,last=last,actors=names,max_gap=c['max_gap'],samples=len(rows),
                            coverage_problems=gaps,unknown=unknown,overlaps=hits,clipped=clipped,pair_summary=list(pair_counts.values()),
                            status='review' if hits or clipped else 'unresolved' if gaps or unknown else 'disjoint_obj_masks'))
    return reports
