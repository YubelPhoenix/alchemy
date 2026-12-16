"""Environmentforge detached landscape generation through real Map Factory/Assetforge.
Authored clusters, not semantic vegetation recognition or native certification.
"""
import copy
import hashlib
import json
from pathlib import Path
import sys
from PIL import ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent / 'map_factory'))
import mapfab as mf
import sim


def need(ok, message):
    if not ok:
        raise ValueError(message)


def integer(v, lo, hi):
    return type(v) is int and lo <= v <= hi


def contract(plan, spec):
    need(isinstance(plan, dict) and {'schema','name','base','seeds','clusters'}<=set(plan)<={'schema','name','base','seeds','clusters','resource_budget','section_id','exact_palette','composition_selection','ground_patches','multilayer_features','palette_strategy'}
         and type(plan['schema']) is int and plan['schema']==1 and isinstance(plan['name'],str) and plan['name'].strip(), 'invalid landscape contract')
    if 'resource_budget' in plan:
        need(spec.get('composite') is True,'landscape resource budget requires composite map')
        try: mf.validate_resource_budget(plan['resource_budget'])
        except mf.FabError as exc: raise ValueError(str(exc)) from exc
        need(all(v<=spec.get('resource_budget',{}).get(k,v) for k,v in plan['resource_budget'].items()),
             'landscape resource budget cannot relax base limits')
    section=plan.get('section_id','environment_landscape')
    need(isinstance(section,str) and section.isidentifier() and not any(s['name']==section for s in spec['sections']), 'unique landscape section required')
    need(type(plan.get('exact_palette',False)) is bool,'exact_palette must be boolean')
    if plan.get('exact_palette'):
        need(spec.get('composite') is True and {**spec.get('resource_budget',{}),**plan.get('resource_budget',{})}.get('max_channel_error')==0,
             'exact palette planning requires a zero-error composite budget')
    seeds=plan['seeds']; groups=plan['clusters']; W,H=spec['size']
    need(isinstance(seeds,list) and 1<=len(seeds)<=8 and all(integer(v,0,2**32-1) for v in seeds)
         and len(set(seeds))==len(seeds),'unique bounded landscape seeds required')
    patches=plan.get('ground_patches',[])
    features=plan.get('multilayer_features',[])
    need(isinstance(features,list) and len(features)<=8, 'bounded multilayer features required')
    if 'palette_strategy' in plan:
        need(plan['palette_strategy']=='tile_exact','invalid landscape palette strategy')
    if features or 'palette_strategy' in plan:
        need(plan.get('palette_strategy',spec.get('palette_strategy'))=='tile_exact' and spec.get('composite') is True and not spec.get('locked') and {**spec.get('resource_budget',{}),**plan.get('resource_budget',{})}.get('max_channel_error')==0, 'multilayer features require unlocked exact composite')
    need(isinstance(patches,list) and len(patches)<=8, 'bounded ground patch list required')
    need(isinstance(groups,list) and len(groups)<=16 and (groups or patches or features) and spec.get('settlement_review'), 'landscape requires a settlement entry and bounded clusters or patches')
    patch_cells=set()
    for p in patches:
        need(isinstance(p,dict) and set(p)=={'source','source_rect','at','surfaces','reviewed_sha256','max_edge_increase'},'invalid ground patch fields')
        need(isinstance(p['source'],str) and isinstance(p['reviewed_sha256'],str),'invalid ground patch donor')
        r=p['source_rect']; at=p['at']
        need(isinstance(r,list) and len(r)==4 and all(type(v) is int for v in r) and 2<=r[2]<=16 and 2<=r[3]<=16 and r[2]*r[3]<=64,'invalid ground patch dimensions')
        need(isinstance(at,list) and len(at)==2 and all(type(v) is int for v in at) and 1<=at[0] and 1<=at[1] and at[0]+r[2]<W and at[1]+r[3]<H,'ground patch outside interior')
        need(isinstance(p['surfaces'],list) and p['surfaces'] and all(isinstance(v,str) and v for v in p['surfaces']),'explicit ground patch surfaces required')
        need(type(p['max_edge_increase']) in (int,float) and 0<=p['max_edge_increase']<=255,'invalid ground patch seam threshold')
        cells={(x,y) for x in range(at[0],at[0]+r[2]) for y in range(at[1],at[1]+r[3])}
        need(not cells&patch_cells,'overlapping ground patches'); patch_cells|=cells
    for f in features:
        need(isinstance(f,dict) and set(f)=={'source','source_rect','seed','source_elevation','at','surfaces','reviewed_sha256','max_edge_excess'},'invalid multilayer feature fields')
        need(isinstance(f['source'],str) and isinstance(f['reviewed_sha256'],str),'invalid feature donor')
        r=f['source_rect']; at=f['at']
        need(isinstance(r,list) and len(r)==4 and all(type(v) is int for v in r) and 2<=r[2]<=16 and 2<=r[3]<=16 and r[2]*r[3]<=64,'invalid feature rectangle')
        need(isinstance(at,list) and len(at)==2 and all(type(v) is int for v in at) and 1<=at[0] and 1<=at[1] and at[0]+r[2]<W and at[1]+r[3]<H,'feature outside interior')
        need(isinstance(f['seed'],list) and len(f['seed'])==2 and all(type(v) is int for v in f['seed']) and type(f['source_elevation']) is int,'invalid feature source context')
        need(isinstance(f['surfaces'],list) and f['surfaces'] and all(isinstance(v,str) and v for v in f['surfaces']),'explicit feature surfaces required')
        need(type(f['max_edge_excess']) in (int,float) and 0<=f['max_edge_excess']<=255,'invalid feature seam threshold')
        cells={(x,y) for x in range(at[0],at[0]+r[2]) for y in range(at[1],at[1]+r[3])}
        need(not cells&patch_cells,'overlapping feature or patch'); patch_cells|=cells
    ids=set(); total=0
    for g in groups:
        need(isinstance(g,dict) and set(g)=={'id','rect','elevation','focus','radius','surfaces','count','min_distinct','props'}, 'invalid cluster fields')
        name=g['id']; need(isinstance(name,str) and name.isidentifier() and name not in ids, 'duplicate or invalid cluster ID'); ids.add(name)
        r=g['rect']; need(isinstance(r,list) and len(r)==4 and all(type(v) is int for v in r), 'invalid cluster rectangle')
        x,y,w,h=r; need(x>=1 and y>=1 and w>=3 and h>=3 and x+w<W and y+h<H,'cluster must stay inside perimeter')
        f=g['focus']; need(isinstance(f,list) and len(f)==2 and all(type(v) is int for v in f) and x<=f[0]<x+w and y<=f[1]<y+h,'focus outside cluster')
        need(integer(g['radius'],0,64) and integer(g['elevation'],0,32) and g['elevation']%2==0,'invalid radius or elevation')
        need(integer(g['count'],1,16) and integer(g['min_distinct'],1,g['count']), 'invalid cluster count or diversity')
        need(isinstance(g['props'],list) and 1<=len(g['props'])<=16 and all(isinstance(p,dict) for p in g['props']), 'reviewed prop pool required')
        need(isinstance(g['surfaces'],list) and g['surfaces'] and all(isinstance(v,str) and v for v in g['surfaces']), 'explicit compatible surfaces required')
        total+=g['count']
    need(total<=64,'landscape placement budget exceeded')


