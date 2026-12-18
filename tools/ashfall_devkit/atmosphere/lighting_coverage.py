"""Read the actual Lightingforge scene policy and bind diagnostic routes.

Registration is not evidence that a map is correctly rendered. Unreviewed
scenes remain untested, and reserved regions are never admitted by this tool.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[3]
HEADER = Path('games/tbs/include/ashfall_day_night.h')
SCENES = Path('games/tbs/include/scene_ids.h')
ROUTES = Path('tools/ashfall_devkit/runner/scenarios')
# Explicit review of optional locations and existing reciprocal door routes.
ROUTE_BINDINGS = {
    'mournhollow': ('pass457/mournhollow-east-lane-roundtrip.json', 'SceneId_MournhollowEastHome'),
    'veilrest': ('veilrest-kitchen-roundtrip.json', 'SceneId_VeilrestKitchen'),
    'forsaken-parish': ('parish-mender-roundtrip.json', 'SceneId_ParishMenderHome'),
    'blackmere': ('blackmere-home-roundtrip.json', 'SceneId_BlackmereHome'),
    'eldermere': ('pass459/round218/door-1.json', 'SceneId_NorthroadEldermereIn01'),
}
PHASES = {'day':30000, 'dusk':72700, 'night':90000, 'dawn':2700}


def require(ok, message):
    if not ok: raise ValueError(message)


def policies(header, declarations):
    """Reject policy drift rather than treating a textual guess as coverage."""
    declared = set(re.findall(r'^extern char (SceneId_\w+);$', declarations, re.M))
    result = {}
    for key in ('TOWN', 'DUNGEON'):
        lines = header.splitlines()
        prefix = f'#define ASHFALL_OUTDOOR_{key}(scene) (\\'
        require(lines.count(prefix)==1, f'{key}: unexpected policy declaration')
        i = lines.index(prefix)+1
        while True:
            require(i < len(lines), 'unterminated policy')
            match = re.fullmatch(r'\s*\(scene\) == \(s16\)\(s32\)&(SceneId_\w+)( \|\| \\|\))', lines[i])
            require(match, f'{key}: unexpected policy clause: {lines[i]}')
            scene, tail = match.groups()
            require(scene in declared and scene not in result, f'duplicate or undeclared scene {scene}')
            require(not re.search('Nythera|Moonlight', scene, re.I), 'protected moonlight policy changed')
            result[scene] = key.lower()
            if tail==')':break
            i += 1
    return result


def compile_matrix(root=ROOT):
    header=(root/HEADER).read_text(); scenes=(root/SCENES).read_text()
    registered=policies(header,scenes)
    routes=[]
    for name,(path,interior) in ROUTE_BINDINGS.items():
        raw=(root/ROUTES/path).read_bytes(); sc=json.loads(raw); start=sc['start']; scene=start['scene']
        require(start['mode']=='diagnostic' and registered.get(scene)=='town', f'{name}: expected registered optional town')
        expected=[s['expect']['scene'] for s in sc['steps'] if 'scene' in s.get('expect',{})]
        require(interior in expected and expected[-1]==scene and interior not in registered, f'{name}: reciprocal protected interior contract missing')
        routes.append(dict(id=name,route=path,route_sha256=hashlib.sha256(raw).hexdigest(),scene=scene,interior=interior,phases=PHASES))
    targeted={r['scene'] for r in routes}
    return dict(schema=1,header_sha256=hashlib.sha256(header.encode()).hexdigest(),source_registered=registered,
                registered_count=len(registered),targeted_count=len(targeted),routes=routes,
                outside_this_matrix=sorted(set(registered)-targeted),native_status='not_run',
                scope='Registered outdoor policy only, not completeness of map registration. Five reviewed optional routes; no mandatory natural playthrough, no reserved scenes.')


def main(argv):
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);a=p.parse_args(argv)
    matrix=compile_matrix();a.out.write_text(json.dumps(matrix,indent=2)+'\n');print(json.dumps({k:matrix[k] for k in ('registered_count','targeted_count','native_status')}));return 0
