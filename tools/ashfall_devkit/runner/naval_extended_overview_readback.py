#!/usr/bin/env python3
"""Native full-grid overview: real loaded tiles, cursor, shoulder recenter, field return.
Diagnostic starts only. Ordinary controller input; bus is read-only.
"""
import argparse,json,struct,hashlib
from pathlib import Path
import numpy as np
from PIL import Image
from ashfall_runner import Run
from naval_extended_world import ExtendedTerrain
from naval_extended_overview import transform,LEFT,TOP,WIDTH,HEIGHT,PICTURE,ROOT,digest
from naval_readback import loaded_collision

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('rom','elf','base-save','out','manifest'):p.add_argument('--'+key,type=Path,required=True)
    p.add_argument('--case');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
    manifest=json.loads(a.manifest.read_text());assert digest((ROOT/PICTURE).read_bytes())==manifest['files']['picture']['candidate_sha256']
    pixels=np.array(Image.open(ROOT/PICTURE));expected=pixels.reshape(20,8,30,8).transpose(0,2,1,3).tobytes()
    t=ExtendedTerrain(block_rows=656);results=[]
    cases=[(r['name'].lower(),*r['walking_fixture']) for r in manifest['regions']]+[('original-mainland',5680,1226),('original-markers',9202,4634)]
    for name,x,z in cases:
        if a.case and a.case!=name:continue
        out=a.out/name;flags=['0x90a','0x93e']+(['0x183','0x185'] if name=='original-markers' else []);r=Run({'name':name,'start':{'mode':'diagnostic','scene':'SceneId_WorldMap','entrance':22,'xz':[x,z],'flags':flags,'clear':['0x11c']}},a.rom,a.elf,Path('/tmp'),out,a.base_save,'headless')
        d=dict(name=name,rom_sha256=r.rep['rom_sha256'],elf_sha256=r.rep['elf_sha256'],ok=False);results.append(d)
        def persist():(a.out/'report.json').write_text(json.dumps(results,indent=2)+'\n')
        def cursor():return [v/65536 for v in struct.unpack('<ii',r.g.read(r.sym['gMapGridCellBuffer']+4,8))]
        def zoom():
            v=struct.unpack('<I',r.g.read(r.sym['gMapGridWork'],4))[0];return struct.unpack('<i',r.g.read(v+0x354,4))[0]
        try:
            r.make_save();r.start_session(r.save);r.boot();r.s.run(60);b=r.snap();assert abs(b['x']-x)<=1 and abs(b['z']-z)<=1,b
            r.s.shot(out/'arrival.png');
            if name=='original-markers':
                places={label:transform(*r.actor_xz(i)) for label,i in [('Vale',11),('Vault',12),('Alderwatch',57)]}
            d['position']=[b['x'],b['z']];want=list(transform(b['x'],b['z']));d['expected_cursor']=want
            r.s.press('R',2);r.s.shot(out/'overview.png');d['initial_cursor']=cursor();assert d['initial_cursor']==want,(d['initial_cursor'],want)
            # Native BG1 character tiles are copied into 0x06006a00. Compare all pixels.
            loaded=b''.join(r.g.read(0x06006a00+i,min(4096,len(expected)-i)) for i in range(0,len(expected),4096))
            d['native_art_bytes']=len(loaded);d['art_matches']=loaded==expected;assert d['art_matches'],[loaded[:32].hex(),expected[:32].hex()]
            d['art_sha256']=hashlib.sha256(loaded).hexdigest();persist()
            palette=r.g.read(0x05000000,448);d['native_palette_matches']=palette==(ROOT/PICTURE.with_suffix('.gbapal')).read_bytes();assert d['native_palette_matches']
            if name=='original-markers':
                index=struct.unpack('<H',r.g.read(r.sym['gMapGridCellBuffer'],2))[0]
                offset=struct.unpack('<H',r.g.read(r.sym['gVramCacheEntries']+4*index+2,2))[0]
                tile=(offset>>5)+1
                oam=r.g.read(0x07000000,1024);entries=[struct.unpack_from('<HHH',oam,i) for i in range(0,1024,8)]
                d['legacy_markers']={label:dict(screen=pos,present=any((a0&255)==(pos[1]-1)&255 and (a1&511)==(pos[0]-1)&511 and (a2&1023)==tile and ((a0>>10)&3)==1 for a0,a1,a2 in entries)) for label,pos in places.items()}
                assert all(v['present'] for v in d['legacy_markers'].values()),d['legacy_markers']

            # Actual cursor sprite attributes in WorldPictureWork (not only the transform).
            addr=r.sym['gMapGridCellBuffer']+0x20+66*12+4
            attr0,attr1=struct.unpack('<HH',r.g.read(addr,4));d['cursor_sprite']=[attr1&511,attr0&255];assert d['cursor_sprite']==[(want[0]-17)&511,(want[1]+1)&255],d
            r.s.hold(['LEFT','UP'],96);r.s.run(2);d['northwest_cursor']=cursor();r.s.shot(out/'northwest.png');assert d['northwest_cursor']==[LEFT,TOP],d
            r.s.hold(['RIGHT','DOWN'],120);r.s.run(2);d['southeast_cursor']=cursor();r.s.shot(out/'southeast.png');assert d['southeast_cursor']==[LEFT+WIDTH-1,TOP+HEIGHT-1],d
            r.s.hold(['R'],12);r.s.run(30);d['recenter_cursor']=cursor();r.s.shot(out/'recenter.png');assert d['recenter_cursor']==want,d
            r.s.press('B',2);m=r.snap();r.s.shot(out/'return.png');assert m['scene']==r.scene_id('SceneId_WorldMap') and (m['x'],m['z'])==(b['x'],b['z']),m
            r.s._cmd('keys 512');r.s.run(60);d['zoom_held']=zoom();r.s._cmd('keys 0');r.s.run(60);d['zoom_released']=zoom();assert [d['zoom_held'],d['zoom_released']]==[0x1a000,0x10000],d
            # For the mainland diagnostic, movement right may meet an original obstacle.
            if name!='original-mainland':
                r.s.hold(['RIGHT'],32);r.s.run(4);m=r.snap();assert m['x']>x+8,m
            r.s.shot(out/'resume.png');d['resumed_position']=[m['x'],m['z']]
            lower=r.g.read(0x06004000,4096);upper=r.g.read(0x06005000,4096);shapes=r.g.read(0x0202c000,4096);errors=[];n=0
            for j in range(int(m['z'])//4*4-64,int(m['z'])//4*4+64,4):
                for i in range(int(m['x'])//4*4-64,int(m['x'])//4*4+64,4):
                    n+=1;want=t.collision(i,j);actual=loaded_collision(lower,upper,shapes,i,j)
                    if want!=actual:errors.append([i,j,want,actual])
            d.update(samples=n,mismatches=errors);assert not errors,errors[:8];d['ok']=True
        except Exception as e:
            d['error']=repr(e)
            if hasattr(r,'s'):
                try:r.s.shot(out/'failure.png')
                except Exception:pass
        finally:
            if hasattr(r,'s'):r.s.stop()
            persist()
        print(json.dumps(d),flush=True)
    return int(not results or not all(d['ok'] for d in results))
if __name__=='__main__':raise SystemExit(main())
