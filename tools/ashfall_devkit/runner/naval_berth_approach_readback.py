#!/usr/bin/env python3
"""Diagnostic registered berth capture test; no arbitrary shoreline landing.
Controller input only after boot, read-only native state and frame captures.
"""
import argparse, json, os
from pathlib import Path
from ashfall_runner import Run
import save_patch as sp

TRIAL, OWNED, EAST = 0xb13, 0xb14, 0xb15

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('rom','elf','base-save','out'): p.add_argument('--'+key,type=Path,required=True)
    p.add_argument('--dock',choices=('main','east'),required=True)
    p.add_argument('--expect-wide',action='store_true')
    p.add_argument('--persist',action='store_true')
    p.add_argument('--persist-at-sea',action='store_true',help='Save and Continue beyond berth landing tolerance before returning')
    p.add_argument('--land-offset',type=int,choices=(0,8),default=0,
                   help='Round159: start on clear land eight pixels inland from the registered berth')
    a=p.parse_args(); assert not a.out.exists(), 'fresh evidence required'
    east=a.dock=='east'
    land,water,away,back=((7912,3928),(7888,3928),'LEFT','RIGHT') if east else ((6192,3000),(6216,3000),'RIGHT','LEFT')
    start=(land[0]+(a.land_offset if east else -a.land_offset),land[1])
    flags=['0x161','0x111','0x845','0x847','0x89e','0x96f','0x89f','0x8e2','0x9a7','0x9ba',hex(TRIAL),hex(OWNED)]
    if east: flags.append(hex(EAST))
    r=Run({'name':'Pass457 registered berth approach '+a.dock+(' wide capture' if a.expect_wide else ' baseline restriction'), 'start':{'mode':'diagnostic','scene':'SceneId_WorldMap','entrance':105 if east else 30,'xz':list(start),'flags':flags,'clear':[] if east else [hex(EAST)]}},a.rom,a.elf,Path('/tmp'),a.out,a.base_save,'headless')
    r.rep['status']='running'; r.rep['observations']=[]; r.write_report(); r.s=None
    def state(label):
        st=r.snap([TRIAL,OWNED,EAST]); st['mode']=r.g.read(r.sym['gSaveBlock']+0x1f2,1)[0]
        st['label']=label; r.rep['observations'].append(st); r.s.shot(a.out/(label+'.png')); r.write_report()
        assert st['scene']==r.scene_id('SceneId_WorldMap'),st
        return st
    def pos(st): return st['x'],st['z']
    def distance(st): return max(abs(pos(st)[0]-water[0]),abs(pos(st)[1]-water[1]))
    try:
        r.make_save();r.start_session(r.save);r.boot();r.s.run(60)
        st=state('01-land');assert pos(st)==start and st['mode']==0,st
        r.s.press('A',.8);st=state('02-board');assert st['mode']==3 and pos(st)==water,st
        # First go beyond even the proposed tolerance: no remote disembark.
        r.s.hold([away],20);r.s.run(2);st=state('03-outside-berth');assert distance(st)>12 and st['mode']==3,st
        r.s.press('A',.5);st=state('04-denied-outside-berth');assert st['mode']==3,st
        if a.persist_at_sea:
            afloat=pos(st)
            r.step(80,{'native_save':{'flags':[hex(TRIAL),hex(OWNED),hex(EAST)]}})
            b=sp.Sav(r.saved.read_bytes()).buffer(0)
            assert (sp.sb_get(b,'x')/65536,sp.sb_get(b,'z')/65536,b[sp.SAVEBLOCK_OFF+0x1f2])==(*afloat,3)
            assert sp.flag_get(b,EAST)==int(east) and sp.flag_get(b,OWNED)==1 and sp.flag_get(b,TRIAL)==1
            r.step(81,{'reload':True});r.s.run(60);st=state('04b-afloat-continue')
            assert st['mode']==3 and pos(st)==afloat and distance(st)>12,st
            assert r.flag(EAST)==int(east) and r.flag(OWNED)==1 and r.flag(TRIAL)==1

        r.s.hold([back],12);r.s.run(2);st=state('05-offset-approach');assert 4<distance(st)<=12 and st['mode']==3,st
        r.s.press('A',.8);st=state('06-attempt-result')
        if a.expect_wide:
            assert st['mode']==0 and pos(st)==land,st
        else:
            assert st['mode']==3 and 4<distance(st)<=12,st
            # Positive control: exact old berth landing works on same build.
            r.s.hold([back],8);r.s.run(2);st=state('07-exact-approach');assert distance(st)<=4,st
            r.s.press('A',.8);st=state('08-exact-landing');assert st['mode']==0 and pos(st)==land,st
        assert r.flag(EAST)==int(east) and r.flag(OWNED)==1
        if a.persist:
            r.step(90,{'native_save':{'flags':[hex(TRIAL),hex(OWNED),hex(EAST)]}})
            b=sp.Sav(r.saved.read_bytes()).buffer(0)
            assert (sp.sb_get(b,'x')/65536,sp.sb_get(b,'z')/65536,b[sp.SAVEBLOCK_OFF+0x1f2])==(*land,0)
            assert sp.flag_get(b,EAST)==int(east) and sp.flag_get(b,OWNED)==1
            r.step(91,{'reload':True});r.s.run(60);st=state('09-continue');assert st['mode']==0 and pos(st)==land,st
            assert r.flag(EAST)==int(east) and r.flag(OWNED)==1
        r.s.press('A',.8);st=state('10-reboard');assert st['mode']==3 and pos(st)==water,st
        r.rep['status']='passed';r.rep['ok']=True
    except Exception as e:
        r.rep['status']='failed';r.rep['error']=repr(e)
        print(r.rep['error'],flush=True)
    finally:
        r.write_report()
        if r.s:r.s.stop()
    return 0 if r.rep['ok'] else 1
if __name__=='__main__':raise SystemExit(main())