# Selection is deliberately a separate static review: a visually less repetitive
# candidate still has to pass every existing placement and preservation check.
COMPOSITION_METRICS = ('low_variety_window_share', 'dominant_share')


def composition_setup(selection, base_dir, before):
    import visualforge as vf
    vf.keys(selection, {'reference','candidate_rect','window_size','max_window_unique',
                        'max_excess','min_low_variety_improvement'})
    vf.keys(selection['reference'], {'image','rect'})
    vf.keys(selection['max_excess'], set(COMPOSITION_METRICS))
    need(all(type(v) in (float,int) and 0<=v<=1 for v in
             [*selection['max_excess'].values(),selection['min_low_variety_improvement']]),
         'invalid composition selection thresholds')
    inputs={}
    ref=vf.load(selection['reference']['image'],Path(base_dir),'map_render',inputs)
    def measure(im, rect):
        return vf.composition_metrics(im,rect,16,selection['window_size'],selection['max_window_unique'])
    baseline=measure(before,selection['candidate_rect'])
    reference=measure(ref,selection['reference']['rect'])
    return baseline,reference,inputs


def composition_candidate(selection, image, baseline, reference):
    from visualforge import composition_metrics
    measured=composition_metrics(image,selection['candidate_rect'],16,selection['window_size'],selection['max_window_unique'])
    excess={k:measured[k]-reference[k] for k in COMPOSITION_METRICS}
    improvement={k:baseline[k]-measured[k] for k in COMPOSITION_METRICS}
    # Use a tiny tolerance only for floating-point arithmetic, not pixel counts.
    reasons=[k+' regresses from base' for k in COMPOSITION_METRICS if improvement[k]<-1e-12]
    reasons.extend(k+' exceeds reference limit' for k in COMPOSITION_METRICS if excess[k]>selection['max_excess'][k]+1e-12)
    if improvement['low_variety_window_share']+1e-12<selection['min_low_variety_improvement']:
        reasons.append('insufficient low-variety improvement')
    return dict(metrics=measured,excess=excess,improvement=improvement,reasons=reasons,
                status='unverified' if reasons else 'static_pass')


