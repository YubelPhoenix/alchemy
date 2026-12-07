#!/usr/bin/env python3
"""Native old-wall crossings, save/Continue beyond former bounds, and return.
Start from the prior native at-sea cartridge save (diagnostic voyage lineage).
"""
import argparse,json
from pathlib import Path
from ashfall_runner import Run
import save_patch as sp

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('rom','elf','base-save','out'): p.add_argument('--'+key,type=Path,required=True)
    a=p.parse_args(); assert not a.out.exists()
    r=Run({'name':'free sailing old wall crossings','start':{'mode':'existing-save','scene':'SceneId_WorldMap','boot_inputs':['START','START']+['A']*30}},a.rom,a.elf,Path('/tmp'),a.out,a.base_save,'headless')
    rep=dict(ok=False,rom_sha256=r.rep['rom_sha256'],elf_sha256=r.rep['elf_sha256'],records=[])
    def snap(name):
        st=r.snap([0xb13,0xb14,0xb15]);st['mode']=r.g.read(r.sym['gSaveBlock']+0x1f2,1)[0];st['label']=name;rep['records'].append(st);r.s.shot(a.out/(name+'.png'));assert st['mode']==3 and st['scene']==r.scene_id('SceneId_WorldMap'),st;return st
    def hold(key,n):r.s.hold([key],n);r.s.run(1)
    def save_reload(i):
        st=snap('before-save-'+str(i));r.step(i,{'native_save':{'flags':['0xb13','0xb14','0xb15']}});b=sp.Sav(r.saved.read_bytes()).buffer(0)
        assert (sp.sb_get(b,'x')/65536,sp.sb_get(b,'z')/65536,b[sp.SAVEBLOCK_OFF+0x1f2])==(st['x'],st['z'],3)
        r.step(i+1,{'reload':True});r.s.run(60);after=snap('after-continue-'+str(i));assert (after['x'],after['z'])==(st['x'],st['z'])
    try:
        r.make_save();r.start_session(r.save);r.boot();r.s.run(60)
        st=snap('start');assert (st['x'],st['z'])==(6516,3000),st
        hold('UP',320);st=snap('north-old-wall-crossed');assert st['z']<2690,st
        save_reload(10)
        hold('DOWN',320);st=snap('north-return');assert (st['x'],st['z'])==(6516,3000),st
        hold('RIGHT',1112);st=snap('east-old-wall-crossed');assert st['x']>7900,st
        save_reload(20)
        hold('RIGHT',250);st=snap('east-boundary-stop');hold('RIGHT',60);end=snap('east-boundary-still');assert end['x']==st['x'] and end['z']==st['z'],(st,end)
        hold('LEFT',60);end=snap('east-boundary-reverse');assert end['x']<st['x'],end
        rep['ok']=True
    except Exception as e:
        rep['error']=repr(e);print(rep['error'],flush=True)
    finally:
        (a.out/'report.json').write_text(json.dumps(rep,indent=2)+'\n')
        if getattr(r,'s',None):r.s.stop()
    print('native free sailing:',rep['ok'],flush=True);return int(not rep['ok'])
if __name__=='__main__':raise SystemExit(main())
