"""Validate the exact native battle a generated quest will request.

Source tables only: fixed defeated-count contracts are intentionally refused for
variable-size formations. No native fight, victory or reward claim is implied.
"""
import hashlib
from pathlib import Path
import re

import battleforge as bf


def review(battles, repo):
    root = Path(repo).resolve()
    tbs = root / 'games/tbs'
    rels = ('include/enemy_ids.h', 'include/heart_campaign.h',
            'include/unit/overworld/overworld.h', 'include/field/encounter_zone.h',
            'src/overworld/encounter_zones.c', 'src/battle/formations.c',
            'src/game/enemies.c', 'src/overworld/overworld/encounter.c')
    hashes = {str(tbs / r): hashlib.sha256((tbs / r).read_bytes()).hexdigest() for r in rels}
    defs = bf._defines(tbs)
    text = (tbs / rels[2]).read_text()
    for key, value in re.findall(r'\b(ENCOUNTER_ZONE_\w+)\s*=\s*(\d+|0x[0-9a-fA-F]+)\s*[,}]', text):
        defs[key] = int(value, 0)
    # The engine uses exactly eight slots and a direct, unchecked table lookup.
    if not re.search(r'ENCOUNTER_GROUP_COUNT\s*=\s*8\b', (tbs / rels[3]).read_text()):
        raise ValueError('unsupported encounter slot layout')
    zones = bf.parse_array(tbs / rels[4], 'gEncounterZones', defs)
    formations = bf.parse_array(tbs / rels[5], 'gFormations', defs)
    enemies = bf.parse_array(tbs / rels[6], 'gEnemy_Definitions', defs)
    if enemies and enemies[-1]['fields'].get('name','').lower() == '\\xff':
        enemies = enemies[:-1]
    result = []
    for key, b in battles.items():
        def fail(reason):
            raise ValueError(f'battle {key}: {reason}')
        zone = defs.get(b['zone']); fid = b['formation'] if type(b['formation']) is int else defs.get(b['formation']); slot = b.get('slot', 0)
        if type(zone) is not int or not 0 <= zone < len(zones): fail('unresolved encounter zone')
        if type(slot) is not int or not 0 <= slot < 8: fail('slot outside native 0..7 range')
        if type(fid) is not int or not 0 < fid < len(formations): fail('unresolved or empty formation ID')
        entries = zones[zone]['fields'].get('enemies', [])
        if slot >= len(entries) or entries[slot] != fid: fail(f'zone {zone} slot {slot} does not select formation {fid}')
        f = formations[fid]['fields']
        ids, lo, hi = (f.get(k, []) for k in ('memberIds','minimumCounts','maximumCounts'))
        if any(len(x)>5 for x in (ids,lo,hi)): fail('invalid member array length')
        ids, lo, hi = ((x+[0]*5)[:5] for x in (ids,lo,hi))
        if any(type(a) is not int or type(z) is not int or not 0<=a<=z<=6 for a,z in zip(lo,hi)): fail('invalid formation count')
        if not 0 < sum(hi) <= bf.SLOTS: fail('invalid total count')
        if lo != hi: fail('variable formation counts cannot use fixed victory count')
        if type(b['enemies']) is not int or b['enemies'] != sum(hi): fail(f'victory count {b["enemies"]} does not equal fixed formation count {sum(hi)}')
        if any(type(i) is not int or not 0<=i<len(enemies) for i,n in zip(ids,hi) if n): fail('invalid enemy row')
        result.append(dict(key=key, zone=zone, slot=slot, formation=fid, defeated_count=sum(hi),
                           members=[dict(row=i,count=n) for i,n in zip(ids,hi) if n]))
    return dict(status='static_pass', native_status='unverified', bindings=result, inputs=hashes)
