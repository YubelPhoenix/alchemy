"""Authored Dunforge floor geometry and conservative static shortcut review.

A shortcut cut is a diagnostic blocked-cell set, not a gate implementation.
All movement measurements use the existing native-terrain simulation.
"""
from collections import deque
import mapfab

need = mapfab.need
DIRS = ((1,0),(-1,0),(0,1),(0,-1))


def neighbors(cell):
    return {(cell[0]+dx,cell[1]+dy) for dx,dy in DIRS}


def cells(rects, width, height, edge=False):
    need(isinstance(rects,list) and rects, 'nonempty rectangle list required')
    result=set()
    for r in rects:
        need(len(r)==4 and all(type(v) is int for v in r), 'rectangle requires four integers')
        x,y,w,h=r
        margin=0 if edge else 2
        need(w>0 and h>0 and margin<=x and margin<=y and x+w<=width-margin and y+h<=height-margin,
             f'rectangle {r} outside safe floor bounds')
        result.update((cx,cy) for cx in range(x,x+w) for cy in range(y,y+h))
    return result


def adjacent(a,b):
    return any(neighbors(p)&b for p in a)


def connected(mask, adjacent_to=None, components=False):
    """Connected components on the declared geometry (not terrain simulation)."""
    todo=set(mask); parts=[]
    while todo:
        start=min(todo); todo.remove(start); part={start}; queue=[start]
        for p in queue:
            more=neighbors(p)&todo; todo-=more; part|=more; queue.extend(sorted(more))
        parts.append(part)
    if components:
        return [p for p in parts if adjacent_to is None or adjacent(p,adjacent_to)]
    return len(parts)==1


def distances(graph, start, blocked=frozenset()):
    if start in blocked or start not in graph:
        return {}
    result={start:0}; queue=deque([start])
    while queue:
        p=queue.popleft()
        for q in graph[p]:
            if q not in result and q not in blocked:
                result[q]=result[p]+1; queue.append(q)
    return result


def furnishing_ops(floor, entries, plan):
    """Use Assetforge's ground-preserving reviewed placement inside an authored chamber.

    Reserve its irregular exterior, corridor mouths and all gameplay anchors.
    No donor collision, elevation or scene triggers are copied onto the floor.
    """
    from assetforge import anchor_halo, verify_outdoor, upper_art_identity
    need(isinstance(plan,list) and plan, 'chamber furnishing requires a nonempty list')
    used=set(); chamber_modes={}; ops=[]
    anchors=set(floor.anchors)|{tuple(p['cell']) for p in floor.points}|{(e['x'],e['y']) for e in entries}
    mouths={p for mask in floor.link_masks for p in mask}
    mouths|=set().union(*(cells([r],floor.W,floor.H,edge=True) for r in floor.approaches(floor.W,floor.H)))
    for item in plan:
        need(isinstance(item,dict) and {'chamber','count','props'}<=set(item)<={'chamber','count','props','min_distinct_art','focus','radius','cluster'}, 'invalid chamber furnishing contract')
        name=item['chamber']; cluster=item.get('cluster')
        need(name in floor.ids, 'unknown furnishing chamber')
        if 'cluster' in item:
            need(isinstance(cluster,str) and cluster.strip() and 'focus' in item and 'radius' in item,
                 'named furnishing cluster requires nonempty identity and focus/radius')
        mode=cluster is not None
        need(name not in chamber_modes or (mode and chamber_modes[name]), 'repeated furnishing chamber requires named clusters throughout')
        need((name,cluster) not in used, 'duplicate furnishing cluster')
        chamber_modes[name]=mode; used.add((name,cluster)); i=floor.ids.index(name); mask=floor.room_masks[i]; box=floor.rooms[i]
        need(type(item['count']) is int and 1<=item['count']<=16 and isinstance(item['props'],list) and item['props'], 'invalid chamber furnishing count or donors')
        for p in item['props']:
            r=verify_outdoor(p)
            need(not r['edge_contacts'] and not r['native_collision_differs'], 'chamber furnishing needs complete native footprint without ambiguous edges')
        x,y,w,h=box
        reserved=anchor_halo(anchors|mouths)|({(xx,yy) for xx in range(x,x+w) for yy in range(y,y+h)}-mask)
        op=dict(op='furnish_outdoor', rect=list(box), props=item['props'], count=item['count'], elevation=0,
                reserved=[list(p) for p in sorted(reserved)])
        if 'min_distinct_art' in item:
            n=item['min_distinct_art']
            need(type(n) is int and 1<=n<=item['count'] and n<=len({upper_art_identity(p) for p in item['props']}), 'invalid chamber artwork diversity')
            op.update(min_distinct=n,diversity_by_art=True)
        if 'focus' in item or 'radius' in item:
            f=item.get('focus'); r=item.get('radius')
            need(isinstance(f,list) and len(f)==2 and all(type(v) is int for v in f) and tuple(f) in mask and type(r) is int and 0<=r<=64, 'invalid chamber furnishing focus')
            op.update(focus=f,radius=r)
        ops.append(op)
    return ops


