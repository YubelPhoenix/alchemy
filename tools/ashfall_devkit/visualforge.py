#!/usr/bin/env python3
"""Compare pinned, explicitly aligned frames and inspect repeated rendered tiles.

A pixel contract is not a native provenance proof, semantic object recognizer,
collision audit or artistic approval. No inferred alignment, masks or resizing.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
import sys

from PIL import Image, ImageChops
from runner.visual_pixels import decode_png, pixel_hash


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def keys(obj, required, optional=()):
    need(isinstance(obj, dict) and set(required) <= set(obj) <= set(required) | set(optional),
         'incorrect contract fields')


def integer(v, lo, hi):
    return type(v) is int and lo <= v <= hi


def name(v):
    need(isinstance(v, str) and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,79}', v), 'invalid ID')
    return v


def box(rect, size):
    need(isinstance(rect, list) and len(rect) == 4 and all(type(v) is int for v in rect), 'invalid rectangle')
    x, y, w, h = rect
    need(x >= 0 and y >= 0 and w > 0 and h > 0 and x+w <= size[0] and y+h <= size[1], 'rectangle outside image')
    return (x, y, x+w, y+h)


def load(ref, base, kind, inputs):
    keys(ref, {'path', 'sha256'})
    need(isinstance(ref['path'], str) and ref['path'], 'invalid input path')
    need(isinstance(ref['sha256'], str) and re.fullmatch('[0-9a-f]{64}', ref['sha256']), 'invalid input hash')
    p = (base / ref['path']).resolve()
    raw = p.read_bytes(); actual = sha(raw)
    need(actual == ref['sha256'], f'input hash mismatch: {p}')
    need(p not in inputs or inputs[p] == actual, 'conflicting input identity')
    inputs[p] = actual
    return decode_png(raw, kind)


def measure(a, b):
    need(a.size == b.size and a.mode == b.mode, 'image dimensions or channels differ')
    delta = ImageChops.difference(a, b)
    bands = delta.split(); magnitude = bands[0]
    for band in bands[1:]:
        magnitude = ImageChops.lighter(magnitude, band)
    hist = magnitude.histogram(); total = a.width*a.height
    bounds = magnitude.getbbox()
    return dict(pixels=total, changed_pixels=total-hist[0], max_channel_delta=magnitude.getextrema()[1],
                changed_bbox=list(bounds) if bounds else None), magnitude


def compare(a, b, policy):
    keys(policy, {'max_changed_pixels', 'max_channel_delta'})
    stats, magnitude = measure(a, b)
    need(integer(policy['max_changed_pixels'], 0, stats['pixels']) and integer(policy['max_channel_delta'], 0, 255), 'invalid pixel tolerance')
    stats['limits'] = policy
    stats['status'] = 'static_pass' if stats['changed_pixels'] <= policy['max_changed_pixels'] and stats['max_channel_delta'] <= policy['max_channel_delta'] else 'failed'
    return stats, magnitude


def jump(a, b):
    delta = ImageChops.difference(a,b)
    hist = delta.histogram()
    return sum((i%256)*v for i,v in enumerate(hist))/(a.width*a.height*len(a.getbands()))


def repeat(im, row):
    keys(row, {'id','rect','tile_size'}, {'max_dominant_share','max_seam_share'})
    name(row['id']); crop = im.crop(box(row['rect'], im.size)); t = row['tile_size']
    need(integer(t, 2, 64) and crop.width%t == crop.height%t == 0, 'repeat region must align to tile grid')
    cols, rows = crop.width//t, crop.height//t
    need(4 <= cols*rows <= 16384, 'repeat grid must contain 4..16384 tiles')
    tiles = [[crop.crop((x*t,y*t,(x+1)*t,(y+1)*t)) for x in range(cols)] for y in range(rows)]
    counts = Counter(pixel_hash(i) for line in tiles for i in line)
    seams=[]; flags=[]
    for y,line in enumerate(tiles):
        for x,a in enumerate(line):
            for axis, nx, ny in [('horizontal',x+1,y),('vertical',x,y+1)]:
                if nx>=cols or ny>=rows: continue
                b=tiles[ny][nx]
                if axis=='horizontal':
                    edge=jump(a.crop((t-1,0,t,t)),b.crop((0,0,1,t)))
                    inside=(jump(a.crop((0,0,t-1,t)),a.crop((1,0,t,t)))+jump(b.crop((0,0,t-1,t)),b.crop((1,0,t,t))))/2
                else:
                    edge=jump(a.crop((0,t-1,t,t)),b.crop((0,0,t,1)))
                    inside=(jump(a.crop((0,0,t,t-1)),a.crop((0,1,t,t)))+jump(b.crop((0,0,t,t-1)),b.crop((0,1,t,t))))/2
                seams.append(edge)
                if edge>12 and edge>2*inside+4:
                    flags.append(dict(from_cell=[x,y],to_cell=[nx,ny],axis=axis,edge_jump=round(edge,3),interior_jump=round(inside,3)))
    shares={'dominant_share':max(counts.values())/(cols*rows), 'seam_share':len(flags)/len(seams)}
    reasons=[]
    if not any('max_'+metric in row for metric in shares): reasons.append('no authored repetition limits')
    for metric,value in shares.items():
        limit=row.get('max_'+metric)
        if 'max_'+metric in row:
            need(type(limit) in (float,int) and 0<=limit<=1, 'invalid repetition threshold')
            if value>limit: reasons.append(metric+' exceeds authored limit')
    # Heuristics remain review candidates, never a semantic art failure.
    return dict(id=row['id'],rect=row['rect'],tile_size=t,tiles=cols*rows,unique_tiles=len(counts),joins=len(seams),
                **shares,strong_seams=flags,review_reasons=reasons,status='unverified' if reasons else 'static_pass')


def composition_metrics(im, rect, tile_size, window_size, max_window_unique):
    """Measure exact rendered tile repetition, not semantic object identity."""
    crop = im.crop(box(rect, im.size)); t = tile_size
    need(integer(t, 2, 64) and crop.width % t == crop.height % t == 0
         and rect[0] % t == rect[1] % t == 0, 'composition region must align to tile grid')
    cols, rows = crop.width // t, crop.height // t
    need(integer(window_size, 2, 8) and window_size <= min(cols, rows)
         and cols * rows <= 16384, 'invalid composition window or grid size')
    need(integer(max_window_unique, 1, window_size**2 - 1), 'invalid low-variety window threshold')
    need(crop.convert('RGBA').getchannel('A').getextrema() == (255, 255),
         'composition crop must be opaque')
    grid = [[pixel_hash(crop.crop((x*t,y*t,(x+1)*t,(y+1)*t)))
             for x in range(cols)] for y in range(rows)]
    counts = Counter(k for line in grid for k in line)
    low = []
    w = window_size
    for y in range(rows-w+1):
        for x in range(cols-w+1):
            if len({k for line in grid[y:y+w] for k in line[x:x+w]}) <= max_window_unique:
                low.append([x, y])
    total = (rows-w+1)*(cols-w+1)
    return dict(grid=[cols, rows], tiles=cols*rows, unique_tiles=len(counts),
                dominant_share=max(counts.values())/(cols*rows),
                low_variety_window_share=len(low)/total, windows=total,
                low_variety_windows=len(low), low_variety_window_origins=low)


def composition(item, base, inputs, diff_dir):
    keys(item, {'id','reference','candidate','tile_size','window_size','max_window_unique',
                'limits','context'})
    need(isinstance(item['context'], str) and item['context'].strip(), 'composition context required')
    metrics = ('dominant_share', 'low_variety_window_share')
    keys(item['limits'], set(metrics))
    for value in item['limits'].values():
        need(type(value) in (float,int) and 0 <= value <= 1, 'invalid composition excess limit')
    results = {}; images = {}
    for side in ('reference', 'candidate'):
        entry = item[side]; keys(entry, {'image','rect'})
        im = load(entry['image'], base, 'map_render', inputs); images[side] = im
        results[side] = composition_metrics(im, entry['rect'], item['tile_size'],
                                            item['window_size'], item['max_window_unique'])
    excess = {m:results['candidate'][m]-results['reference'][m] for m in metrics}
    reasons = [m+' exceeds reference-relative review limit' for m in metrics if excess[m] > item['limits'][m]]
    if diff_dir is not None:
        # Mark the union of low-variety windows on the original candidate crop.
        from PIL import ImageDraw
        im=images['candidate'].crop(box(item['candidate']['rect'], images['candidate'].size)).convert('RGBA')
        mask=Image.new('RGBA',im.size,(0,0,0,0)); draw=ImageDraw.Draw(mask)
        t=item['tile_size']; w=item['window_size']
        for x,y in results['candidate']['low_variety_window_origins']:
            draw.rectangle((x*t,y*t,(x+w)*t-1,(y+w)*t-1),fill=(255,70,30,95))
        Image.alpha_composite(im,mask).save(diff_dir/(item['id']+'-composition.png'))
    return dict(id=item['id'],kind='composition',context=item['context'],tile_size=item['tile_size'],
                window_size=item['window_size'],max_window_unique=item['max_window_unique'],
                reference_rect=item['reference']['rect'],candidate_rect=item['candidate']['rect'],
                **results,excess=excess,limits=item['limits'],review_reasons=reasons,
                status='unverified' if reasons else 'static_pass',
                note='Exact tile repetition heuristic; crops are authored, not semantic building, vegetation or aesthetic recognition.')


def spatial_metrics(im, rect, tile_size, window_size, max_window_unique):
    """Localize exact repeated motifs and connected low-variety window origins.

    Motifs must be nonuniform and have at least one disjoint copy. Reflections
    are exact adjacent horizontal/vertical mirrored tile pairs, excluding flat
    tiles. These are geometric review signals, not recognition of scenery.
    """
    base = composition_metrics(im, rect, tile_size, window_size, max_window_unique)
    t, w = tile_size, window_size
    crop = im.crop(box(rect, im.size))
    cols, rows = base['grid']
    tiles = [[crop.crop((x*t,y*t,(x+1)*t,(y+1)*t)) for x in range(cols)] for y in range(rows)]
    grid = [[pixel_hash(tile) for tile in line] for line in tiles]
    # Four-connected origin clusters: do not merge merely diagonal windows.
    remaining = set(map(tuple, base['low_variety_window_origins']))
    patches = []
    while remaining:
        start = min(remaining, key=lambda p:(p[1],p[0])); remaining.remove(start)
        component = [start]
        for x,y in component:
            for point in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
                if point in remaining:
                    remaining.remove(point); component.append(point)
        covered = {(x+dx,y+dy) for x,y in component for dx in range(w) for dy in range(w)}
        patches.append(dict(origins=sorted(component,key=lambda p:(p[1],p[0])),
                            windows=len(component),tiles=len(covered),
                            bounds=[min(x for x,y in covered),min(y for x,y in covered),
                                    max(x for x,y in covered)+1,max(y for x,y in covered)+1]))
    patches.sort(key=lambda c:(-c['tiles'],c['bounds']))
    motifs=defaultdict(list)
    for y in range(rows-w+1):
        for x in range(cols-w+1):
            sig=tuple(k for line in grid[y:y+w] for k in line[x:x+w])
            if len(set(sig))>1: motifs[sig].append((x,y))
    repeated=[]
    for points in motifs.values():
        if len(points)<2:continue
        # An axis extremum suffices to decide existence of a nonoverlapping copy.
        xmin=min(x for x,y in points); xmax=max(x for x,y in points)
        ymin=min(y for x,y in points); ymax=max(y for x,y in points)
        repeated.extend((x,y) for x,y in points if max(x-xmin,xmax-x,y-ymin,ymax-y)>=w)
    repeated.sort(key=lambda p:(p[1],p[0]))
    flat=[[len(tile.getcolors(maxcolors=1) or [])==1 for tile in line] for line in tiles]
    reflected=[]; joins=0
    for y,line in enumerate(tiles):
        for x,tile in enumerate(line):
            for nx,ny,axis,flip in ((x+1,y,'horizontal',Image.Transpose.FLIP_LEFT_RIGHT),
                                     (x,y+1,'vertical',Image.Transpose.FLIP_TOP_BOTTOM)):
                if nx>=cols or ny>=rows:continue
                joins+=1
                if not flat[y][x] and not flat[ny][nx] and tile.transpose(flip).tobytes()==tiles[ny][nx].tobytes():
                    reflected.append(dict(from_cell=[x,y],to_cell=[nx,ny],axis=axis))
    return dict(**base,low_variety_patches=patches,
                largest_low_variety_patch_share=(patches[0]['tiles'] if patches else 0)/(cols*rows),
                repeated_motif_origins=repeated,repeated_motif_share=len(repeated)/base['windows'],
                reflected_pairs=reflected,reflected_pair_share=len(reflected)/joins,adjacent_joins=joins)


SPATIAL_METRICS=('largest_low_variety_patch_share','repeated_motif_share','reflected_pair_share')


def spatial(item, base, inputs, diff_dir):
    keys(item, {'id','reference','candidate','tile_size','window_size','max_window_unique','limits','context'})
    need(isinstance(item['context'],str) and item['context'].strip(),'spatial context required')
    keys(item['limits'],set(SPATIAL_METRICS))
    need(all(type(v) in (float,int) and 0<=v<=1 for v in item['limits'].values()),'invalid spatial review limit')
    results={}; images={}
    for side in ('reference','candidate'):
        entry=item[side];keys(entry,{'image','rect'})
        im=load(entry['image'],base,'map_render',inputs);images[side]=im
        results[side]=spatial_metrics(im,entry['rect'],item['tile_size'],item['window_size'],item['max_window_unique'])
    excess={m:results['candidate'][m]-results['reference'][m] for m in SPATIAL_METRICS}
    reasons=[m+' exceeds reference-relative review limit' for m in SPATIAL_METRICS if excess[m]>item['limits'][m]]
    if diff_dir is not None:
        from PIL import ImageDraw
        im=images['candidate'].crop(box(item['candidate']['rect'],images['candidate'].size)).convert('RGBA')
        mask=Image.new('RGBA',im.size,(0,0,0,0));d=ImageDraw.Draw(mask)
        t=item['tile_size'];w=item['window_size'];r=results['candidate']
        for x,y in r['low_variety_window_origins']:
            d.rectangle((x*t,y*t,(x+w)*t-1,(y+w)*t-1),fill=(255,85,25,90))
        for x,y in r['repeated_motif_origins']:
            d.rectangle((x*t,y*t,x*t+min(5,t-1),y*t+min(5,t-1)),fill=(30,235,255,255))
        for pair in r['reflected_pairs']:
            x,y=pair['from_cell'];nx,ny=pair['to_cell']
            d.line((x*t+t//2,y*t+t//2,nx*t+t//2,ny*t+t//2),fill=(255,225,20,255),width=2)
        Image.alpha_composite(im,mask).save(diff_dir/(item['id']+'-spatial.png'))
    return dict(id=item['id'],kind='spatial',context=item['context'],tile_size=item['tile_size'],
                window_size=item['window_size'],max_window_unique=item['max_window_unique'],
                reference_rect=item['reference']['rect'],candidate_rect=item['candidate']['rect'],
                **results,excess=excess,limits=item['limits'],review_reasons=reasons,
                status='unverified' if reasons else 'static_pass',
                note='Orange: low-variety windows; cyan: disjoint motif origins; yellow: exact non-flat adjacent reflections. Not semantic or artistic approval.')


def execute(plan, base, diff_dir=None):
    keys(plan, {'schema','name','comparisons'}, {'texture_reviews','composition_reviews','spatial_reviews'})
    need(type(plan['schema']) is int and plan['schema']==1 and isinstance(plan['name'],str) and plan['name'].strip(), 'invalid visual manifest')
    pairs=plan['comparisons']; textures=plan.get('texture_reviews',[]); compositions=plan.get('composition_reviews',[]); spatials=plan.get('spatial_reviews',[])
    need(isinstance(pairs,list) and isinstance(textures,list) and isinstance(compositions,list) and isinstance(spatials,list) and 0<len(pairs)+len(textures)+len(compositions)+len(spatials)<=64, 'nonempty bounded visual inventory required')
    inputs={}; seen=set(); results=[]
    def unique(v):
        name(v); need(v not in seen,'duplicate visual check ID'); seen.add(v)
    for item in pairs:
        keys(item, {'id','kind','baseline','candidate','limits','context'}, {'regions'})
        unique(item['id']); need(isinstance(item['context'],str) and item['context'].strip(),'aligned checkpoint context required')
        a=load(item['baseline'],base,item['kind'],inputs); b=load(item['candidate'],base,item['kind'],inputs)
        stats,mag=compare(a,b,item['limits']); regions=[]; rseen=set()
        need(isinstance(item.get('regions',[]),list) and len(item.get('regions',[]))<=64,'invalid region inventory')
        for r in item.get('regions',[]):
            keys(r, {'id','rect','limits'}); name(r['id']); need(r['id'] not in rseen,'duplicate region ID'); rseen.add(r['id'])
            rect=box(r['rect'],a.size); sub,_=compare(a.crop(rect),b.crop(rect),r['limits']); regions.append(dict(id=r['id'],rect=r['rect'],**sub))
        result=dict(id=item['id'],kind=item['kind'],context=item['context'],size=list(a.size),baseline_pixels_sha256=pixel_hash(a),candidate_pixels_sha256=pixel_hash(b),comparison=stats,regions=regions,
                    status='failed' if stats['status']=='failed' or any(r['status']=='failed' for r in regions) else 'static_pass')
        if diff_dir is not None:
            # White pixels mark any decoded-channel change, with no interpolation.
            mask=mag.point([0]+[255]*255); mask.save(diff_dir/(item['id']+'-diff.png'))
        results.append(result)
    for item in textures:
        keys(item, {'id','kind','image','rect','tile_size'}, {'max_dominant_share','max_seam_share'})
        unique(item['id']); im=load(item['image'],base,item['kind'],inputs)
        results.append(repeat(im,{k:v for k,v in item.items() if k not in ('image','kind')}))
    for item in compositions:
        unique(item['id']); results.append(composition(item,base,inputs,diff_dir))
    for item in spatials:
        unique(item['id']); results.append(spatial(item,base,inputs,diff_dir))
    changed=[str(p) for p,h in inputs.items() if not p.is_file() or sha(p.read_bytes())!=h]
    status='failed' if any(r['status']=='failed' for r in results) else 'unverified' if changed or any(r['status']=='unverified' for r in results) else 'static_pass'
    return dict(schema=1,name=plan['name'],status=status,inputs={str(p):h for p,h in inputs.items()},changed_inputs=changed,checks=results,
                native_status='unverified',visual_acceptance='not_evaluated',note='Pinned pixel contracts, repetition and reference-relative composition heuristics only. Source provenance, alignment, animation and artistic approval require independent evidence.')


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('manifest',type=Path); p.add_argument('--out',required=True,type=Path); p.add_argument('--diff-dir',type=Path); a=p.parse_args(argv)
    try:
        if a.out.exists(): raise ValueError('report path already exists')
        if a.diff_dir is not None: a.diff_dir.mkdir(parents=True,exist_ok=False)
        raw=a.manifest.read_bytes(); report=execute(json.loads(raw),a.manifest.resolve().parent,a.diff_dir)
        report['manifest_sha256']=sha(raw)
        if a.manifest.read_bytes()!=raw: report['status']='unverified'; report['manifest_changed']=True
    except (OSError,ValueError) as exc:
        report=dict(status='unverified',reason=str(exc),native_status='unverified',visual_acceptance='not_evaluated')
        if a.out.exists(): p.error(str(exc))
    a.out.write_text(json.dumps(report,indent=2)+'\n'); print(report['status'])
    return {'static_pass':0,'failed':1,'unverified':2}[report['status']]


if __name__=='__main__': sys.exit(main())
