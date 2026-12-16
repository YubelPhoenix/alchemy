#!/usr/bin/env python3
"""Native diagnostic audit of expanded-world L zoom and R overview.
The original overview is a cropped static image; preserve invalid-cursor failures
rather than declaring it usable simply because the screen opens and closes.
"""
import argparse,json,struct
from pathlib import Path
from ashfall_runner import Run
from naval_extended_world import ExtendedTerrain
from naval_readback import loaded_collision


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('rom','elf','base-save','out','manifest'):p.add_argument('--'+key,type=Path,required=True)
    a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
    t=ExtendedTerrain(block_rows=656);results=[]
    for region in json.loads(a.manifest.read_text())['regions']:
        name=region['name'].lower();x,z=region['walking_fixture'];out=a.out/name
        r=Run({'name':name,'start':{'mode':'diagnostic','scene':'SceneId_WorldMap','entrance':22,'xz':[x,z],'flags':['0x90a','0x93e'],'clear':['0x11c']}},a.rom,a.elf,Path('/tmp'),out,a.base_save,'headless')
        d=dict(name=name,rom_sha256=r.rep['rom_sha256'],elf_sha256=r.rep['elf_sha256'],zoom_ok=False,overview_ok=False,resume_ok=False);results.append(d)
        def zoom():
            v=struct.unpack('<I',r.g.read(r.sym['gMapGridWork'],4))[0]
            return struct.unpack('<i',r.g.read(v+0x354,4))[0]
        try:
            r.make_save();r.start_session(r.save);r.boot();r.s.run(60)
            b=r.snap();assert abs(b['x']-x)<=1 and abs(b['z']-z)<=1,b
            r.s.shot(out/'arrival.png');d['zoom_initial']=zoom()
            r.s._cmd('keys 512');r.s.run(60);d['zoom_held']=zoom();r.s.shot(out/'zoom-held.png')
            r.s._cmd('keys 0');r.s.run(60);d['zoom_released']=zoom();r.s.shot(out/'zoom-released.png')
            # view.c stores Iwram_RatioMulQ14(request,Q16_ONE), the inverse.
            # Native 0x9d89 request yields quantized 0x1a000 distance scale.
            d['zoom_ok']=(d['zoom_initial'],d['zoom_held'],d['zoom_released'])==(0x10000,0x1a000,0x10000)
            r.s.press('R',2);r.s.shot(out/'overview.png')
            # Native WorldPictureWork offsets 4,8: 16.16 cursor coords. Screen
            # is 240x160; old origin is x4096, extent4096, no extended terrain.
            v=r.sym['gMapGridCellBuffer'];cx,cy=struct.unpack('<ii',r.g.read(v+4,8));d['overview_cursor']=[cx/65536,cy/65536]
            d['cursor_on_screen']=0<=cx/65536<240 and 0<=cy/65536<160
            d['overview_ok']=False # static original art cannot represent either extended continent
            d['overview_failure']='Expanded overview not implemented; '+('cursor on screen but map coverage incorrect' if d['cursor_on_screen'] else 'native cursor outside old picture')
            r.s.press('B',2);r.s.shot(out/'overview-return.png');m=r.snap();assert m['scene']==r.scene_id('SceneId_WorldMap') and (m['x'],m['z'])==(b['x'],b['z']),m
            r.s.hold(['RIGHT'],32);r.s.run(4);m=r.snap();r.s.shot(out/'resume-walk.png');assert m['x']>x+8,m
            lower=r.g.read(0x06004000,4096);upper=r.g.read(0x06005000,4096);shapes=r.g.read(0x0202c000,4096);errors=[];n=0
            for j in range(int(m['z'])//4*4-64,int(m['z'])//4*4+64,4):
                for i in range(int(m['x'])//4*4-64,int(m['x'])//4*4+64,4):
                    n+=1;want=t.collision(i,j);actual=loaded_collision(lower,upper,shapes,i,j)
                    if want!=actual:errors.append([i,j,want,actual])
            d.update(resume_position=[m['x'],m['z']],samples=n,mismatches=errors,resume_ok=not errors)
        except Exception as e:
            d['error']=repr(e)
            if hasattr(r,'s'):
                try:r.s.shot(out/'failure.png')
                except Exception:pass
        finally:
            if hasattr(r,'s'):r.s.stop()
            (a.out/'report.json').write_text(json.dumps(results,indent=2)+'\n')
        print(name,d,flush=True)
    return int(not all(d['zoom_ok'] and d['overview_ok'] and d['resume_ok'] for d in results))

if __name__=='__main__':raise SystemExit(main())