def recipe(spec, plan, seed):
    candidate=copy.deepcopy(spec)
    if 'palette_strategy' in plan: candidate['palette_strategy']=plan['palette_strategy']
    if 'resource_budget' in plan:
        candidate['resource_budget']={**spec.get('resource_budget',{}),**plan['resource_budget']}
    section=plan.get('section_id','environment_landscape')
    need(not any(s['name']==section for s in spec['sections']), 'landscape section already exists')
    locked=sorted({(x,y) for X,Y,W,H in spec.get('locked',[]) for x in range(X,X+W) for y in range(Y,Y+H)})
    ops=[dict(op='ground_patch',**{k:copy.deepcopy(v) for k,v in p.items() if k!='max_edge_increase'}) for p in plan.get('ground_patches',[])]
    for g in plan['clusters']:
        ops.append(dict(op='furnish_outdoor',reserved=locked,**{k:copy.deepcopy(g[k]) for k in ('rect','elevation','focus','radius','surfaces','count','min_distinct','props')}))
    if plan.get('exact_palette'):
        for op in ops:
            if op['op']=='furnish_outdoor': op['exact_palette']=True
    ops.extend(dict(op='multilayer_feature',**{k:copy.deepcopy(v) for k,v in f.items() if k!='max_edge_excess'}) for f in plan.get('multilayer_features',[]))
    candidate['sections'].append(dict(name=section,seed=seed,ops=ops))
    return candidate


def reachable(b):
    e=next(e for e in b.spec['entrances'] if e['id']==b.spec['settlement_review']['entry_id'])
    return sim.reach(mf.FabMap(b),[(e['x'],e['y'])])[0]


def layer_image(b, layer):
    d=mf.scene_data(b)
    image,missing,_=mf.project().render_detailed(b.primary.row,selected=layer,scene_data=d)
    need(not missing,'unresolved layer render resources')
    return image

def ground_pixels(b):
    return layer_image(b,0).tobytes()

def upper_preservation(base, candidate, art):
    from visualforge import measure
    counts={}
    for layer in (1,2):
        stats,delta=measure(layer_image(base,layer),layer_image(candidate,layer))
        counts[str(layer)]=stats['changed_pixels']
        draw=ImageDraw.Draw(delta)
        for li,x,y in art:
            if li==layer: draw.rectangle((16*x,16*y,16*x+15,16*y+15),fill=0)
        need(delta.getbbox() is None,'unplanned upper artwork changed')
    return counts


