"""Typed detached generation adapters for Forge Director (no installation)."""
import json
from pathlib import Path
import re
from PIL import Image
import forge_review as review

FIELDS = {'landscape': {'plan'}, 'map_build': {'recipe', 'image'},
          'composition_plan': {'template', 'image'}}
OUTPUTS = {'landscape': {'recipe', 'image'}, 'map_build': {'recipe', 'built', 'image'},
           'composition_plan': {'plan'}}
REFERENCE = re.compile(r'@([A-Za-z0-9][A-Za-z0-9_-]{0,79}):([a-z_]+)\Z')


def reference(value):
    m = REFERENCE.fullmatch(value) if isinstance(value, str) else None
    return m.groups() if m else None


def validate_generation(g):
    if not isinstance(g, dict) or g.get('kind') not in FIELDS or set(g) != {'kind'} | FIELDS[g['kind']] or any(not isinstance(v,str) or not v for v in g.values()):
        raise ValueError('invalid typed generation adapter')


def validate_links(stage, by_id):
    """Only direct producer links; a build cannot be paired with an unrelated recipe."""
    g = stage.get('generate'); c = stage.get('check'); fields = g or c or {}
    refs = {k:reference(v) for k,v in fields.items() if isinstance(v,str) and v.startswith('@')}
    for key, ref in refs.items():
        if ref is None or ref[0] not in stage['depends_on']:
            raise ValueError('artifact reference requires a direct producer dependency')
        producer = by_id[ref[0]].get('generate',{}).get('kind')
        if ref[1] not in OUTPUTS.get(producer,set()):
            raise ValueError('unknown producer artifact')
    if g:
        kind=g['kind']
        if kind=='landscape' and refs:
            raise ValueError('landscape plan must be an explicit input')
        if kind=='map_build' and (set(refs)!={'recipe','image'} or refs['recipe'][0]!=refs['image'][0] or refs['recipe'][1]!='recipe' or refs['image'][1]!='image' or by_id[refs['recipe'][0]]['generate']['kind']!='landscape'):
            raise ValueError('map build requires recipe and image from the same landscape producer')
        if kind=='composition_plan' and (set(refs)!={'image'} or refs['image'][1]!='image' or by_id[refs['image'][0]]['generate']['kind']!='map_build'):
            raise ValueError('composition plan requires a built map image')
    elif refs:
        if c['kind']=='map':
            if set(refs)!={'spec','built'} or refs['spec'][0]!=refs['built'][0] or refs['spec'][1]!='recipe' or refs['built'][1]!='built' or by_id[refs['spec'][0]]['generate']['kind']!='map_build':
                raise ValueError('map review requires recipe and disk build from the same producer')
        elif c['kind']=='visual_pixels':
            if set(refs)!={'plan'} or refs['plan'][1]!='plan' or by_id[refs['plan'][0]]['generate']['kind']!='composition_plan':
                raise ValueError('visual review requires the generated composition plan')
        else:
            raise ValueError('artifact binding unsupported for this check')


def resolve(fields, produced):
    return {k:str(produced[r[0]][r[1]]) if (r:=reference(v)) else v for k,v in fields.items()}


def inventory(path):
    path=Path(path)
    if path.is_symlink(): raise ValueError('symlink artifact refused')
    if path.is_file(): return {str(path):review.digest(path)}
    if not path.is_dir(): raise ValueError('artifact missing: '+str(path))
    out={}
    for f in sorted(path.rglob('*')):
        if f.is_symlink(): raise ValueError('symlink artifact refused')
        if f.is_file(): out[str(f)]=review.digest(f)
    if not out: raise ValueError('empty artifact directory')
    return out


def valid_resource_receipt(receipt, limits):
    if not limits: return True
    if not isinstance(receipt,dict) or receipt.get('status')!='passed' or receipt.get('limits')!=limits or receipt.get('violations')!=[]:
        return False
    actual=receipt.get('actual')
    return isinstance(actual,dict) and all(type(actual.get(k)) is int and 0<=actual[k]<=v for k,v in limits.items())


