"""Static source-derived talk-actor inventory for Alderwatch.

Approach candidates deliberately exclude cells occupied by NPC starts and
scripted waypoints. They are NOT proof of NPC collision, facing, native talk,
Mind Read, or natural progression. The runner's talk_actor assertion can
identify the actual scene talk request once a native scenario is executed.
"""
import argparse
import json
from pathlib import Path
import re
import core
import sim
import doorways


def inventory(root=None):
    root=core._find_root(root)
    table=(root/doorways.TABLE).read_text()
    result=[]
    for name in ('exterior',*doorways.INTERIORS):
        cfg=json.loads((root/f'tools/qa/collision/reach/{name}.json').read_text())
        m=core.Map(root,cfg['map'])
        entries=sim.parse_entrances(root,cfg['entrances']['file'],cfg['entrances']['array'])
        start=next(e['pixel'] for e in entries if e['name']==cfg['start']['entrance'])
        actors=sim.parse_actors(root,cfg['actors']['file'],cfg['actors']['array'])
        cap='' if name=='exterior' else ''.join(p.title() for p in name.split('_'))
        match=re.search(r'struct Trigger sAlderwatch'+cap+r'Triggers\[\]\s*=\s*\{(.*?)\n\};',table,re.S)
        if not match: raise ValueError(f'{name}: missing trigger table')
        ids={int(i) for i in re.findall(r'TRIGGER_TALK,\s*(\d+),',match[1])}
        # Alderwatch's actor template arrays are installed at ID 8 in row order.
        active=[(8+i,a) for i,a in enumerate(actors) if 8+i in ids]
        if {i for i,_ in active}!=ids: raise ValueError(f'{name}: talk trigger/actor inventory mismatch')
        occupied={m.actor_cell(*p) for _,a in active for p in [a['pixel'],*a['waypoints']]}
        seen,_=sim.reach(m,[m.actor_cell(*start)],occupied,strict=True)
        for actor_id,a in active:
            x,z=a['pixel']; candidates=[]
            for face,dx,dz in [('N',0,1),('S',0,-1),('E',-1,0),('W',1,0)]:
                for distance in (24,20,16,28):
                    p=[x+dx*distance,z+dz*distance]; c=m.actor_cell(*p)
                    if c and c in seen and c not in occupied and m.kind(m.cell(*c))=='walkable':
                        candidates.append(dict(pixel=p,face=face,cell=list(c),distance=distance))
            result.append(dict(map=name,id=actor_id,name=a['name'],pixel=a['pixel'],moving=bool(a['route']),waypoints=a['waypoints'],candidate_approaches=candidates,status='static-planned' if candidates else 'manual-review'))
    return {'evidence':'STATIC host model; actor cells and waypoint cells excluded; not native collision or dialogue evidence','actors':result}


def main():
    p=argparse.ArgumentParser();p.add_argument('--root');p.add_argument('--out',required=True);a=p.parse_args()
    result=inventory(a.root); Path(a.out).write_text(json.dumps(result,indent=2)+'\n')
    actors=result['actors'];print(f"{sum(bool(a['candidate_approaches']) for a in actors)}/{len(actors)} talk actors have static approach candidates; native verification still required")
if __name__=='__main__':main()
