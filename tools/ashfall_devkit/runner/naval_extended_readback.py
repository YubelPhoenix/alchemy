#!/usr/bin/env python3
"""Diagnostic-only extended-world walk, original seam crossing and native persistence."""
import argparse,json
from pathlib import Path
from ashfall_runner import Run
from naval_readback import loaded_collision
from naval_extended_world import ExtendedTerrain
import save_patch as sp

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('rom','elf','base-save','out','manifest'):p.add_argument('--'+key,type=Path,required=True)
    a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False);t=ExtendedTerrain(block_rows=656);results=[]
    fixtures=[(r['name'].lower(),*r['walking_fixture']) for r in json.loads(a.manifest.read_text())['regions']]+[('varethia-seam',8164,3820)]
    for name,x,z in fixtures:
        out=a.out/name;r=Run({'name':name,'start':{'mode':'diagnostic','scene':'SceneId_WorldMap','entrance':22,'xz':[x,z],'flags':['0x90a','0x93e']}},a.rom,a.elf,Path('/tmp'),out,a.base_save,'headless')
        d={'name':name,'rom_sha256':r.rep['rom_sha256'],'elf_sha256':r.rep['elf_sha256'],'ok':False,'observations':[]};results.append(d)
        def observe(label):
            m=r.snap();assert m['scene']==r.scene_id('SceneId_WorldMap'),m
            cx,cz=int(m['x']),int(m['z']);lower=r.g.read(0x06004000,4096);upper=r.g.read(0x06005000,4096);shapes=r.g.read(0x0202c000,4096);errors=[];n=0
            for b in range(cz//4*4-64,cz//4*4+64,4):
                for c in range(cx//4*4-64,cx//4*4+64,4):
                    want=t.collision(c,b);actual=loaded_collision(lower,upper,shapes,c,b);n+=1
                    if want!=actual:errors.append([c,b,want,actual])
            d['observations'].append(dict(label=label,position=[m['x'],m['z']],samples=n,mismatches=errors));r.s.shot(out/(label+'.png'));assert not errors,errors[:8];return m
        try:
            r.make_save();r.start_session(r.save);r.boot();r.s.run(60);boot=observe('arrival');assert abs(boot['x']-x)<=1 and abs(boot['z']-z)<=1,boot
            r.s.hold(['RIGHT'],64 if name.endswith('seam') else 32);r.s.run(4);m=observe('walk');assert m['x']>x+8,m
            if name.endswith('seam'):assert m['x']>8192,m
            if name=='namaris':
                r.step(90,{'native_save':{'flags':[]}});b=sp.Sav(r.saved.read_bytes()).buffer(0);sx,sz=sp.sb_get(b,'x')/65536,sp.sb_get(b,'z')/65536;assert sx>8192 and sz>8192
                r.step(91,{'reload':True});r.s.run(60);m=observe('reload');assert m['x']==sx and m['z']==sz,m
            d['ok']=True
        except Exception as e:
            d['error']=repr(e);print(name,repr(e),flush=True)
            if hasattr(r,'s'):
                try:r.s.shot(out/'failure.png')
                except Exception:pass
        finally:
            if hasattr(r,'s'):r.s.stop()
            (a.out/'report.json').write_text(json.dumps(results,indent=2,default=str)+'\n')
        print(name,d['ok'],flush=True)
        if not d['ok']:break
    return int(not all(r['ok'] for r in results))
if __name__=='__main__':raise SystemExit(main())
