#!/usr/bin/env python3
"""Pass429 diagnostic: acquisition, voyage, native town entry/rest/save/exit, reboard and return."""
import argparse,hashlib,json,struct
from pathlib import Path
from ashfall_runner import Run
import save_patch as sp
TRIAL,OWNED,EAST=0xb13,0xb14,0xb15
FLAGS=[TRIAL,OWNED,EAST]
WORLD='SceneId_WorldMap';PORT='SceneId_NorthroadPortVeylan'
LAND=[(6008,2792),(7912,3928)];WATER=[(6008,2768),(7888,3928)]
OPPOSITE={'LEFT':'RIGHT','RIGHT':'LEFT','UP':'DOWN','DOWN':'UP'}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('rom','elf','base-save','out','survey'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--case',choices=['roundtrip','unauthorized','unowned','west-parked'],default='roundtrip')
    a=p.parse_args(); assert not a.out.exists()
    route=json.loads(a.survey.read_text())['regions'][0]['route'];assert tuple(route['points'][0])==WATER[0] and tuple(route['points'][-1])==WATER[1]
    flags=['0x90a','0x93e'];clear=[hex(n) for n in FLAGS]
    if a.case!='unauthorized':flags.append(hex(TRIAL));clear.remove(hex(TRIAL))
    if a.case in ('west-parked','unauthorized'):flags.append(hex(OWNED));clear.remove(hex(OWNED))
    if a.case in ('unowned','unauthorized'):flags.append(hex(EAST));clear.remove(hex(EAST))
    start=LAND[0] if a.case=='roundtrip' else LAND[1]
    r=Run({'name':'Veylan native '+a.case,'start':{'mode':'diagnostic','scene':WORLD,'entrance':59,'xz':list(start),'flags':flags,'clear':clear,'coins':80,'injure':{'hp':17,'pp':4}}},a.rom,a.elf,Path('/tmp'),a.out,a.base_save,'headless')
    report=dict(ok=False,case=a.case,records=[],saves=[],rom_sha256=r.rep['rom_sha256'],elf_sha256=r.rep['elf_sha256'],script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),survey_sha256=hashlib.sha256(a.survey.read_bytes()).hexdigest(),evidence='diagnostic initial save, native keys, read-only bus')
    def persist():
        (a.out/'roundtrip.json').write_text(json.dumps(report,indent=2)+'\n');r.write_report()
    def state(label,scene=WORLD,mode=None,dock=None,xy=None,owned=None,shot=True,entrance=None):
        d=r.snap(FLAGS);g=r.g;sb=r.sym['gSaveBlock'];d['mode']=g.read(sb+0x1f2,1)[0];d['label']=label
        if d['scene']==r.scene_id(WORLD):
            def ptr(addr):
                v=int.from_bytes(g.read(addr,4),'little');assert 0x02000000<=v<=0x02040000-0x70,(label,hex(v));return v
            actor=ptr(ptr(r.sym['gFieldWork'])+0x14);anim=ptr(ptr(actor+0x50)+0x28);pool=ptr(r.sym['gActors']);hulls=[]
            for i in range(64):
                b=g.read(pool+i*0x70,0x70)
                if int.from_bytes(b[:4],'little') and int.from_bytes(b[0x4c:0x50],'little')==0x4e41564c:
                    hx,hy,hz=struct.unpack_from('<iii',b,8);ha=ptr(ptr(pool+i*0x70+0x50)+0x28);hulls.append([hx/65536,hz/65536,int.from_bytes(g.read(ha,2),'little')])
            d['sprite']=int.from_bytes(g.read(anim,2),'little');d['hulls']=hulls
        report['records'].append(d);persist()
        if shot:r.s.shot(a.out/(label+'.png'))
        assert d['scene']==r.scene_id(scene),d
        if entrance is not None:assert d['entrance']==entrance,d
        if mode is not None:assert d['mode']==mode,d
        if dock is not None:assert d['flags'][hex(EAST)]==dock,d
        if owned is not None:assert d['flags'][hex(OWNED)]==owned,d
        if xy is not None:assert (d['x'],d['z'])==tuple(xy),d
        if scene==WORLD:
            if mode==3:assert d['sprite']==161 and not d['hulls'],d
            elif mode==0:
                assert d['sprite']==0,d
                if owned and dock is not None and max(abs(d[k]-LAND[dock][i]) for i,k in enumerate(('x','z')))<=128:
                    assert d['hulls']==[list(WATER[dock])+[161]],d
                else:assert not d['hulls'],d
        return d
    def press(key,n=6):r.s.hold([key],n);r.s.run(36)
    def save_reload(idx,scene,mode,dock,xy=None):
        r.step(idx,{'native_save':{'flags':[hex(n) for n in FLAGS]}})
        b=sp.Sav(r.saved.read_bytes()).buffer(0)
        d=dict(scene=sp.sb_get(b,'sceneId'),mode=b[sp.SAVEBLOCK_OFF+0x1f2],dock=sp.flag_get(b,EAST),owned=sp.flag_get(b,OWNED),trial=sp.flag_get(b,TRIAL),xy=[sp.sb_get(b,k)/65536 for k in ('x','z')]);report['saves'].append(d);persist()
        assert d['scene']==r.scene_id(scene) and d['mode']==mode and d['dock']==dock and d['owned']==d['trial']==1,d
        if xy is not None:assert d['xy']==list(xy),d
        r.step(idx+1,{'reload':True});r.s.run(60);state('reload-'+str(idx),scene,mode,dock,xy,1)
    try:
        r.make_save();r.start_session(r.save);r.boot();r.s.run(60)
        if a.case!='roundtrip':
            state('01-gate-start',mode=0,owned=int(a.case in ('west-parked','unauthorized')))
            r.step(1,{'walk_to':[7952,3940],'tol':8,'budget':60,'expect_scene':WORLD});r.s.run(60)
            d=state('02-gate-refused',mode=0,owned=int(a.case in ('west-parked','unauthorized')))
            assert abs(d['x']-7952)<=8 and abs(d['z']-3940)<=8,d
        else:
            state('01-before-acquisition',mode=0,dock=0,xy=LAND[0],owned=0)
            press('A');state('02-owned',mode=0,dock=0,xy=LAND[0],owned=1)
            press('A');state('03-boarded',mode=3,dock=0,xy=WATER[0],owned=1)
            for i,leg in enumerate(route['legs']):
                r.s.hold([leg['key']],leg['frames']);state(f'out-{i:02d}',mode=3,dock=0,xy=leg['end'],owned=1,shot=(i in (0,17,25)))
            press('A');state('04-east-landed',mode=0,dock=1,xy=LAND[1],owned=1)
            # Native controller input toward the gated world icon. Stop on actual scene change.
            for i in range(30):
                r.s.hold(['RIGHT'],8);r.s.run(4)
                if r.snap()['scene']!=r.scene_id(WORLD):break
                if i==4:r.s.shot(a.out/'05-approach.png')
            r.s.run(120)
            state('06-port-arrival',PORT,0,1,owned=1,entrance=1)
            # Reuse Claude runner's native lodging scenario without its diagnostic start.
            lodging=json.loads((Path(__file__).parent/'scenarios/veylan-lodging-roundtrip.json').read_text())['steps']
            for i,step in enumerate(lodging):
                if 'native_save' in step:step={'native_save':{'flags':[hex(n) for n in FLAGS]}}
                r.step(100+i,step);persist()
            state('07-port-reloaded',PORT,0,1,owned=1)
            b=sp.Sav(r.saved.read_bytes()).buffer(0);assert all(sp.flag_get(b,n) for n in FLAGS)
            for i,target in enumerate(((312,280),(280,344),(152,344),(152,424),(152,458))):
                scene=PORT if i<4 else WORLD
                r.step(200+i,{'walk_to':list(target),'tol':5,'budget':60,'expect_scene':scene});persist()
            r.s.run(120);state('08-world-return',mode=0,dock=1,xy=LAND[1],owned=1,entrance=105)
            save_reload(300,WORLD,0,1,LAND[1]);press('A');state('09-reboarded',mode=3,dock=1,xy=WATER[1],owned=1,entrance=105)
            for i in reversed(range(len(route['legs']))):
                leg=route['legs'][i];target=route['legs'][i-1]['end'] if i else WATER[0]
                r.s.hold([OPPOSITE[leg['key']]],leg['frames']);state(f'return-{i:02d}',mode=3,dock=1,xy=target,owned=1,shot=(i in (0,17,25)),entrance=105)
                if i==17:save_reload(310,WORLD,3,1,target)
            press('A');state('10-mainland-return',mode=0,dock=0,xy=LAND[0],owned=1,entrance=105);save_reload(320,WORLD,0,0,LAND[0])
        report['ok']=True
    except Exception as e:
        report['error']=repr(e);print(report['error'],flush=True)
        if getattr(r,'s',None):
            try:r.s.shot(a.out/'failure.png')
            except Exception:pass
    finally:
        r.rep['ok']=report['ok'];r.rep['status']='passed' if report['ok'] else 'failed'
        if not report['ok']:r.rep['error']=report.get('error','incomplete')
        persist()
        if getattr(r,'s',None):r.s.stop()
    print(len(report['records']),'observations',report['ok'],flush=True);return int(not report['ok'])
if __name__=='__main__':raise SystemExit(main())
