#!/usr/bin/env python3
"""Native diagnostic chart and berth readback, not a natural campaign run.
All gameplay uses controller input. The bus is read-only. Verify the actual
OAM entry and uploaded tile, not just a source coordinate calculation.
"""
import argparse, json, struct
from pathlib import Path
from ashfall_runner import Run
import save_patch as sp

MAIN_LAND=(6192,3000); MAIN_WATER=(6216,3000)
EAST_LAND=(7912,3928); EAST_WATER=(7888,3928)
TRIAL,OWNED,EAST=0xb13,0xb14,0xb15

def screen(x,z): return (18+int(x)*216//12288,2+int(z)*136//12288)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('rom','elf','base-save','out'): p.add_argument('--'+key,type=Path,required=True)
    p.add_argument('--port-visit',action='store_true',help='include Port Veylan arrival, local berth, save/Continue and departure')
    a=p.parse_args(); assert not a.out.exists(), 'fresh evidence required'
    flags=['0x160','0x161','0x111','0x845','0x847','0x89e','0x96f','0x89f','0x8e2','0x950','0x9b8',hex(TRIAL)]
    r=Run({'name':'ship chart and home berth','start':{'mode':'diagnostic','scene':'SceneId_WorldMap','entrance':30,'xz':list(MAIN_LAND),'flags':flags,'clear':['0x20','0x21','0x834','0x9a7','0x9ba','0xb40',hex(OWNED),hex(EAST)]}},a.rom,a.elf,Path('/tmp'),a.out,a.base_save,'headless')
    report=dict(ok=False,records=[],rom_sha256=r.rep['rom_sha256'],elf_sha256=r.rep['elf_sha256'],start='diagnostic initial save; native controller input; read-only bus')
    def persist(): (a.out/'chart-report.json').write_text(json.dumps(report,indent=2)+'\n')
    def state():
        st=r.snap([TRIAL,OWNED,EAST]); st['mode']=r.g.read(r.sym['gSaveBlock']+0x1f2,1)[0]; return st
    def chart(label,want):
        before=state(); assert before['scene']==r.scene_id('SceneId_WorldMap'),before
        r.s.press('R',2); r.s.shot(a.out/(label+'.png'))
        addr=r.sym['gMapGridCellBuffer']; idx=struct.unpack('<H',r.g.read(addr,2))[0]; assert idx<128,idx
        off=struct.unpack('<H',r.g.read(r.sym['gVramCacheEntries']+4*idx+2,2))[0]
        tile=(off>>5)+4
        # GBA OBJ 1D tile address. Confirm art uploaded exactly and no duplicate.
        expected=struct.pack('<8I',0x00001000,0x0001f100,0x001ff100,0x01fff100,0x11111111,0x1ffffff1,0x01111110,0)
        art=r.g.read(0x06010000+tile*32,32)
        entries=[struct.unpack_from('<HHH',r.g.read(0x07000000,1024),i) for i in range(0,1024,8)]
        hits=[(a1&511,a0&255) for a0,a1,a2 in entries if a2&1023==tile and (a0&0x300)!=0x200 and not(a0&0xc00)]
        target=[] if want is None else [((screen(*want)[0]-4)&511,(screen(*want)[1]-4)&255)]
        d=dict(label=label,before=before,ship_marker=hits,expected=target,tile_match=art==expected,chart_tile=tile);report['records'].append(d);persist()
        assert art==expected,(label,art.hex(),expected.hex()); assert hits==target,d
        if want is not None:
            # Pan the hand away from the ship to confirm the marker is not a
            # cursor artifact and capture a clean readable chart screenshot.
            r.s.hold(['DOWN'],36);r.s.run(6)
            r.s.shot(a.out/(label+'-cursor-away.png'))
            moved=[struct.unpack_from('<HHH',r.g.read(0x07000000,1024),i) for i in range(0,1024,8)]
            hits2=[(a1&511,a0&255) for a0,a1,a2 in moved if a2&1023==tile and (a0&0x300)!=0x200 and not(a0&0xc00)]
            assert hits2==target,(label,hits2,target)
            d['cursor_away_marker']=hits2
        r.s.press('B',2);after=state();d['after']=after;persist()
        assert (after['x'],after['z'],after['scene'],after['mode'])==(before['x'],before['z'],before['scene'],before['mode']),d
    def xy():
        s=state();return s['x'],s['z']
    def save_reload(i):
        before=state();r.step(i,{'native_save':{'flags':[hex(TRIAL),hex(OWNED),hex(EAST)]}})
        b=sp.Sav(r.saved.read_bytes()).buffer(0)
        assert (sp.sb_get(b,'x')/65536,sp.sb_get(b,'z')/65536)==(before['x'],before['z']),before
        assert b[sp.SAVEBLOCK_OFF+0x1f2]==before['mode']
        assert sp.flag_get(b,EAST)==r.flag(EAST)
        r.step(i+1,{'reload':True});r.s.run(60)
        after=state(); assert (after['x'],after['z'],after['mode'])==(before['x'],before['z'],before['mode']),(before,after)
    try:
        r.make_save();r.start_session(r.save);r.boot();r.s.run(60)
        # Read both dedicated pier actor coordinates, not only scene template.
        # Scan the fixed actor-ID table; integrated builds reuse the unused
        # origin signpost slot and reserve IDs 64/65 for Aqueduct/Veylan.
        report['pier_slots']={}
        for i in range(8,66):
            # A null slot is normal; actor_position still rejects corrupt
            # pointers rather than hiding them as absent actors.
            pos=r.actor_position(i)
            if pos is None: continue
            if pos in ([6216,3020],[7896,3948]): report['pier_slots'][str(i)]=pos
        persist()
        assert list(report['pier_slots'].values()).count([6216,3020])==1,report['pier_slots']
        assert list(report['pier_slots'].values()).count([7896,3948])==1,report['pier_slots']
        r.s.shot(a.out/'mainland-berth.png');chart('unowned-chart',None)
        r.s.press('A',.8); assert r.flag(OWNED)==1;chart('owned-mainland-chart',MAIN_WATER)
        # Walk far from the hull, then return to the exact boarding lane.
        r.s.hold(['LEFT'],320);r.s.run(10);away=xy();report['inland']=away;persist();assert abs(away[0]-MAIN_LAND[0])>128,away
        chart('inland-chart',MAIN_WATER)
        r.walk(*MAIN_LAND,tol=1,budget=60);assert max(abs(x-y) for x,y in zip(xy(),MAIN_LAND))<=2,xy()
        r.s.press('RIGHT',wait=.2,hold=.06) # Face the mainland hull, as on the established R238 route.
        r.s.press('A',1.5);assert state()['mode']==3,state();chart('aboard-chart',xy())
        r.s.hold(['RIGHT'],240);r.s.run(4);assert xy()[0]>MAIN_WATER[0]+250,xy();chart('at-sea-chart',xy())
        save_reload(10);chart('sea-after-continue',xy())
        # The proven outward route has 1336 right, then 740 down.
        r.s.hold(['RIGHT'],1096);r.s.run(1);r.s.hold(['DOWN'],740);r.s.run(1)
        assert max(abs(x-y) for x,y in zip(xy(),EAST_WATER))<=4,xy()
        r.s.press('A',.8);assert state()['mode']==0 and r.flag(EAST)==1,state();r.s.shot(a.out/'east-berth.png');chart('east-moored-chart',EAST_WATER)
        save_reload(20);chart('east-after-continue',EAST_WATER)
        # Return along the proven inverse path. Boarding still works after
        # map open/close and a real east-berth save and Continue.
        if a.port_visit:
            # Keep the ship at the actual east dock. Approach the town from
            # inland: walking straight south at the shoreline is blocked.
            for i,point in enumerate(((7930,3928),(7930,3956),(7898,3956))):
                st=r.walk(*point,tol=1 if i==2 else 3,budget=80)
                report.setdefault('port_approach',[]).append({k:v for k,v in st.items() if not k.startswith('_')});persist()
                if i<2: assert st['scene']==r.scene_id('SceneId_WorldMap') and max(abs(st[k]-v) for k,v in zip(('x','z'),point))<=3,st
                else: assert st['scene']==r.scene_id('SceneId_NorthroadPortVeylan'),st
            r.s.run(120);r.s.shot(a.out/'port-arrival.png')
            spec=json.loads((Path(__file__).parent/'scenarios/pass457/veylan-functional-berth-owned.json').read_text())
            for i,step in enumerate(spec['steps'],1000):
                r.step(i,step);report['port_steps']=r.rep['steps'];persist()
            assert state()['mode']==3 and xy()==EAST_WATER and r.flag(EAST)==1,state()
            # Only the leader's sailing sprite may represent the actual ship.
            # The dock-tagged actor must not survive boarding.
            pool=int.from_bytes(r.g.read(r.sym['gActors'],4),'little')
            parked=[]
            for i in range(64):
                blob=r.g.read(pool+i*0x70,0x70)
                if int.from_bytes(blob[:4],'little') and int.from_bytes(blob[0x4c:0x50],'little')==0x4e41564c:parked.append(i)
            report['port_boarding']=dict(state=state(),parked_hulls=parked);persist()
            assert not parked,parked
        else:
            r.s.press('A',.8);assert state()['mode']==3,state()
        chart('east-reboarded-chart',xy())
        # Reuse the exact 65-leg collision-proven return route from the
        # shoreline voyage candidate. The straight inverse is blocked.
        legs = json.loads(Path(__file__).with_name('naval_ship_chart_return.json').read_text())
        report['return_legs'] = []
        for leg in legs:
            r.s.hold([leg['key']],leg['frames']); r.s.run(1)
            actual=xy(); report['return_legs'].append(dict(expected=leg['end'], actual=actual)); persist()
            assert actual==tuple(leg['end']),(leg,actual)
        assert max(abs(x-y) for x,y in zip(xy(),MAIN_WATER))<=4,xy()
        r.s.press('A',.8);assert state()['mode']==0 and r.flag(EAST)==0,state()
        chart('home-return-chart',MAIN_WATER)
        save_reload(30);chart('home-after-continue',MAIN_WATER)
        report['ok']=True
    except Exception as e:
        report['error']=repr(e);print(report['error'],flush=True)
        if getattr(r,'s',None):r.s.shot(a.out/'failure.png')
    finally:
        persist()
        if getattr(r,'s',None):r.s.stop()
    print(len(report['records']),'chart observations; pass:',report['ok'],flush=True)
    return int(not report['ok'])
if __name__=='__main__':raise SystemExit(main())
