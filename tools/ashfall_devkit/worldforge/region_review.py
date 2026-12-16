"""Read-only regional contract: conservative routes, icon identity, source linkage.
The trigger radius is explicitly a planning assumption, not a measured sprite radius.
The limited C reader handles only the authored Northroad tables and two naval switches.
Unknown preprocessor syntax fails closed; no allocation or terrain mutation is performed.
"""
import hashlib
import re
from collections import deque
from pathlib import Path

import numpy as np
from scipy.ndimage import binary_dilation
from PIL import Image

WORLD = 'games/tbs/src/scene/world_map.c'
LOCAL = 'games/tbs/src/scene/northroad_scene_tables.inc'
SCENES = 'games/tbs/src/field/scenes.s'
HEADER = 'games/tbs/include/scene_tables.h'
NAVAL = 'games/tbs/include/ashfall_naval_pilot.h'


def clean(source):
    return re.sub(r'//[^\n]*|/\*.*?\*/', '', source, flags=re.S)


def array(source, name):
    m = re.search(r'\b' + re.escape(name) + r'\s*\[\s*\]\s*=\s*\{(.*?)\n\s*\};', source, re.S)
    if not m:
        raise ValueError('missing source table: ' + name)
    return m[1]


def select(source, switches):
    """Select only simple #if NAME / #else / #endif in the reviewed table."""
    stack = []
    active = True
    out = []
    for line in source.splitlines():
        d = line.strip()
        if d.startswith('#if '):
            name = d[4:].strip()
            if name not in switches:
                raise ValueError('unreviewed table conditional: ' + name)
            stack.append((active, switches[name], False))
            active = active and switches[name]
        elif d == '#else' and stack and not stack[-1][2]:
            parent, value, _ = stack[-1]
            stack[-1] = parent, value, True
            active = parent and not value
        elif d == '#endif' and stack:
            active = stack.pop()[0]
        elif d.startswith('#'):
            raise ValueError('unreviewed table directive: ' + d)
        elif active:
            out.append(line)
    if stack:
        raise ValueError('unterminated table conditional')
    return '\n'.join(out)


def source_review(plan, root):
    paths = (WORLD, LOCAL, SCENES, HEADER, NAVAL)
    raw = {p: (root / p).read_text() for p in paths}
    world, local, scenes, header, naval = (clean(raw[p]) for p in paths)
    switches = {}
    for name in ('ASHFALL_NAVAL_EASTERN', 'ASHFALL_NAVAL_CAMPAIGN_DRAFT'):
        m = re.search(r'#define\s+' + name + r'\s+([01])\b', naval)
        if not m:
            raise ValueError('unknown source default: ' + name)
        switches[name] = bool(int(m[1]))
    table = select(array(world, 'gWorldMapActorTemplates'), switches)
    if '{ SCENE_TABLE_END }' not in table:
        raise ValueError('missing ordinary actor sentinel')
    count = len(re.findall(r'^\s*\{', table.split('{ SCENE_TABLE_END }')[0], re.M))
    start = int(re.search(r'ACTOR_FIRST_PLACED\s*=\s*(\d+)', header)[1])
    last = int(re.search(r'CONTACT_LAST_ACTOR\s*=\s*(\d+)', world)[1])
    capacity = last - start + 1
    exits = array(world, 'gWorldMapExits')
    arrivals = array(world, 'gWorldSceneEntrances')
    result = []
    problems = []
    missing = 0
    for site in plan['sites']:
        name = site['scene']; entrance = site['entrance']; slug = site['slug']
        row = re.findall(r'^\s*scene\s+' + re.escape(name) + r'\s*,[^\n]*,\s*(0x[0-9a-fA-F]+|\d+)\s*$', scenes, re.M)
        ent = array(local, 's' + name + 'Entrances')
        ex = array(local, 's' + name + 'Exits')
        entry = bool(re.search(r'\{\s*' + str(entrance) + r'\s*,', ent))
        row_ok = len(row) == 1 and int(row[0], 0) == site['map_row']
        inbound = re.findall(r'SCENE_EXIT\s*\(\s*(\w+)\s*,\s*' + re.escape(name) + r'\s*,\s*' + str(entrance) + r'\s*\)', exits)
        outbound = re.findall(r'SCENE_EXIT\s*\(\s*(\w+)\s*,\s*WorldMap\s*,\s*(\w+)\s*\)', ex)
        matches = []
        for exit_id, arrival_id in outbound:
            for m in re.finditer(r'\{\s*' + re.escape(arrival_id) + r'\s*,\s*\w+\s*,\s*(\d+)\s*,\s*-?\d+\s*,\s*(\d+)\s*,', arrivals):
                if [int(m[1]), int(m[2])] == site['candidate_return']:
                    matches.append(dict(local_exit=exit_id, world_arrival=arrival_id))
        paired = len(inbound) == 1 and len(matches) == 1
        if not row_ok or not entry:
            problems.append(f'{slug}: missing or mismatched local map/entrance')
        if not paired:
            missing += 1
        result.append(dict(slug=slug, local_map_matches=row_ok, local_entrance_exists=entry,
                           inbound_exit_tokens=inbound, outbound_exit_tokens=outbound,
                           matching_return_records=matches, reciprocal_table_records=paired,
                           trigger_registration='unverified', native_verified=False))
    free = max(0, capacity-count)
    if count > capacity:
        problems.append('ordinary actor templates exceed contact actor range')
    # Missing reciprocal records are not proof that a slot is unallocated, so this
    # is explicitly a budget for *additional* dedicated actors, not an allocator.
    return dict(default_switches=switches, actor_budget=dict(first=start,last=last,capacity=capacity,
                ordinary_templates=count,unused_append_slots=free,requested_additional=len(plan['sites']),
                append_only_shortfall=max(0,len(plan['sites'])-free)),
                sites=result,missing_reciprocal_records=missing,problems=problems,
                source_hashes={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in paths},
                note='Source-default ordinary table only; no slot reclamation, conditional trigger or compiled actor proof.')