def review(floor, fm, spec, seen):
    import sim
    problems=[]
    planned=set().union(*floor.room_masks,*floor.link_masks,
                        *(cells([r],floor.W,floor.H,edge=True) for r in floor.approaches(floor.W,floor.H)))
    # Exclude edge trigger cells from required floor coverage; trigger mapping is a native test.
    interior={p for p in planned if 0<p[1]<floor.H-1}
    valid={p for p in seen if fm.kind(fm.cell(*p)) not in ('blocked','unknown')}
    # Only actual Assetforge placements from the declared room operations may
    # explain missing floor. An arbitrary wall or a user-listed exception cannot.
    furnishing=spec['generator']['architecture']['plan'].get('furnishing')
    solid=set(); expected_count=0; chamber_furnishing=[]
    records=getattr(fm.b,'outdoor_furnishing',[])
    if furnishing is not None:
        ops=furnishing_ops(floor,spec['entrances']+spec.get('npcs',[]),furnishing)
        actual=[o for sec in spec['sections'] for o in sec['ops'] if o['op']=='furnish_outdoor']
        if actual!=ops: problems.append('chamber furnishing operations differ from declared contract')
        expected_count=sum(o['count'] for o in ops)
        if len(records)!=expected_count: problems.append('chamber furnishing placement count mismatch')
        from assetforge import anchor_halo, upper_art_identity
        offset=0
        for item,op in zip(furnishing,ops):
            mask=floor.room_masks[floor.ids.index(item['chamber'])]
            donors={p['reviewed_outdoor']['sha256']:p for p in op['props']}
            selected=records[offset:offset+op['count']]; offset+=op['count']; ids=set()
            for r in selected:
                p=donors.get(r['review_sha256']); x,y=r['at']
                if p is None or r['source']!=p['source'] or list(r['origin'])!=list(p['origin']) or not {(x+dx,y+dy) for dx in range(p['w']) for dy in range(p['h'])}<=mask:
                    problems.append('chamber furnishing outside assigned room or donor pool'); continue
                if 'focus' in op and abs(x+p['w']//2-op['focus'][0])+abs(y+p['h']-1-op['focus'][1])>op['radius']:
                    problems.append('chamber furnishing outside declared focus')
                ids.add(upper_art_identity(p))
            if len(ids)<item.get('min_distinct_art',1): problems.append('chamber artwork diversity not satisfied')
            chamber_furnishing.append(dict(chamber=item['chamber'],role=floor.roles[floor.ids.index(item['chamber'])],objects=len(selected),distinct_artwork=len(ids),**({'cluster':item['cluster']} if 'cluster' in item else {})))
        protected=anchor_halo(set(floor.anchors)|{tuple(p['cell']) for p in floor.points}|{(e['x'],e['y']) for e in spec['entrances']+spec.get('npcs',[])})
        for r in records:
            x,y=r['at']; footprint={(x+dx,y+dy) for dx,dy in r['solid']}
            if (not footprint or footprint&protected or footprint&solid or not any(footprint<=m for m in floor.room_masks)
                or any(not fm.in_bounds(*p) or fm.kind(fm.cell(*p))!='blocked' or not fm.b.m.owner[p[1]*floor.W+p[0]]
                       or fm.b.m.owner[p[1]*floor.W+p[0]][2]!='assetforge_outdoor' for p in footprint)):
                problems.append('unproven or unsafe chamber furnishing footprint'); continue
            solid|=footprint
    elif records:
        problems.append('undeclared chamber furnishing')
    lost=interior-valid-solid; leak=valid-planned
    if lost: problems.append(f'{len(lost)} planned interior floor cells not reachable')
    if leak: problems.append(f'{len(leak)} reachable cells outside declared geometry')
    stray={ (x,y) for y in range(floor.H) for x in range(floor.W) if (x,y) not in planned
            and fm.kind(fm.cell(x,y)) not in ('blocked','unknown') }
    if stray-leak: problems.append(f'{len(stray-leak)} isolated or unverified floor cells outside declared geometry')
    graph={p:[] for p in valid}
    for x,y in sorted(valid):
        for direction,(_,dx,dy) in sim.CARD.items():
            q=(x+dx,y+dy)
            if q in valid and sim.edge(fm,x,y,direction):
                graph[(x,y)].append(q)
    links=[]
    for (a,b),mask in zip(floor.edges,floor.link_masks):
        outside=valid-(floor.room_masks[a]|floor.room_masks[b]|mask)
        forward=distances(graph,floor.anchors[a],outside).get(floor.anchors[b])
        reverse=distances(graph,floor.anchors[b],outside).get(floor.anchors[a])
        if forward is None or reverse is None:
            problems.append(f'declared corridor {floor.ids[a]} / {floor.ids[b]} lacks independent two-way movement')
        links.append(dict(between=[floor.ids[a],floor.ids[b]],forward_cells=forward,reverse_cells=reverse))
    start=(spec['entrances'][0]['x'],spec['entrances'][0]['y'])
    targets=set(floor.anchors)|{tuple(p['cell']) for p in floor.points}|{(e['x'],e['y']) for e in spec['entrances']}
    # NPC anchors must be standable and interactable from a separate cell.
    for n in spec.get('npcs',[]):
        p=(n['x'],n['y'])
        if p not in graph or not graph[p]: problems.append(f'actor at {p} has no valid approach')
    actor_cells={(n['x'],n['y']) for n in spec.get('npcs',[])}
    # Do not silently use actors as walk-through shortcuts: approximate their static occupancy.
    access_targets=targets-actor_cells
    def missing(blocked):
        reached=distances(graph,start,blocked|actor_cells)
        inaccessible=access_targets-set(reached)
        inaccessible|={p for p in actor_cells if not any(p in graph[q] for q in neighbors(p)&set(reached))}
        return inaccessible
    if missing(set()): problems.append('required targets unreachable with actor anchors occupied')
    cuts=set().union(*(s['cut'] for s in floor.shortcuts))
    if cuts and missing(cuts): problems.append('closing all optional shortcuts strands required targets')
    if 'key' in floor.roles and 'boss' in floor.roles:
        key=floor.anchors[floor.roles.index('key')]
        boss=floor.room_masks[floor.roles.index('boss')]
        reach=distances(graph,start,cuts|actor_cells|boss)
        if not any(key in graph[q] for q in neighbors(key)&set(reach)):
            problems.append('key interaction is inaccessible before entering the boss chamber')
    shortcuts=[]
    for s in floor.shortcuts:
        # Use unoccupied movement graph to measure corridor advantage between room anchors.
        # NPC occupancy is checked separately above; this distance is not a native travel time.
        open_distance=distances(graph,s['a']).get(s['b'])
        closed_distance=distances(graph,s['a'],s['cut']).get(s['b'])
        saved=closed_distance-open_distance if closed_distance is not None and open_distance is not None else None
        if saved is None or saved<=0:
            problems.append(f"shortcut {s['between']} is not a useful optional route")
        if missing(s['cut']): problems.append(f"shortcut {s['between']} closed strands targets")
        shortcuts.append(dict(between=s['between'],open_cells=open_distance,closed_cells=closed_distance,cells_saved=saved,
                              cut_cells=[list(p) for p in sorted(s['cut'])]))
    return dict(chambers=[dict(id=i,role=r,area=len(mask),bounding_area=box[2]*box[3])
                          for i,r,mask,box in zip(floor.ids,floor.roles,floor.room_masks,floor.rooms)],
                planned_cells=len(planned),reachable_cells=len(valid),furnished_cells=[list(p) for p in sorted(solid)],furnished_objects=len(records),chamber_furnishing=chamber_furnishing,missing_cells=[list(p) for p in sorted(lost)],
                unexpected_cells=[list(p) for p in sorted(leak)],isolated_unplanned_cells=[list(p) for p in sorted(stray-leak)],
                links=links,interest_points=floor.points,shortcuts=shortcuts,
                problems=problems,evidence='static terrain; shortcut blocked cells and interest points are diagnostic only')