def ground_patch_preservation(base, candidate, plan, feature_records=()):
    """Verify exact imported RGB and measure every recipient patch perimeter join."""
    from visualforge import measure
    from statistics import mean
    import assetforge
    before=layer_image(base,0).convert('RGB'); after=layer_image(candidate,0).convert('RGB')
    previous=getattr(base,'ground_patches',[]); all_records=getattr(candidate,'ground_patches',[])
    need(all_records[:len(previous)]==previous,'existing ground patches changed')
    records=all_records[len(previous):]; patches=plan.get('ground_patches',[])
    need(len(records)==len(patches),'ground patch receipt count mismatch')
    stats,delta=measure(before,after); draw=ImageDraw.Draw(delta); checks=[]
    def jump(im, pairs):
        return mean(sum(abs(a-b) for a,b in zip(im.getpixel(p),im.getpixel(q)))/3 for p,q in pairs)
    for p,r in zip(patches,records):
        x,y=p['at']; w,h=p['source_rect'][2:]; left,top,right,bottom=16*x,16*y,16*(x+w),16*(y+h)
        need(r['at']==p['at'] and r['rect']==p['source_rect'] and r['source']==p['source'] and r['sha256']==p['reviewed_sha256'],'ground patch receipt mismatch')
        source=assetforge.ground_patch_review(p['source'],p['source_rect'])
        need(source['sha256']==p['reviewed_sha256'] and source['rgb_sha256']==r['rgb_sha256'],'ground patch donor changed')
        need(hashlib.sha256(after.crop((left,top,right,bottom)).tobytes()).hexdigest()==source['rgb_sha256'],'ground patch native RGB mismatch')
        pairs=[]
        for yy in range(top,bottom,16):
            pairs.extend([ [((left-1,j),(left,j)) for j in range(yy,yy+16)], [((right-1,j),(right,j)) for j in range(yy,yy+16)] ])
        for xx in range(left,right,16):
            pairs.extend([ [((j,top-1),(j,top)) for j in range(xx,xx+16)], [((j,bottom-1),(j,bottom)) for j in range(xx,xx+16)] ])
        edges=[dict(before=jump(before,edge),after=jump(after,edge)) for edge in pairs]
        increase=max(e['after']-e['before'] for e in edges)
        need(increase<=p['max_edge_increase']+1e-12,f'ground patch seam increase {increase:.3f} exceeds limit {p["max_edge_increase"]}')
        draw.rectangle((left,top,right-1,bottom-1),fill=0)
        checks.append(dict(**r,perimeter_edges=edges,max_edge_increase=increase,limit=p['max_edge_increase']))
    for r in feature_records:
        x,y=r['at'];w,h=r['rect'][2:]
        draw.rectangle((16*x,16*y,16*(x+w)-1,16*(y+h)-1),fill=0)
    need(delta.getbbox() is None,'unplanned ground artwork changed')
    return dict(patches=checks,changed_pixels=stats['changed_pixels'],unplanned_ground_pixel_changes=0)


def feature_verification(base, candidate, plan):
    """Check actual indexed art and compare recipient seams to native joins."""
    import assetforge
    from statistics import mean
    previous=getattr(base,'multilayer_features',[]); all_records=getattr(candidate,'multilayer_features',[])
    need(all_records[:len(previous)]==previous,'existing multilayer features changed')
    records=all_records[len(previous):]; features=plan.get('multilayer_features',[])
    need(len(records)==len(features),'feature receipt count mismatch')
    if not records: return [],[],set(),set()
    d=mf.scene_data(candidate); W=candidate.m.W; image=mf.render(candidate).convert('RGB')
    def cell(li,x,y): return candidate.m.layers[li][y*W+x]
    def edges(im,x,y,w,h):
        l,t,r,b=16*x,16*y,16*(x+w),16*(y+h); pairs=[]
        for yy in range(t,b,16): pairs.extend([[((l-1,j),(l,j)) for j in range(yy,yy+16)], [((r-1,j),(r,j)) for j in range(yy,yy+16)]])
        for xx in range(l,r,16): pairs.extend([[((j,t-1),(j,t)) for j in range(xx,xx+16)], [((j,b-1),(j,b)) for j in range(xx,xx+16)]])
        return [mean(sum(abs(a-b) for a,b in zip(im.getpixel(p),im.getpixel(q)))/3 for p,q in e) for e in pairs]
    checks=[]; solids=set(); art=set()
    for f,r in zip(features,records):
        source=assetforge.multilayer_review(f['source'],f['source_rect'],f['seed'],f['source_elevation'])
        need(r==dict(**source,at=f['at']) and source['sha256']==f['reviewed_sha256'],'feature donor or receipt changed')
        x,y=r['at']; X,Y,w,h=r['rect']
        actual=assetforge.feature_layer_hashes(d,cell,[x,y,w,h])
        need(actual==source['layer_sha256'],'feature indexed RGBA differs from donor')
        src=mf.Source.get(r['source']); native,_,_=mf.project().render_detailed(src.row)
        n=edges(native.convert('RGB'),X,Y,w,h); a=edges(image,x,y,w,h)
        excess=max(v-u for u,v in zip(n,a))
        need(excess<=f['max_edge_excess']+1e-12,f'feature seam excess {excess:.3f} exceeds limit {f["max_edge_excess"]}')
        solids.update((x+dx,y+dy) for dx,dy in r['solid']);art.update((li,x+dx,y+dy) for li,dx,dy in r['art'])
        checks.append(dict(**r,actual_layer_sha256=actual,native_edge_jumps=n,recipient_edge_jumps=a,max_edge_excess=excess,limit=f['max_edge_excess']))
    return checks,records,solids,art


