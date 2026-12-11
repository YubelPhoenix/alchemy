#!/usr/bin/env python3
"""Pass 423 diagnostic native coordinate recovery and region compatibility.
Uses a native cartridge save, mutates disposable copies with valid checksums,
and observes ordinary controller input and read-only emulator bus. Not a natural playthrough.
"""
import argparse, hashlib, json, struct
from pathlib import Path
from ashfall_runner import Run
import save_patch as sp
from naval_extended_world import ExtendedTerrain, EXTENT


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('rom','elf','base-save','out'):p.add_argument('--'+key,type=Path,required=True)
    p.add_argument('--case');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
    t=ExtendedTerrain(block_rows=656);results=[]
    def run(name, x, z, flags, clear=(), source=None, mutate=None):
        out=a.out/name
        start={'mode':'diagnostic','scene':'SceneId_WorldMap','entrance':22,'xz':[x,z],'flags':flags,'clear':list(clear)}
        r=Run({'name':name,'start':start},a.rom,a.elf,Path('/tmp'),out,source or a.base_save,'headless')
        d=dict(name=name,ok=False,rom_sha256=r.rep['rom_sha256'],elf_sha256=r.rep['elf_sha256']);results.append(d)
        def persist():(a.out/'report.json').write_text(json.dumps(results,indent=2,default=str)+'\n')
        def native_meta(m):
            wx,wz=int(m['x']),int(m['z']);index=(wx//32&31)+(wz//32&31)*32
            word=struct.unpack('<I',r.g.read(r.sym['gMetatiles']+index*4,4))[0]
            view=struct.unpack('<I',r.g.read(r.sym['gMapGridWork'],4))[0]
            table=struct.unpack('<256H',r.g.read(view+0x138,512))
            graphics=struct.unpack('<I',r.g.read(view+0x11c,4))[0]
            return dict(word=hex(word),kind=(word>>24)&127,swap=table[3*16+11],graphics=graphics,steps=struct.unpack('<i',r.g.read(r.sym['gSaveBlock']+0x238,4))[0])
        try:
            if mutate is None:r.make_save()
            else:
                sav=sp.Sav(source.read_bytes());b=sav.buffer(0)
                snap=sp.bidx(r.sym['gActorSnapshot']-0x02000000);slots=list(b[snap:snap+32]);d['source_snapshot_slots']=slots
                d['source_position']=[sp.sb_get(b,k)/65536 for k in ('x','z')];leader=struct.unpack_from('<i',b,sp.SAVEBLOCK_OFF+0x1f4)[0]
                if mutate=='block-x':sp.sb_put(b,'x',-65536)
                elif mutate=='block-z':sp.sb_put(b,'z',EXTENT*65536)
                elif mutate=='snapshot-x':
                    i=slots.index(leader);addr=sp.bidx(r.sym['gActorSnapshot']-0x02000000+0x20+i*0x70+8);struct.pack_into('<i',b,addr,-65536)
                elif mutate=='valid':pass
                else:raise ValueError(mutate)
                # Preserve native build stamp. Recompute summary and sector checksums
                # only for intentionally mutated disposable copies, not the native source.
                if mutate!='valid':
                    stamp=struct.unpack_from('<I',b,sp.SAVEBLOCK_OFF)[0];sp.stamp_diagnostic_buffer(b,stamp);sav.store(0,b)
                out.mkdir(parents=True,exist_ok=True);r.save=out/'recovery-copy.sav';r.save.write_bytes(sav.d)
                d['mutated']=mutate;d['source_save_sha256']=hashlib.sha256(source.read_bytes()).hexdigest()
            r.start_session(r.save);r.continue_game();r.s.run(60);m=r.snap([0x90a,0x93e,0x160,0x161]);d['arrival']=m;r.s.shot(out/'arrival.png')
            assert m['scene']==r.scene_id('SceneId_WorldMap'),m
            expected=d['source_position'] if mutate in ('valid','snapshot-x') else [5004,2328] if mutate in ('block-x','block-z') else [x,z]
            d['expected']=expected;assert abs(m['x']-expected[0])<=1 and abs(m['z']-expected[1])<=1,(expected,m)
            d['metadata']=native_meta(m)
            if name in ('namaris','varethia'):
                assert d['metadata']['kind']==0,d['metadata'];assert not m['flags'].get('0x160',False) and not m['flags'].get('0x161',False),m
                # Walk repeated reversible legs and check native counter remains unchanged.
                d['legs']=[];prev=m
                for key in ('RIGHT','LEFT','RIGHT','LEFT'):
                    r.s.hold([key],32);r.s.run(4);n=r.snap();assert n['scene']==m['scene'],n
                    assert (n['x']-prev['x'])*(1 if key=='RIGHT' else -1)>8,(prev,n)
                    d['legs'].append(dict(key=key,x=n['x'],z=n['z'],metadata=native_meta(n)));prev=n
                    assert native_meta(n)['kind']==0 and native_meta(n)['steps']==d['metadata']['steps'],native_meta(n)
                d['walked']=r.snap();r.s.shot(out/'after-walk.png')
                if name=='namaris':
                    r.step(90,{'native_save':{'flags':[]}});d['native_save']=str(r.saved);b=sp.Sav(r.saved.read_bytes()).buffer(0);d['saved_position']=[sp.sb_get(b,k)/65536 for k in ('x','z')]
            if name=='mainland-encounter':
                assert d['metadata']['kind']==1,d['metadata']
                d['legs']=[];prev=m
                for key in ('RIGHT','LEFT','RIGHT','LEFT'):
                    r.s.hold([key],16);r.s.run(4);n=r.snap();assert n['scene']==m['scene'],n
                    d['legs'].append(dict(key=key,x=n['x'],z=n['z'],metadata=native_meta(n)))
                    if native_meta(n)['steps']>d['metadata']['steps']:break
                assert d['legs'][-1]['metadata']['steps']>d['metadata']['steps'],d['legs']
                r.s.shot(out/'counter-advanced.png')
            if name.startswith('story-'):
                assert d['metadata']['swap']==(264 if name=='story-unbeaten' else 59),d['metadata']
            if name=='snow':
                assert d['metadata']['kind']==21,d['metadata']
                assert d['metadata']['graphics']==r.sym['gWorldMap_GraphicsResources']+24,d['metadata']
            if mutate is not None:
                assert m['flags'].get('0x90a') and m['flags'].get('0x93e'),m
                r.s.press('R',2);r.s.shot(out/'overview.png');r.s.press('B',2);n=r.snap();assert [n['x'],n['z']]==[m['x'],m['z']],n
                d['returned']=n
            d['ok']=True
        except Exception as e:
            d['error']=repr(e)
            if hasattr(r,'s'):
                try:r.s.shot(out/'failure.png')
                except Exception:pass
        finally:
            if hasattr(r,'s'):r.s.stop()
            persist();print(json.dumps(d,default=str),flush=True)
        return d
    # source always native-generated in this execution, even when a recovery case is selected.
    if not a.case or a.case in ('namaris','valid','block-x','block-z','snapshot-x'):
        d=run('namaris',10686,10246,['0x90a','0x93e'],['0x160','0x161','0x15f'])
        if d['ok']:
            src=Path(d['native_save']);digest=hashlib.sha256(src.read_bytes()).hexdigest()
            for k in ('valid','block-x','block-z','snapshot-x'):
                if not a.case or a.case==k:run(k,10686,10246,['0x90a','0x93e'],source=src,mutate=k)
            assert hashlib.sha256(src.read_bytes()).hexdigest()==digest
    for name,x,z,flags,clear in [('varethia',9202,4634,['0x90a','0x93e'],['0x160','0x161','0x15f']),('story-unbeaten',5700,1600,['0x93e'],['0x90a']),('story-beaten',5700,1600,['0x90a','0x93e'],[]),('snow',5884,200,['0x90a','0x93e'],[]),('mainland-encounter',5700,1600,['0x90a','0x93e'],['0x160','0x161','0x15f'])]:
        if not a.case or a.case==name:run(name,x,z,flags,clear)
    return int(not results or not all(d['ok'] for d in results))
if __name__=='__main__':raise SystemExit(main())
