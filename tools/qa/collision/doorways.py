"""Source-derived Alderwatch doorway round-trip scenarios.

Each scenario starts from a disposable exterior fixture on the native return
position. All transitions are triggered by normal controller input. A scenario
is not continuous campaign progression, nor a test of the route from the gate.
"""
import argparse
import json
from pathlib import Path
import re
import core
import sim

TABLE = 'games/tbs/src/scene/alderwatch_scene_tables.inc'
INTERIORS = ('inn','item_shop','hall','west_home','weapon_shop','east_home','south_home')

def generate(root=None):
    root = core._find_root(root)
    exterior = core.Map(root, 'alderwatch/exterior')
    text = (root / TABLE).read_text()
    returns = {e['name']: e['pixel'] for e in sim.parse_entrances(root, TABLE, 'sAlderwatchEntrances')}
    for name in INTERIORS:
        cap = ''.join(p.title() for p in name.split('_'))
        door = f'ALDERWATCH_{name.upper()}_DOOR'
        ret = f'ALDERWATCH_{name.upper()}_RETURN'
        if not re.search(r'SCENE_EXIT\('+door+r',\s*Alderwatch'+cap+r',\s*1\)', text) or not re.search(r'SCENE_EXIT\(1,\s*Alderwatch,\s*'+ret+r'\)', text):
            raise ValueError(f'{name}: missing reciprocal exit definition')
        match = re.search(r'\b'+door+r'\s*=\s*(\d+)',text)
        if not match: raise ValueError(f'{name}: missing door ID')
        event = int(match[1]); x,z = returns[ret]; gx,gz = exterior.actor_cell(x,z)
        if exterior.cell(gx,gz)['behavior'] != 0 or exterior.cell(gx,gz-1)['behavior'] != event or not sim.edge(exterior,gx,gz,'N'):
            raise ValueError(f'{name}: return cell has no direct northward door approach')
        interior = core.Map(root, 'alderwatch/'+name)
        spawn = sim.parse_entrances(root, TABLE, 'sAlderwatch'+cap+'Entrances')[0]['pixel']
        ix,iz = spawn; igx,igz = interior.actor_cell(ix,iz)
        if interior.cell(igx,igz)['behavior'] != 0 or interior.cell(igx,igz+1)['behavior'] != 1 or not sim.edge(interior,igx,igz,'S'):
            raise ValueError(f'{name}: entry cell has no direct southward exit approach')
        # A doorway may face a path running sideways, not south. Do not
        # require a player to cross an intentional bush/fence after returning.
        departure = None
        for direction in ('S','E','W'):
            _,dx,dz=sim.CARD[direction]
            if exterior.kind(exterior.cell(gx+dx,gz+dz)) == 'walkable' and sim.edge(exterior,gx,gz,direction):
                departure=[x+16*dx,z+16*dz]; break
        if departure is None: raise ValueError(f'{name}: no safe departure from exterior return cell')
        scene = 'SceneId_Alderwatch'+cap
        yield dict(name='alderwatch_door_'+name, note='Independent diagnostic start at exterior return position; actual reciprocal walking transitions and spawn verification, no state writes during play.',
                   start=dict(mode='diagnostic',scene='SceneId_Alderwatch',entrance=1,xz=[x,z],flags=['0xa11']),
                   steps=[{'expect':{'scene':'SceneId_Alderwatch','near':[x,z,6],'dialogue':'closed'},'label':'exterior start'},
                          {'walk_to':[x,z-20],'tol':2,'budget':12,'expect_scene':scene},
                          {'wait':1.2},{'expect':{'scene':scene,'near':[ix,iz,10],'dialogue':'closed'},'label':'correct interior spawn'},
                          {'shot':'entered'},
                          {'walk_to':[ix,iz+24],'tol':2,'budget':12,'expect_scene':'SceneId_Alderwatch'},
                          {'wait':1.2},{'expect':{'scene':'SceneId_Alderwatch','near':[x,z,10],'dialogue':'closed'},'label':'correct exterior return'},
                          {'shot':'returned'},
                          {'walk_to':departure,'tol':5,'budget':12,'expect_scene':'SceneId_Alderwatch'},
                          {'expect':{'scene':'SceneId_Alderwatch','near':departure+[6],'dialogue':'closed'},'label':'ordinary control restored after return'},
                          {'shot':'control-restored'}])

def main():
    p=argparse.ArgumentParser(); p.add_argument('--root'); p.add_argument('--out',required=True); a=p.parse_args()
    out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    plans=list(generate(a.root))
    for plan in plans: (out/(plan['name']+'.json')).write_text(json.dumps(plan,indent=2)+'\n')
    print(f'{len(plans)} source-derived reciprocal door plans (STATIC planning only)')
if __name__=='__main__': main()
