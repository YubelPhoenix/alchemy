#!/usr/bin/env python3
"""Native proof of the opt-in donor patch: ordinary input, read-only bus."""
import argparse,json
from pathlib import Path
from ashfall_runner import Run
from naval_readback import loaded_collision
from naval_extended_world import ExtendedTerrain


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('rom','elf','base-save','out','manifest'):p.add_argument('--'+key,type=Path,required=True)
    p.add_argument('--case');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
    t=ExtendedTerrain(block_rows=656);report=json.loads(a.manifest.read_text());results=[];slot_ids={v['slot'] for v in report['slots']}
    for fixture in report['fixtures']:
        name=fixture['name'].lower()
        if a.case and a.case!=name:continue
        x,z=fixture['world'];out=a.out/name;r=Run({'name':name,'start':{'mode':'diagnostic','scene':'SceneId_WorldMap','entrance':22,'xz':[x,z],'flags':['0x90a','0x93e']}},a.rom,a.elf,Path('/tmp'),out,a.base_save,'headless')
        d={'name':name,'ok':False,'rom_sha256':r.rep['rom_sha256'],'elf_sha256':r.rep['elf_sha256'],'observations':[]};results.append(d)
        def observe(label,require_donor=True):
            m=r.snap();assert m['scene']==r.scene_id('SceneId_WorldMap'),m
            cx,cz=int(m['x']),int(m['z']);lower=r.g.read(0x06004000,4096);upper=r.g.read(0x06005000,4096);shapes=r.g.read(0x0202c000,4096);pixels=r.g.read(0x06008000,16384)
            for s in report['slots']:
                k=s['slot'];assert pixels[k*64:(k+1)*64]==bytes(v for row in s['pixels'] for v in row),(label,k,'graphics mismatch')
            n=0;donor=0
            for b in range(cz//4*4-64,cz//4*4+64,4):
                for c in range(cx//4*4-64,cx//4*4+64,4):
                    want=t.collision(c,b);actual=loaded_collision(lower,upper,shapes,c,b);assert want==actual,(c,b,want,actual);n+=1
                    k=t.metatiles[t.cell(c,b,0)&65535][(b%32//16)*2+c%32//16];live=lower[((b//16)&63)*64+((c//16)&63)]
                    assert k==live,(c,b,k,live);donor+=k in slot_ids
            if require_donor:assert donor>0,'no donor cells in sampled area'
            d['observations'].append(dict(label=label,position=[m['x'],m['z']],collision_samples=n,donor_samples=donor,graphics_bytes=len(report['slots'])*64));r.s.shot(out/(label+'.png'));return m
        try:
            r.make_save();r.start_session(r.save);r.continue_game();r.s.run(60);m=observe('arrival');assert abs(m['x']-x)<=1 and abs(m['z']-z)<=1,m
            r.s.hold(['RIGHT'],32);r.s.run(4);m=observe('walk');assert m['x']>x+8,m
            r.s.press('R',2);r.s.run(60);r.s.shot(out/'overview.png');r.s.press('B',2);r.s.run(60);m2=observe('return');assert [m2['x'],m2['z']]==[m['x'],m['z']],(m,m2)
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
    return int(not results or not all(r['ok'] for r in results))
if __name__=='__main__':raise SystemExit(main())
