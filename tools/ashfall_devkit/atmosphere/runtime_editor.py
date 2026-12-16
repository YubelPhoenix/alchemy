"""Source-bound runtime authoring workspace. Never installs generated files.
Only explicitly implemented controls are editable; other effects are inspectable.
"""
import argparse
import copy
import hashlib
import json
from pathlib import Path
from PIL import Image
from atmosphereforge import m, require
from atmosphere import particles, fieldfx, wildlife, weather, routines, soundscape, regional, admission

ROOT = m.ROOT
SPECS = ROOT/'tools/ashfall_devkit/map_factory/specs'
SCENE = ROOT/'games/tbs/src/scene'
# No reserved areas or arbitrary generators/paths. Existing installed adapters only.
ADAPTERS = (
    ('fireflies','caer_vareth_fireflies',particles.author,'caer_vareth_fireflies.inc'),
    ('smoke','caer_vareth_smoke',particles.author,'caer_vareth_smoke.inc'),
    ('ripple','caer_vareth_ripple',fieldfx.author,'caer_vareth_ripple.inc'),
    ('cat','caer_vareth_garden_cat',wildlife.author,'caer_vareth_cat.inc'),
    ('wind','caer_vareth_wind',weather.author,'caer_vareth_wind.inc'),
    ('resident','caer_vareth_routine',routines.author,'caer_vareth_routine.inc'),
    ('sound','caer_vareth_soundscape',soundscape.author,'caer_vareth_sound.inc'),
    ('footprints','observatory_footprints',fieldfx.author,'observatory_footprint_sand.inc'),
    ('motes','observatory_optical_motes',particles.author,'observatory_motes.inc'),
)

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p): return json.loads(p.read_text())
def defaults(): return {'schema':1,'sound_radius':80,'ripple_cadence':64}
def validate(config):
    require(isinstance(config,dict) and set(config)==set(defaults()),'unknown runtime editor field')
    require(type(config['schema']) is int and config['schema']==1,'unsupported editor schema')
    require(type(config['sound_radius']) is int and config['sound_radius'] in (64,80,96),'unsupported sound radius')
    require(type(config['ripple_cadence']) is int and config['ripple_cadence'] in (64,128),'unsupported ripple cadence')
    return config

def compile_editor(config,out):
    validate(config); out.mkdir(parents=True,exist_ok=False)
    results=[]; maps={}
    for key,spec,author,header in ADAPTERS:
        plan=read(SPECS/(spec+'.json'))
        if key=='sound': plan['effects'][0]['radius']=config['sound_radius']
        if key=='ripple': plan['ripple_cadence']=config['ripple_cadence']
        folder=out/key; receipt=author(plan,folder)
        (folder/'plan.json').write_text(json.dumps(plan,indent=2)+'\n')
        installed=SCENE/header; generated=folder/header
        require(installed.is_file() and generated.is_file(),'runtime header missing')
        results.append(dict(id=key,map=plan['map'],header=header,installed_sha256=sha(installed),generated_sha256=sha(generated),matches_installed=installed.read_bytes()==generated.read_bytes(),plan=plan,receipt=receipt))
        if plan['map'] not in maps:
            source=m.Source.get(plan['map']); im,missing=m.project().render(source.row)
            require(not missing and not source.d['issues'],'unresolved source preview')
            name=plan['map']+'.png';im.save(out/name);maps[plan['map']]=dict(image=name,width=im.width,height=im.height,map_row=source.row)
    headers,rows=regional.compile_profiles(read(SPECS/'regional_runtime_profiles.json'))
    body,costs=admission.compile_policy(read(SPECS/'caer_vareth_admission.json'))
    headers['caer_vareth_admission.inc']=body
    body,obs_costs=admission.compile_policy(read(SPECS/'observatory_admission.json'))
    headers['observatory_admission.inc']=body
    costs+=obs_costs
    guards=[]
    for name,body in headers.items():
        require((SCENE/name).read_text()==body,'installed regional or admission contract diverged: '+name)
        guards.append(dict(header=name,sha256=sha(SCENE/name)))
    report=dict(status='compiled_detached',config=config,maps=maps,adapters=results,guard_headers=guards,regional_profiles=rows,admission_costs=costs,native_status='not verified by compilation; run exact-build native probes')
    (out/'editor-config.json').write_text(json.dumps(config,indent=2)+'\n')
    (out/'receipt.json').write_text(json.dumps(report,indent=2)+'\n')
    html=(Path(__file__).with_name('runtime_editor.html')).read_text()
    (out/'Editor.html').write_text(html.replace('__EDITOR_DATA__',json.dumps(report).replace('<','\\u003c'),1))
    return report

def main(argv):
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--config',type=Path);p.add_argument('--out',type=Path,required=True);a=p.parse_args(argv)
    r=compile_editor(read(a.config) if a.config else defaults(),a.out)
    print(json.dumps(dict(status=r['status'],adapters=len(r['adapters']),installed_matches=sum(x['matches_installed'] for x in r['adapters']),guard_headers=r['guard_headers'],native_status=r['native_status']),indent=2));return 0
