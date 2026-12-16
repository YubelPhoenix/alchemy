"""Controller-only R311 benchmark on the isolated diagnostic ROM. No save input or live writes."""
import argparse
import hashlib
import json
from pathlib import Path
from ashfall_runner import Run
from headless.headless_driver import HeadlessSession
import pathing

LABELS = {312:'fab_df_furnished_review_f1',313:'fab_df_furnished_review_f2',314:'fab_sdk_settlement_benchmark'}

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def execute(shadow,out,nm,host,rom_hash,elf_hash):
    shadow=Path(shadow).resolve();out=Path(out).resolve()
    if out.exists():raise ValueError('require fresh output')
    root=Path(__file__).resolve().parents[3]
    if shadow==root or shadow.is_relative_to(root):raise ValueError('diagnostic shadow only')
    b=shadow/'out/tbs-en';rom=b/'tbs-en.gba';elf=b/'tbs-en.elf'
    if sha(rom)!=rom_hash or sha(elf)!=elf_hash:raise ValueError('artifact mismatch')
    pathing.ROOT=shadow;pathing._MAPS.clear()
    run=Run({'name':'detached-sdk-scene-probe'},rom,elf,'.',out,'.','headless',nm_tool=nm)
    if [run.sym.get('SceneId_'+n) for n in ('SdkTestFloor1','SdkTestFloor2','SdkTestTown')]!=[312,313,314]:raise ValueError('missing diagnostic scene IDs')
    report={'scope':'source-staged diagnostic; blank cartridge; no campaign, no supplied save, no memory writes','rom_sha256':rom_hash,'elf_sha256':elf_hash,'steps':[],'ok':False}
    with HeadlessSession(rom,out/'session',host=host) as s:
        run.s=s;run.g=s.gdb()
        def record(name,expected,condition=lambda x:True):
            st=run.snap();p=out/(name+'.png');s.frame(p)
            row=dict(name=name,state=st,frame=s.frames,frame_sha256=sha(p),ok=st['scene']==expected and bool(condition(st)))
            report['steps'].append(row)
            if not row['ok']:raise AssertionError(name+': '+str(st))
        def walk(x,z,scene):
            run.step(len(report['steps']),{'walk_to':[x,z],'map':LABELS[scene],'avoid_behaviors':list(range(1,240)),'tol':4,'budget':80})
        def press(keys,frames,wait=5):s.hold(keys,frames);s.run(wait)
        try:
            s.run(300);record('floor1-entry',312,lambda a: a['x']==152 and a['z']==600 and a['y']==0)
            press(['LEFT'],36);record('floor1-wall-cardinal',312,lambda a: 144<=a['x']<=160 and 592<=a['z']<=608)
            press(['LEFT','UP'],20);record('floor1-wall-diagonal',312,lambda a: 144<=a['x']<=176 and a['z']<600)
            walk(152,600,312);press(['DOWN'],36,120);record('town-entry',314,lambda a:a['x']==24 and a['z']==296)
            walk(24,280,314);press(['LEFT'],36);record('town-wall',314,lambda a: a['x']>=16 and a['z']<288)
            walk(280,280,314);record('town-interior',314,lambda a:abs(a['x']-280)<=4 and abs(a['z']-280)<=4)
            walk(24,296,314);press(['LEFT'],36,120);record('town-return',312,lambda a:a['x']==152 and a['z']==600)
            walk(520,40,312);record('floor1-north',312,lambda a:abs(a['x']-520)<=4 and abs(a['z']-40)<=4)
            press(['UP'],36,120);record('floor2-entry',313,lambda a:a['x']==152 and a['z']==600)
            walk(520,184,313);record('floor2-interior',313,lambda a:abs(a['x']-520)<=4 and abs(a['z']-184)<=4)
            walk(520,120,313);press(['UP'],36);record('floor2-crate-block',313,lambda a: a['z']>=112 and 512<=a['x']<528)
            walk(520,216,313);press(['DOWN'],36);record('floor2-desk-block',313,lambda a: a['z']<224 and 512<=a['x']<528)
            walk(152,600,313);press(['DOWN'],36,120);record('floor2-return',312,lambda a:a['x']==520 and a['z']==40)
            report['ok']=True
        except Exception as e:
            report['error']=repr(e);s.frame(out/'failure.png')
        finally:
            report['timeline']=s.timeline;report['walk_receipts']=run.rep['steps'];(out/'review.json').write_text(json.dumps(report,indent=2)+'\n')
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ('shadow','out','nm','host','rom-hash','elf-hash'):p.add_argument('--'+arg,required=True)
    a=p.parse_args();r=execute(a.shadow,a.out,a.nm,a.host,a.rom_hash,a.elf_hash);print(json.dumps({'ok':r['ok'],'steps':[(x['name'],x['ok']) for x in r['steps']],'error':r.get('error')}));raise SystemExit(not r['ok'])
