#!/usr/bin/env python3
"""Diagnostic-only two-port voyage; native keys and read-only bus, no save edits after boot."""
import argparse
import json
from pathlib import Path
import struct
from ashfall_runner import Run
import save_patch as sp

TRIAL, OWNED, EAST = 0xb13, 0xb14, 0xb15
LAND = [(6008,2792),(7912,3928)]
WATER = [(6008,2768),(7888,3928)]
OPPOSITE = {'LEFT':'RIGHT','RIGHT':'LEFT','UP':'DOWN','DOWN':'UP'}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('rom','elf','base-save','out','survey'):p.add_argument('--'+key,type=Path,required=True)
    p.add_argument('--case', choices=['voyage','unauthorized','parked-egress','invalid-sea-x','invalid-sea-z','missing-ownership'],default='voyage')
    a=p.parse_args(); assert not a.out.exists(), 'fresh evidence directory required'
    route=json.loads(a.survey.read_text())['regions'][0]['route']
    assert tuple(route['points'][0])==WATER[0] and tuple(route['points'][-1])==WATER[1]
    flags=['0x90a','0x93e']+([hex(TRIAL)] if a.case=='voyage' else [])
    r=Run({'name':'eastern two-port '+a.case,'start':{'mode':'diagnostic','scene':'SceneId_WorldMap','entrance':59,'xz':list(LAND[0]),'flags':flags,'clear':[hex(OWNED),hex(EAST)]+([hex(TRIAL)] if a.case=='unauthorized' else [])}},a.rom,a.elf,Path('/tmp'),a.out,a.base_save,'headless')
    report=dict(ok=False,case=a.case,records=[],saves=[],rom_sha256=r.rep['rom_sha256'],elf_sha256=r.rep['elf_sha256'],evidence='diagnostic initial save, native keys, read-only bus')
    def persist(): (a.out/'voyage.json').write_text(json.dumps(report,indent=2)+'\n')
    def state(label,mode=None,dock=None,xy=None,owned=None,shot=True):
        g=r.g;sb=r.sym['gSaveBlock']
        def ptr(addr):
            v=int.from_bytes(g.read(addr,4),'little');assert 0x02000000<=v<=0x02040000-0x70,(label,hex(v));return v
        actor=ptr(ptr(r.sym['gFieldWork'])+0x14);anim=ptr(ptr(actor+0x50)+0x28)
        x,y,z=struct.unpack('<iii',g.read(actor+8,12));hulls=[];pool=ptr(r.sym['gActors'])
        for i in range(64):
            b=g.read(pool+i*0x70,0x70)
            if int.from_bytes(b[:4],'little') and int.from_bytes(b[0x4c:0x50],'little')==0x4e41564c:
                hx,hy,hz=struct.unpack_from('<iii',b,8);ha=ptr(ptr(pool+i*0x70+0x50)+0x28)
                hulls.append([hx/65536,hz/65536,int.from_bytes(g.read(ha,2),'little')])
        d=dict(label=label,mode=g.read(sb+0x1f2,1)[0],sprite=int.from_bytes(g.read(anim,2),'little'),xy=[x/65536,z/65536],y=y/65536,scene=int.from_bytes(g.read(sb+0x1c0,2),'little'),owned=r.flag(OWNED),dock=r.flag(EAST),trial=r.flag(TRIAL),hulls=hulls)
        report['records'].append(d);persist()
        if shot:r.s.shot(a.out/(label+'.png'))
        assert d['scene']==r.scene_id('SceneId_WorldMap'),d
        if mode is not None:assert d['mode']==mode,d
        if dock is not None:assert d['dock']==dock,d
        if xy is not None:assert d['xy']==list(xy),d
        if owned is not None:assert d['owned']==owned,d
        if d['mode']==3:assert d['sprite']==161 and not hulls,d
        elif d['mode']==0:
            assert d['sprite']==0,d
            if d['owned'] and max(abs(d['xy'][i]-LAND[d['dock']][i]) for i in range(2))<=128:
                assert hulls==[list(WATER[d['dock']])+[161]],d
            else:assert not hulls,d
        return d
    def press(key,n=6):r.s.hold([key],n);r.s.run(36)
    def save_reload(idx,mode,dock,xy):
        r.step(idx,{'native_save':{'flags':[hex(TRIAL),hex(OWNED),hex(EAST)]}})
        b=sp.Sav(r.saved.read_bytes()).buffer(0)
        d=dict(mode=b[sp.SAVEBLOCK_OFF+0x1f2],dock=sp.flag_get(b,EAST),owned=sp.flag_get(b,OWNED),trial=sp.flag_get(b,TRIAL),xy=[sp.sb_get(b,k)/65536 for k in ('x','z')]);report['saves'].append(d);persist()
        assert d==dict(mode=mode,dock=dock,owned=1,trial=1,xy=list(xy)),d
        r.step(idx+1,{'reload':True});r.s.run(60);state('reload-'+str(idx),mode,dock,xy,1)
    try:
        if a.case in ('parked-egress','invalid-sea-x','invalid-sea-z','missing-ownership'):
            # Input is an actual native save from the previous voyage. Only
            # the corruption cases mutate a disposable copy with checksums.
            sav=sp.Sav(a.base_save.read_bytes());b=sav.buffer(0)
            if a.case=='parked-egress':
                assert sp.flag_get(b,EAST) and b[sp.SAVEBLOCK_OFF+0x1f2]==0
                r.save=a.base_save
            else:
                assert sp.flag_get(b,OWNED) and b[sp.SAVEBLOCK_OFF+0x1f2]==3
                if a.case=='invalid-sea-x':sp.sb_put(b,'x',-65536)
                elif a.case=='invalid-sea-z':sp.sb_put(b,'z',12288*65536)
                else:sp.flag_put(b,OWNED,0)
                stamp=struct.unpack_from('<I',b,sp.SAVEBLOCK_OFF)[0];sp.stamp_diagnostic_buffer(b,stamp);sav.store(0,b)
                r.save=a.out/'corrupt-copy.sav';r.save.write_bytes(sav.d)
            r.start_session(r.save);r.continue_game();r.s.run(60)
            if a.case=='parked-egress':
                state('01-native-continue',0,1,LAND[1],1)
                r.s.hold(['RIGHT'],300);r.s.run(4);away=state('02-away-hull-unloaded',0,1,owned=1);assert away['xy'][0]>LAND[1][0]+128,away
                r.s.hold(['LEFT'],300);r.s.run(4);near=state('03-return-hull-recreated',0,1,owned=1);assert abs(near['xy'][0]-LAND[1][0])<2,near
                press('A');state('04-reboard',3,1,WATER[1],1)
            elif a.case=='missing-ownership':state('01-recovered-to-entrance',0,0,(5996,2856),0)
            else:state('01-recovered-to-last-dock',0,0,LAND[0],1)
            report['ok']=True;print(len(report['records']),'observations',report['ok'],flush=True);return 0
        r.make_save();r.start_session(r.save);r.boot();r.s.run(60)
        state('01-before-acquisition',0,0,LAND[0],0)
        press('A')
        if a.case=='unauthorized':state('02-acquisition-refused',0,0,LAND[0],0)
        else:
            state('02-owned-mainland',0,0,LAND[0],1);save_reload(10,0,0,LAND[0])
            r.s.hold(['A'],6);state('03-boarding',4,0,owned=1);r.s.run(36);state('04-boarded',3,0,WATER[0],1)
            for i,leg in enumerate(route['legs']):
                r.s.hold([leg['key']],leg['frames']);state(f'out-{i:02d}',3,0,leg['end'],1,shot=(i in (0,17,20,25)))
                if i==17:save_reload(20,3,0,leg['end'])
            state('05-east-arrival',3,0,WATER[1],1)
            r.s.hold(['A'],6);state('06-east-landing',5,1,owned=1);r.s.run(36);state('07-east-landed',0,1,LAND[1],1)
            save_reload(30,0,1,LAND[1]);r.s.hold(['RIGHT'],32);r.s.run(4);away=state('08-walk-inland',0,1,owned=1);assert away['xy'][0]>LAND[1][0]+8
            r.s.hold(['LEFT'],32);r.s.run(4);near=state('09-return-to-hull',0,1,owned=1);assert abs(near['xy'][0]-LAND[1][0])<2
            press('A');state('10-east-reboard',3,1,WATER[1],1)
            for i in reversed(range(len(route['legs']))):
                leg=route['legs'][i];target=route['legs'][i-1]['end'] if i else WATER[0]
                r.s.hold([OPPOSITE[leg['key']]],leg['frames']);state(f'return-{i:02d}',3,1,target,1,shot=(i in (0,17,25)))
            press('A');state('11-mainland-return',0,0,LAND[0],1);save_reload(40,0,0,LAND[0])
        report['ok']=True
    except Exception as e:
        report['error']=repr(e);print(report['error'],flush=True)
        if getattr(r,'s',None):
            try:r.s.shot(a.out/'failure.png')
            except Exception:pass
    finally:
        persist()
        if getattr(r,'s',None):r.s.stop()
    print(len(report['records']),'observations',report['ok'],flush=True);return int(not report['ok'])
if __name__=='__main__':raise SystemExit(main())