def run(g, timeout, work):
    inputs={}; outputs={}; result={}; kind=g['kind']
    def path(key):
        p=Path(g[key]); p=(review.ROOT/p).resolve() if not p.is_absolute() else p.resolve()
        inputs.update(inventory(p)); return p
    def finish(status, reason=None):
        row=dict(status=status,inputs=inputs,artifacts=outputs,tool=result)
        if reason: row['reason']=reason
        return row
    if kind=='landscape':
        plan=path('plan'); contract=json.loads(plan.read_text()); ref=contract['base']; base=(plan.parent/ref['path']).resolve(); inputs.update(inventory(base))
        # The library resolver is the same one used by Map Factory, not a second format.
        from map_factory.mapfab import library_path
        base_spec=json.loads(base.read_text()); lib=library_path(base_spec['library']).resolve(); inputs.update(inventory(lib))
        out=work/'landscape'; result=review.run_tool(review.HERE/'environmentforge.py',[plan,'--landscape','--out',out],timeout,out/'Landscape-Review.json')
        r=result.get('report')
        if not isinstance(r,dict): return finish('unverified','missing landscape report')
        if r.get('status')=='failed': return finish('failed','landscape generation rejected')
        if result.get('exit_code')!=0 or r.get('status')!='static_pass' or r.get('native_status')!='unverified' or r.get('visual_acceptance')!='not_evaluated' or r.get('base_sha256')!=inputs[str(base)] or r.get('library_sha256')!=inputs[str(lib)]:
            return finish('unverified','incomplete or inconsistent landscape receipt')
        recipe=out/'Landscape-Spec.json'; image=out/'After.png'
        if review.digest(recipe)!=r.get('recipe_sha256'): return finish('unverified','recipe fingerprint mismatch')
        limits={**base_spec.get('resource_budget',{}),**contract.get('resource_budget',{})}
        if limits and (json.loads(recipe.read_text()).get('resource_budget')!=limits or not valid_resource_receipt(r.get('resource_budget'),limits)):
            return finish('failed','missing or inconsistent generated resource budget')
        outputs.update(recipe=str(recipe),image=str(image))
    elif kind=='map_build':
        recipe=path('recipe'); image=path('image'); out=work/'map'; preview=work/'Preview.png'
        result=review.run_tool(review.HERE/'map_factory/mapfab.py',['build',recipe,'--out',out,'--preview',preview,'--provenance',work/'provenance'],timeout)
        r=result.get('report')
        if result.get('exit_code')!=0 or not isinstance(r,dict) or not r.get('files'): return finish('unverified','map build incomplete')
        if not valid_resource_receipt(r.get('resource_budget'),json.loads(recipe.read_text()).get('resource_budget',{})):
            return finish('failed','missing or inconsistent disk resource budget')
        for f in ('map.txt','metatiles.tsv','shapes.tsv'):
            if not (out/f).is_file(): return finish('unverified','map build missing '+f)
        with Image.open(image) as a, Image.open(preview) as b:
            a=a.convert('RGBA'); b=b.convert('RGBA')
            if a.size!=b.size or a.tobytes()!=b.tobytes(): return finish('failed','disk preview differs from generated landscape')
        copy=work/'Recipe.json'; copy.write_bytes(recipe.read_bytes())
        outputs.update(recipe=str(copy),built=str(out),image=str(preview))
    else:
        template=path('template'); image=path('image'); item=json.loads(template.read_text())
        if not isinstance(item,dict) or set(item)!={'id','context','reference','candidate','tile_size','window_size','max_window_unique','limits'} or set(item['candidate'])!={'rect'}:
            raise ValueError('expected one composition template with candidate rect only')
        ref=item['reference']['image']; p=(template.parent/ref['path']).resolve(); inputs.update(inventory(p))
        if inputs[str(p)]!=ref['sha256']: return finish('failed','reference image fingerprint mismatch')
        ref['path']=str(p); item['candidate']['image']={'path':str(image),'sha256':inputs[str(image)]}
        plan=work/'Composition-Plan.json'; plan.write_text(json.dumps(dict(schema=1,name='Generated composition',comparisons=[],composition_reviews=[item]),indent=2)+'\n')
        outputs['plan']=str(plan)
    # Fingerprint actual outputs, including every disk build member.
    for p in outputs.values(): inputs.update(inventory(p))
    return finish('static_pass')
