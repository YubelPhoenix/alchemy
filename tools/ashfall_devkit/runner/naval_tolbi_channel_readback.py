#!/usr/bin/env python3
"""Opt-in complete Tolbi channel pilot: diagnostic start, ordinary keys, read-only bus.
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
    p.add_argument('--route', required=True, type=Path)
    a = p.parse_args()
    route = json.loads(a.route.read_text())
    if a.out.exists():
        p.error('new evidence directory required')
    r = Run({'name':'naval-tolbi-channel', 'start':{'mode':'diagnostic',
             'scene':'SceneId_WorldMap','entrance':22,'xz':[4632,2008],
             'flags':['0x90a','0x93e']}}, a.rom, a.elf, Path('/tmp'), a.out,
            a.base_save, 'headless')
    r.make_save()
    r.start_session(r.save)
    records = []
    ok = False
    error = None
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
        else: assert hulls==[(4632,0,1984,161)], (label,hulls)
        records.append(d)
        if shot:r.s.shot(a.out/(label+'.png'))
        return d

    def press(key,n=6):
        r.s.hold([key],n)
        r.s.run(32 if key == 'A' else 4)

    def home_axis(key_pos,key_neg,axis,goal):
        for _ in range(180):
            err=goal-r.snap()[axis]
            if abs(err)<=2:return
            r.s.hold([key_pos if err>0 else key_neg],max(1,min(6,int(abs(err)/1.25))))
            r.s.run(1)
        raise AssertionError('failed home '+axis)

    try:
        r.boot();r.s.run(60)
        initial=state('01-coast');assert initial['mode']==0 and initial['x']==4632 and initial['z']==2008
        r.s.hold(['A'],6);mid=state('02-boarding-north');assert mid['mode']==4 and mid['x']==4632 and 1984<mid['z']<2008 and mid['facing']==0xc000
        r.s.hold(['START','RIGHT'],6);locked=state('03-boarding-lock');assert locked['mode']==4 and locked['x']==4632 and not locked['menu_open']
        r.s.run(32);board=state('04-boarded');assert board['mode']==3 and board['sprite']==161 and board['x']==4632 and board['z']==1984
        for i, leg in enumerate(route['legs']):
            r.s.hold([leg['key']],leg['frames'])
            away=state(f'out-{i:03d}', i%20==0 or i==len(route['legs'])-1)
            assert away['mode']==3 and away['sprite']==161 and [away['x'],away['z']]==leg['end'], (i,leg,away)
        press('A');away=state('07-away-no-land');assert away['mode']==3
        import save_patch as sp
        r.step(90, {'native_save':{'flags':[]}})
        b=sp.Sav(r.saved.read_bytes()).buffer(0)
        x,z=sp.sb_get(b,'x')/65536,sp.sb_get(b,'z')/65536
        assert b[sp.SAVEBLOCK_OFF+0x1f2]==3 and x==away['x'] and z==away['z']
        sea_save=dict(mode=3,x=x,z=z,scene=sp.sb_get(b,'sceneId'))
        r.step(91, {'reload':True});r.s.run(60)
        m=state('08-ocean-reload');assert m['mode']==3 and m['sprite']==161 and m['x']==x and m['z']==z,m
        opposite={'LEFT':'RIGHT','RIGHT':'LEFT','UP':'DOWN','DOWN':'UP'}
        for i in reversed(range(len(route['legs']))):
            leg=route['legs'][i]; target=route['legs'][i-1]['end'] if i else route['start']
            r.s.hold([opposite[leg['key']]],leg['frames'])
            ret=state(f'return-{i:03d}', i%20==0)
            assert ret['mode']==3 and ret['sprite']==161 and [ret['x'],ret['z']]==target,(i,target,ret)
        ret=state('09-return');assert [ret['x'],ret['z']]==route['start']
        r.s.hold(['A'],6);mid=state('10-landing-south');assert mid['mode']==5 and mid['x']==4632 and 1984<mid['z']<2008 and mid['facing']==0x4000
        r.s.hold(['START','LEFT'],6);locked=state('11-landing-lock');assert locked['mode']==5 and locked['x']==4632 and not locked['menu_open']
        r.s.run(32);landed=state('12-landed');assert landed['mode']==0 and landed['sprite']==0 and landed['x']==4632 and landed['z']==2008
        for i in range(3):
            press('A');m=state(f'reboard-{i}',False);assert m['mode']==3 and m['sprite']==161
            press('A');m=state(f'reland-{i}',False);assert m['mode']==0 and m['sprite']==0
        press('DOWN',12);walk=state('13-walk');assert walk['mode']==0 and walk['z']>2008
        ok=True
    except Exception as exc:
        error=repr(exc);print(error,flush=True)
    finally:
        result=dict(ok=ok,records=records,error=error,rom_sha256=r.rep['rom_sha256'],elf_sha256=r.rep['elf_sha256'],sea_save=sea_save,evidence='diagnostic patched starting save; ordinary key inputs; read-only bus')
        (a.out/'report.json').write_text(json.dumps(result,indent=2)+'\n');r.s.stop()
    print(f'{len(records)} observations; passed={ok}')
    return int(not ok)

if __name__=='__main__': raise SystemExit(main())
