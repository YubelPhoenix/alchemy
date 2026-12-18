"""Read-only review of proposed local sites against the current authored terrain.

A site passing this check is NOT installed or approved. Engine trigger radii,
actor allocation, reciprocal scene exits, visited flags and native travel remain
independent gates. Never regenerate terrain to validate an existing proposal.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from scipy.ndimage import label, minimum_filter
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'runner'))
from naval_extended_world import ExtendedTerrain, EXTENT, ROOT, TABLE


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def review(plan, root=ROOT, clearance=8):
    root = Path(root).resolve()
    problems = []
    table_hash = digest(root / TABLE)
    if plan.get('source_table_sha256') != table_hash:
        return dict(status='failed', problems=['stale world table hash'], sites=[], native_verified=False)
    bounds = plan['region']
    if len(bounds) != 4 or any(type(v) is not int or v % 4 for v in bounds):
        raise ValueError('region must be four-pixel aligned')
    x0,z0,x1,z1 = bounds
    if not (0 <= x0 < x1 <= EXTENT and 0 <= z0 < z1 <= EXTENT):
        raise ValueError('region outside current world')
    if type(clearance) is not int or clearance < 0 or clearance % 4:
        raise ValueError('clearance must be a non-negative multiple of four pixels')
    t = ExtendedTerrain(root, block_rows=656)
    raster = np.zeros(((z1-z0)//4,(x1-x0)//4), dtype=np.uint8)
    omitted = 0
    for zi,z in enumerate(range(z0,z1,4)):
        for xi,x in enumerate(range(x0,x1,4)):
            try:
                raster[zi,xi] = t.collision(x,z)
            except ValueError:
                omitted += 1  # no inference of ocean or dry land
    dry = minimum_filter(np.isin(raster,[5,7,8]), size=1+2*(clearance//4), mode='constant', cval=0)
    components,_ = label(dry)
    def component(point):
        if not isinstance(point,(list,tuple)) or len(point)!=2 or any(type(v) is not int for v in point):
            return 0
        x,z=point
        return int(components[(z-z0)//4,(x-x0)//4]) if x0<=x<x1 and z0<=z<z1 else 0
    home=component(plan['existing_port']['return_position'])
    if not home:
        problems.append('port return has no clear walking component')
    seen_slugs=set(); seen_dest=set(); seen_icons=set(); seen_positions=set(); results=[]
    for s in plan['sites']:
        issues=[]
        slug=s['slug']; dest=(s['scene'],s['entrance']); pos=tuple(s['world_icon_position'])
        if slug in seen_slugs or dest in seen_dest or pos in seen_positions:
            issues.append('duplicate site identity, destination or icon position')
        seen_slugs.add(slug); seen_dest.add(dest); seen_positions.add(pos)
        a,b=component(pos),component(s['candidate_return'])
        if not home or a!=home or b!=home:
            issues.append('site icon or return is not on port walking component')
        if pos==tuple(s['candidate_return']):
            issues.append('return coincides with icon; trigger clearance unresolved')
        icon=(root/s['icon']).resolve()
        if not icon.is_relative_to(root) or not icon.is_file():
            issues.append('missing or out-of-root icon')
        else:
            h=digest(icon)
            if h!=s['icon_sha256'] or h in seen_icons:
                issues.append('stale or duplicate icon artwork')
            seen_icons.add(h)
            with Image.open(icon) as im:
                if im.size!=(32,32) or im.mode!='P':
                    issues.append('icon must be 32x32 indexed artwork')
        problems.extend(f'{slug}: {i}' for i in issues)
        results.append(dict(slug=slug,icon_component=a,return_component=b,problems=issues,
                            installation='unverified',native_verified=False))
    resources = [TABLE, 'games/tbs/src/map/default/metatiles.tsv', 'games/tbs/src/map/default/collision.txt']
    result = dict(status='failed' if problems else 'static_pass',problems=problems,sites=results,
                source_table_sha256=table_hash,clearance_px=clearance,omitted_samples=omitted,
                resource_hashes={str(p):digest(root/p) for p in resources if (root/p).is_file()},
                port_component=home,native_verified=False,
                pending=['Claude geography approval','actor/sprite allocation','trigger extents and safe return','reciprocal scene exit','pause marker and visited flags','native traversal and save/continue'])
    if 'regional_contract' in plan and not problems:
        from region_review import review as regional_review
        regional = regional_review(plan, root, dry)
        result['regional_review'] = regional
        result['status'] = regional['status']
        result['problems'].extend(regional['problems'])
        result['resource_hashes'].update(regional['source_review']['source_hashes'])
        result['resource_hashes'].update({s['icon']: digest(root/s['icon']) for s in plan['sites']})
    return result


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('plan',type=Path);p.add_argument('--root',type=Path,default=ROOT)
    p.add_argument('--clearance',type=int,default=8)
    a=p.parse_args(argv);r=review(json.loads(a.plan.read_text()),a.root,a.clearance)
    print(json.dumps(r,indent=2))
    return {'static_pass': 0, 'failed': 1, 'review_required': 2}[r['status']]

if __name__=='__main__':
    sys.exit(main())
