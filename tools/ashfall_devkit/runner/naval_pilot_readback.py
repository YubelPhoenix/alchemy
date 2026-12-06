#!/usr/bin/env python3
"""Opt-in experimental pilot: diagnostic start, ordinary keys, read-only bus.
Never run as a natural campaign acceptance test. Supply the enabled ROM/ELF.
"""
import argparse
import json
from pathlib import Path
import struct
from ashfall_runner import Run


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for key in ('rom', 'elf', 'base-save', 'out'):
        p.add_argument('--'+key, required=True, type=Path)
    p.add_argument('--land-save', action='store_true', help='also test native save/reload at the fixed dock')
    p.add_argument('--sea-save', action='store_true', help='test stable afloat native menu and reload')
    a = p.parse_args()
    if a.out.exists():
        p.error('new evidence directory required')
    r = Run({'name':'naval-pilot', 'start':{'mode':'diagnostic',
             'scene':'SceneId_WorldMap','entrance':21,'xz':[5352,2222],
             'flags':['0x90a','0x93e']}}, a.rom, a.elf, Path('/tmp'), a.out,
            a.base_save, 'headless')
    r.make_save()
    r.start_session(r.save)
    records = []
    ok = False
    error = None
    native_save = None
    sea_save = None

    def state(label, shot=True):
        g=r.g; sb=r.sym['gSaveBlock']
        def ptr(addr):
            v=int.from_bytes(g.read(addr,4),'little')
            if not 0x02000000 <= v <= 0x02040000-0x70:
                raise RuntimeError(f'invalid EWRAM pointer {v:#x}')
            return v
        fw=ptr(r.sym['gFieldWork']); actor=ptr(fw+0x14)
        sprite=ptr(actor+0x50); anim=ptr(sprite+0x28)
        x,y,z=struct.unpack('<iii',g.read(actor+8,12))
        d=dict(label=label, mode=g.read(sb+0x1f2,1)[0],
               sprite=int.from_bytes(g.read(anim,2),'little'),
               x=x/65536,z=z/65536,y=y/65536,
               scene=int.from_bytes(g.read(sb+0x1c0,2),'little'),
               facing=int.from_bytes(g.read(actor+6,2),'little'),
               menu_open=r.flag(0x106))
        if d['scene']!=r.scene_id('SceneId_WorldMap'):
            raise AssertionError('unexpected scene transition')
        pool=ptr(r.sym['gActors'])
        hulls=[]
        for i in range(64):
            b=g.read(pool+i*0x70,0x70)
            if int.from_bytes(b[0:4],'little') and int.from_bytes(b[0x4c:0x50],'little')==0x4e41564c:
                hx,hy,hz=struct.unpack_from('<iii',b,8)
                hs=ptr(pool+i*0x70+0x50); ha=ptr(hs+0x28)
                hulls.append((hx/65536,hy/65536,hz/65536,int.from_bytes(g.read(ha,2),'little')))
        d['parked_hulls']=hulls
        if d['mode']==3: assert not hulls, (label,hulls)
        else: assert hulls==[(5376,0,2222,161)], (label,hulls)
        records.append(d)
        if shot:r.s.shot(a.out/(label+'.png'))
        return d

    def press(key,n=6):
        r.s.hold([key],n)
        r.s.run(32 if key == 'A' else 4)

    def home_axis(key_pos,key_neg,axis,goal):
        for _ in range(90):
            err=goal-r.snap()[axis]
            if abs(err)<=2:return
            r.s.hold([key_pos if err>0 else key_neg],max(1,min(6,int(abs(err)/1.25))))
            r.s.run(1)
        raise AssertionError('failed home '+axis)

    try:
        r.boot();r.s.run(60)
        initial=state('01-land');assert initial['mode']==0 and initial['sprite']==0
        r.s.hold(['A'],6); mid=state('01b-boarding'); assert mid['mode']==4 and mid['sprite']==0 and 5352<mid['x']<5376
        r.s.hold(['START','RIGHT'],6); mid=state('01c-boarding-locked'); assert mid['mode']==4 and mid['menu_open']==0
        r.s.run(32);board=state('02-board');assert board['mode']==3 and board['sprite']==161 and abs(board['x']-5376)<1 and abs(board['z']-2222)<1
        press('UP',24);north=state('03-north-block');assert north['mode']==3 and north['z']>=2220
        press('DOWN',40);south=state('04-south');assert south['z']>north['z']+15 and south['mode']==3
        press('LEFT',32);west=state('05-west');assert west['x']<south['x']-10
        if a.sea_save:
            import save_patch as sp
            r.s.press('START',1.0); r.s.shot(a.out/'06-sea-menu.png'); assert r.flag(0x106)
            r.s.press('B',1.0); menu=state('06-menu-cancel'); assert menu['mode']==3 and menu['x']==west['x'] and menu['z']==west['z'] and menu['menu_open']==0
            r.step(90, {'native_save':{'flags':[]}})
            b=sp.Sav(r.saved.read_bytes()).buffer(0)
            assert b[sp.SAVEBLOCK_OFF+0x1f2]==3, 'cartridge mode not ship'
            x,z=sp.sb_get(b,'x')/65536,sp.sb_get(b,'z')/65536
            assert x==west['x'] and z==west['z'], (x,z,west)
            sea_save=dict(mode=3,x=x,z=z,scene=sp.sb_get(b,'sceneId'))
            r.step(91, {'reload':True}); r.s.run(60)
            m=state('06b-sea-reload'); assert m['mode']==3 and m['sprite']==161 and m['x']==x and m['z']==z, m
        else:
            press('START');menu=state('06-menu-blocked');assert menu['mode']==3 and menu['x']==west['x'] and menu['z']==west['z'] and menu['menu_open']==0
        press('A');away=state('07-away-landing-blocked');assert away['mode']==3
        # Open water: short opposing cardinal and diagonal legs return to center.
        for name,keys,opposite,sx,sz in [('east',['RIGHT'],['LEFT'],1,0),('south',['DOWN'],['UP'],0,1),('south-east',['DOWN','RIGHT'],['UP','LEFT'],1,1),('south-west',['DOWN','LEFT'],['UP','RIGHT'],-1,1)]:
            x,z=r.snap()['x'],r.snap()['z']
            r.s.hold(keys,4);r.s.run(1);m=state('direction-'+name,False)
            if sx: assert (m['x']-x)*sx>1
            else: assert abs(m['x']-x)<0.1
            if sz: assert (m['z']-z)*sz>1
            else: assert abs(m['z']-z)<0.1
            r.s.hold(opposite,4);r.s.run(1);m=state('opposite-'+name,False)
            assert abs(m['x']-x)<0.1 and abs(m['z']-z)<0.1
        home_axis('RIGHT','LEFT','x',5376);home_axis('DOWN','UP','z',2222)
        ret=state('08-return');assert abs(ret['x']-5376)<=4 and abs(ret['z']-2222)<=4
        r.s.hold(['A'],6); mid=state('08b-landing'); assert mid['mode']==5 and mid['sprite']==0 and 5352<mid['x']<5376
        r.s.hold(['START','LEFT'],6); mid=state('08c-landing-locked'); assert mid['mode']==5 and mid['menu_open']==0
        r.s.run(32);landed=state('09-landed');assert landed['mode']==0 and landed['sprite']==0 and abs(landed['x']-5352)<1 and abs(landed['z']-2222)<1
        # Repeated transitions exercise allocation/release, not save persistence.
        for i in range(3):
            press('A');m=state(f'reboard-{i}',False);assert m['mode']==3 and m['sprite']==161
            press('A');m=state(f'reland-{i}',False);assert m['mode']==0 and m['sprite']==0
        if a.land_save:
            import save_patch as sp
            r.step(100, {'native_save':{'flags':[]}})
            b=sp.Sav(r.saved.read_bytes()).buffer(0)
            assert b[sp.SAVEBLOCK_OFF+0x1f2]==0
            assert sp.sb_get(b,'x')==5352*65536 and sp.sb_get(b,'z')==2222*65536
            native_save=dict(scene=sp.sb_get(b,'sceneId'),mode=b[sp.SAVEBLOCK_OFF+0x1f2],x=sp.sb_get(b,'x')/65536,z=sp.sb_get(b,'z')/65536,steps=r.rep['steps'][-1:])
            r.step(101, {'reload':True}); r.s.run(60)
            m=state('09b-native-reload'); assert m['mode']==0 and m['sprite']==0 and m['x']==5352 and m['z']==2222
            press('A');m=state('09c-reboard-after-reload');assert m['mode']==3 and m['sprite']==161
            press('A');m=state('09d-reland-after-reload');assert m['mode']==0 and m['sprite']==0
        press('LEFT',20);walk=state('10-walk');assert walk['mode']==0 and walk['x']<landed['x']-2
        ok=True
    except Exception as exc:
        error=repr(exc)
        print(error,flush=True)
    finally:
        result=dict(ok=ok,records=records,error=error,rom_sha256=r.rep['rom_sha256'],
                    elf_sha256=r.rep['elf_sha256'],native_save=native_save,sea_save=sea_save,evidence='diagnostic patched starting save; ordinary key inputs; read-only bus')
        (a.out/'report.json').write_text(json.dumps(result,indent=2)+'\n')
        r.s.stop()
    print(f'{len(records)} observations; passed={ok}')
    return int(not ok)


if __name__=='__main__': raise SystemExit(main())