def verify(base, candidate, plan, seen_before, ground_before):
    records=getattr(candidate,'outdoor_furnishing',[])
    previous=getattr(base,'outdoor_furnishing',[])
    need(records[:len(previous)]==previous,'existing furnishing changed')
    records=records[len(previous):]; groups=[]; i=0; solids=set(); art=set(); W=base.m.W
    for g in plan['clusters']:
        rows=records[i:i+g['count']]; i+=g['count']
        need(len(rows)==g['count'],'incomplete landscape cluster')
        diversity=len({r['review_sha256'] for r in rows})
        need(diversity>=g['min_distinct'],f"{g['id']}: donor diversity {diversity}/{g['min_distinct']}")
        for r in rows:
            x,y=r['at']; solids.update((x+a,y+b) for a,b in r['solid'])
            props=[p for p in g['props'] if p['reviewed_outdoor']['sha256']==r['review_sha256']]
            need(bool(props),'unexpected donor in cluster'); p=props[0]
            need(r['elevation']==g['elevation'] and abs(x+p['w']//2-g['focus'][0])+abs(y+p['h']-1-g['focus'][1])<=g['radius'],'placement outside focus radius or elevation')
            for a in range(p['w']):
                for c in range(p['h']):
                    owner=base.m.owner[(y+c)*W+x+a]
                    need(owner is not None and owner[2] in g['surfaces'],'placement on excluded surface')
            sx,sy=r['screen_at']; art.update((li,sx+a,sy+c) for li,a,c in r['art'])
        groups.append(dict(id=g['id'],placements=rows,distinct_donors=diversity))
    need(i==len(records),'unexpected landscape records')
    feature_checks,feature_records,feature_solids,feature_art=feature_verification(base,candidate,plan)
    solids|=feature_solids;art|=feature_art
    need(solids<=seen_before,'new solid outside entry-reachable ground')
    seen=reachable(candidate)
    need(seen==seen_before-solids,'landscape changed connectivity beyond solid footprints')
    for j,(a,b) in enumerate(zip(base.m.layers[0],candidate.m.layers[0])):
        need(tuple(base.tables.shapes[a[2]])==tuple(candidate.tables.shapes[b[2]]) and b[1]==(255 if (j%W,j//W) in solids else a[1]),'unexpected ground collision or elevation change')
    need(base.m.reserved==candidate.m.reserved and base.m.placements==candidate.m.placements,'landscape changed reservations or building placements')
    for j,(a,b) in enumerate(zip(base.m.solid,candidate.m.solid)):
        new=(j%W,j//W) in solids
        need(b==(a or new) and (new or base.m.owner[j]==candidate.m.owner[j]),'landscape changed unplanned occupancy or ownership')
    ground_checks=None
    if plan.get('ground_patches') or feature_records:
        ground_checks=ground_patch_preservation(base,candidate,plan,feature_records)
    else:
        need(ground_before==ground_pixels(candidate),'ground pixels changed')
    upper_changes=upper_preservation(base,candidate,art)
    review=mf.reachability(candidate)
    need(review['status']=='passed','settlement reachability failed')
    return dict(clusters=groups,placements=len(records),multilayer_features=feature_checks,new_solid_cells=len(solids),reachable_before=len(seen_before),reachable_after=len(seen),ground_pixels_identical=ground_checks is None or ground_checks['changed_pixels']==0,ground_patch_review=ground_checks,ground_shapes_preserved=len(base.m.layers[0]),unplanned_upper_pixel_changes=0,upper_pixel_changes=upper_changes,reachability=review,composite_budget=mf.composite_budget(candidate),resource_budget=getattr(candidate,'resource_budget',None),palette_reviews=getattr(candidate,'outdoor_palette_reviews',[]))


def generate(plan, base_dir, output):
    """Produce ordinary replayable Map Factory recipe; failed attempts never emitted as candidates."""
    need(isinstance(plan,dict),'invalid landscape contract')
    ref=plan.get('base',{}); need(isinstance(ref,dict) and set(ref)=={'path','sha256'} and isinstance(ref['path'],str) and isinstance(ref['sha256'],str),'pinned base spec required')
    path=(Path(base_dir)/ref['path']).resolve(); raw=path.read_bytes()
    need(hashlib.sha256(raw).hexdigest()==ref['sha256'],'base spec fingerprint mismatch')
    spec=json.loads(raw); mf.validate(spec); contract(plan,spec)
    output=Path(output).resolve()
    need(not output.is_relative_to(ROOT/'games'),'landscape output must be detached from game source')
    need(not output.exists(),'landscape output must be a new directory')
    base=mf.Builder(spec); base.build()
    need(mf.reachability(base)['status']=='passed','base settlement reachability failed')
    seen=reachable(base); ground=ground_pixels(base)
    before=mf.render(base)
    selection=plan.get('composition_selection')
    if 'composition_selection' in plan:
        baseline,reference,inputs=composition_setup(selection,base_dir,before)
    output.mkdir(parents=True,exist_ok=False)
    before.save(output/'Before.png')
    attempts=[]; result=dict(name=plan['name'],status='failed',base_sha256=ref['sha256'],library_sha256=hashlib.sha256(base.lib.path.read_bytes()).hexdigest(),plan_sha256=hashlib.sha256(json.dumps(plan,sort_keys=True,separators=(',',':')).encode()).hexdigest(),attempts=attempts,native_status='unverified',visual_acceptance='not_evaluated')
    best=None
    if selection is not None:
        result['composition_selection']=dict(baseline=baseline,reference=reference,policy=selection,
            note='Exact raster repetition only; no semantic or native approval.')
    for seed in plan['seeds']:
        s=recipe(spec,plan,seed)
        try:
            b=mf.Builder(s); b.build(); checks=verify(base,b,plan,seen,ground)
        except (ValueError,mf.FabError) as e:
            attempts.append(dict(seed=seed,status='failed',reason=str(e))); continue
        image=mf.render(b)
        raw=(json.dumps(s,indent=2)+'\n').encode()
        receipt=dict(seed=seed,status='static_pass')
        if selection is not None:
            review=composition_candidate(selection,image,baseline,reference)
            preview=output/f'Candidate-{seed}.png'; image.save(preview)
            receipt.update(composition=review,preview=preview.name,preview_sha256=hashlib.sha256(preview.read_bytes()).hexdigest())
            if review['status']!='static_pass':
                receipt['status']='composition_unverified'; attempts.append(receipt); continue
            score=tuple(review['metrics'][k] for k in COMPOSITION_METRICS)
        else:
            score=()
        attempts.append(receipt)
        # Equal metrics retain the earlier authored seed, independent of OS order.
        if best is None or score<best[0]: best=(score,seed,image,raw,checks)
        if selection is None: break
    if selection is not None:
        need(all(hashlib.sha256(p.read_bytes()).hexdigest()==h for p,h in inputs.items()),'composition reference changed during selection')
    if best is not None:
        _,seed,image,raw,checks=best
        image.save(output/'After.png'); (output/'Landscape-Spec.json').write_bytes(raw)
        result.update(status='static_pass',seed=seed,recipe_sha256=hashlib.sha256(raw).hexdigest(),**checks)
    (output/'Landscape-Review.json').write_text(json.dumps(result,indent=2)+'\n')
    return result
