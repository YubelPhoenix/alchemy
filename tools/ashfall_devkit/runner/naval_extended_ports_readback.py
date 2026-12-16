#!/usr/bin/env python3
"""Native walking from proposed landing coordinates, not a voyage or town entrance."""
import argparse,hashlib,json
from pathlib import Path
from ashfall_runner import Run
from naval_extended_world import ExtendedTerrain,ROOT,TABLE
from naval_readback import loaded_collision

KEY={(1,0):'RIGHT',(-1,0):'LEFT',(0,1):'DOWN',(0,-1):'UP'}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('rom','elf','base-save','out','survey'):p.add_argument('--'+key,type=Path,required=True)
    a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
    survey=json.loads(a.survey.read_text());assert hashlib.sha256((ROOT/TABLE).read_bytes()).hexdigest()==survey['terrain_sha256']
    t=ExtendedTerrain(block_rows=656);results=[]
    def persist(): (a.out/'report.json').write_text(json.dumps(results,indent=2,default=str)+'\n')
    for port in survey['regions']:
        name=port['name'].lower();x,z=port['land'];dx,dz=port['direction'];out=a.out/name
        r=Run({'name':name+' proposed land egress','start':{'mode':'diagnostic','scene':'SceneId_WorldMap','entrance':22,'xz':[x,z],'flags':['0x90a','0x93e']}},a.rom,a.elf,Path('/tmp'),out,a.base_save,'headless')
        d=dict(name=name,ok=False,rom_sha256=r.rep['rom_sha256'],elf_sha256=r.rep['elf_sha256'],observations=[]);results.append(d);persist()
        def observe(label):
            m=r.snap();r.s.shot(out/(label+'.png'));assert m['scene']==r.scene_id('SceneId_WorldMap'),m
            cx,cz=int(m['x']),int(m['z']);lo=r.g.read(0x06004000,4096);up=r.g.read(0x06005000,4096);shapes=r.g.read(0x0202c000,4096);errors=[];n=0
            for b in range(cz//4*4-64,cz//4*4+64,4):
                for c in range(cx//4*4-64,cx//4*4+64,4):
                    want=t.collision(c,b);actual=loaded_collision(lo,up,shapes,c,b);n+=1
                    if want!=actual:errors.append([c,b,want,actual])
            d['observations'].append(dict(label=label,position=[m['x'],m['z']],samples=n,mismatches=errors));persist();assert not errors,errors[:8];return m
        try:
            r.make_save();r.start_session(r.save);r.boot();r.s.run(60);m=observe('landing-fixture');assert abs(m['x']-x)<=1 and abs(m['z']-z)<=1,m
            r.s.hold([KEY[dx,dz]],32);r.s.run(4);m=observe('walk-inland');distance=(m['x']-x)*dx+(m['z']-z)*dz;assert 8<distance<24,m
            r.s.hold([KEY[-dx,-dz]],32);r.s.run(4);m=observe('return-to-coast');assert abs(m['x']-x)<=2 and abs(m['z']-z)<=2,m
            d['ok']=True
        except Exception as e:
            d['error']=repr(e)
            if hasattr(r,'s'):
                try:r.s.shot(out/'failure.png')
                except Exception:pass
        finally:
            persist()
            if hasattr(r,'s'):r.s.stop()
        print(name,d['ok'],d.get('error',''),flush=True)
    return int(not all(d['ok'] for d in results))
if __name__=='__main__':raise SystemExit(main())
