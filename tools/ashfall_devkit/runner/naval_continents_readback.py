#!/usr/bin/env python3
"""Native walking and readback on temporarily applied experimental continents.
Diagnostic saves only: does not establish natural arrival or landing mechanics.
"""
import argparse,json
from pathlib import Path
from ashfall_runner import Run
from naval_readback import loaded_collision
from naval_terrain import Terrain,land

FIXTURES=(('western-interior',3062,1722),('western-coast',3288,1888),('southern-interior',2842,3754),('southern-coast',3448,4112))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('rom','elf','base-save','out'):p.add_argument('--'+key,type=Path,required=True)
    p.add_argument('--manifest',type=Path,help='Use authored interior fixtures from a terrain manifest')
    a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False);t=Terrain();results=[]
    fixtures=FIXTURES if not a.manifest else [(r['name'].lower().replace(' ','-')+'-interior',*r['walking_fixture']) for r in json.loads(a.manifest.read_text())['regions']]
    for name,x,z in fixtures:
        out=a.out/name
        r=Run({'name':name,'start':{'mode':'diagnostic','scene':'SceneId_WorldMap','entrance':22,'xz':[x,z],'flags':['0x90a','0x93e']}},a.rom,a.elf,Path('/tmp'),out,a.base_save,'headless')
        d={'name':name,'rom_sha256':r.rep['rom_sha256'],'elf_sha256':r.rep['elf_sha256'],'ok':False};results.append(d)
        try:
            r.make_save();r.start_session(r.save);r.boot();r.s.run(60);boot=r.snap();d['boot']=boot
            assert boot['scene']==r.scene_id('SceneId_WorldMap') and abs(boot['x']-x)<=1 and abs(boot['z']-z)<=1,boot
            r.s.shot(out/'arrival.png')
            lower=r.g.read(0x06004000,4096);upper=r.g.read(0x06005000,4096);shapes=r.g.read(0x0202c000,4096)
            errors=[];n=0
            for b in range(z//4*4-64,z//4*4+64,4):
                for c in range(x//4*4-64,x//4*4+64,4):
                    want=t.collision(c,b);actual=loaded_collision(lower,upper,shapes,c,b);n+=1
                    if want!=actual:errors.append([c,b,want,actual])
            d.update(samples=n,mismatches=errors);assert not errors,errors[:8]
            # Both coastline fixtures have clearance inland (west); interior fixtures walk east.
            sign=-1 if 'coast' in name else 1
            r.s.hold(['LEFT' if sign==-1 else 'RIGHT'],32);r.s.run(2);m=r.snap();d['walk']=m;r.s.shot(out/'walking.png')
            assert m['scene']==boot['scene'] and sign*(m['x']-x)>8 and land(t.collision(int(m['x']),int(m['z']))),m
            d['ok']=True
        except Exception as e:
            d['error']=repr(e);print(name,repr(e),flush=True)
            if hasattr(r,'s'):
                try:r.s.shot(out/'failure.png')
                except Exception:pass
        finally:
            if hasattr(r,'s'):r.s.stop()
            (a.out/'report.json').write_text(json.dumps(results,indent=2,default=str)+'\n')
        print(name,d['ok'],d.get('samples'),flush=True)
        if not d['ok']:break  # do not continue a broken boot or produce gigabytes of logs
    return int(not all(r['ok'] for r in results))
if __name__=='__main__':raise SystemExit(main())