def icon_identity(path):
    with Image.open(path) as im:
        if im.mode != 'P' or im.size != (32,32):
            raise ValueError('expected indexed 32x32 icon')
        rgba = np.array(im.convert('RGBA'))
    alpha = rgba[:,:,3]
    rgba[alpha==0] = 0
    return dict(visible_pixels=int((alpha>0).sum()),transparent_pixels=int((alpha==0).sum()),
                partial_alpha_pixels=int(((alpha>0)&(alpha<255)).sum()),
                visual_sha256=hashlib.sha256(rgba.tobytes()).hexdigest(),
                touches_canvas_edge=bool(alpha[0].any() or alpha[-1].any() or alpha[:,0].any() or alpha[:,-1].any()))


def distances(mask, start):
    # Four-way BFS: no diagonal corner cuts; integer world-pixel distances.
    h,w=mask.shape; dist=np.full((h,w),-1,dtype=np.int32)
    if not mask[start]:
        return dist
    q=deque([start]);dist[start]=0
    while q:
        y,x=q.popleft();d=dist[y,x]+4
        for yy,xx in ((y-1,x),(y+1,x),(y,x-1),(y,x+1)):
            if 0<=yy<h and 0<=xx<w and mask[yy,xx] and dist[yy,xx]<0:
                dist[yy,xx]=d;q.append((yy,xx))
    return dist


def routes(plan, dry, radius):
    x0,z0,x1,z1=plan['region']
    yy,xx=np.ogrid[z0:z1:4,x0:x1:4]
    points=[('port',plan['existing_port']['icon'],plan['existing_port']['return_position'])]
    points += [(s['slug'],s['world_icon_position'],s['candidate_return']) for s in plan['sites']]
    problems=[]; masks=[]; indexes=[]
    for slug,icon,ret in points:
        for p in (icon,ret):
            if len(p)!=2 or any(type(v) is not int or v%4 for v in p) or not (x0<=p[0]<x1 and z0<=p[1]<z1):
                raise ValueError(slug+': point must be aligned and in region')
        masks.append((abs(xx-icon[0])+abs(yy-icon[1]))<radius)
        indexes.append(((ret[1]-z0)//4,(ret[0]-x0)//4))
    occupied=np.sum(masks,axis=0)
    safe=dry & (occupied==0)
    for i,(slug,_,_) in enumerate(points):
        if occupied[indexes[i]]:
            problems.append(slug+': return inside modeled contact zone')
        if (masks[i] & (occupied>1)).any():
            problems.append(slug+': overlapping modeled contact zones')
        if not (dry & masks[i] & (occupied==1)).any():
            problems.append(slug+': no clear modeled contact cell')
    results=[]
    # First contact only, not a route that crosses a trigger on the way elsewhere.
    approaches=[binary_dilation(dry&m&(occupied==1)) & safe for m in masks]
    for i,(slug,_,_) in enumerate(points):
        d=distances(safe,indexes[i])
        for j,(target,_,_) in enumerate(points):
            valid=d[approaches[j] & (d>=0)]
            n=int(valid.min())+4 if valid.size else None
            results.append(dict(origin=slug,destination=target,distance_px=n))
            if n is None:
                problems.append(f'{slug} -> {target}: no trigger-avoiding approach')
    return dict(radius_px=radius,radius_basis='authored hypothetical Manhattan contact radius; not native',
                routes=results,problems=problems,walkable_safe_samples=int(safe.sum()))


def review(plan, root, dry):
    c=plan['regional_contract']
    if not isinstance(c,dict) or set(c)!={'schema','modeled_contact_radius_px'} or c['schema']!=1:
        raise ValueError('expected schema-1 regional_contract')
    radius=c['modeled_contact_radius_px']
    if type(radius) is not int or not 4<=radius<=128 or radius%4:
        raise ValueError('contact radius must be aligned and between 4 and 128')
    route=routes(plan,dry,radius); source=source_review(plan,root)
    problems=route['problems']+source['problems']; warnings=[]; seen={}; icons=[]
    for s in plan['sites']:
        path=(root/s['icon']).resolve()
        if not path.is_relative_to(root):
            raise ValueError('out-of-root icon')
        a=icon_identity(path);slug=s['slug']; h=a['visual_sha256']
        if h in seen: problems.append(slug+': visually duplicate icon of '+seen[h])
        seen[h]=slug
        if not a['visible_pixels'] or not a['transparent_pixels'] or a['partial_alpha_pixels']:
            problems.append(slug+': icon requires visible art and binary transparency')
        if a['touches_canvas_edge']: warnings.append(slug+': icon touches canvas edge; artist review required')
        icons.append(dict(slug=slug,**a))
    blockers=[]
    if source['actor_budget']['append_only_shortfall']:
        blockers.append('insufficient append-only world contact actor slots; coordinate allocation')
    if source['missing_reciprocal_records']:
        blockers.append('reciprocal source table records missing or mismatched')
    return dict(status='failed' if problems else 'review_required',problems=problems,blockers=blockers,
                warnings=warnings,route_review=route,source_review=source,icons=icons,native_verified=False)
