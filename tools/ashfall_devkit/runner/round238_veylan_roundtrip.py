#!/usr/bin/env python3
"""One connected diagnostic Veylan dispatch, medical cargo and return voyage.
Ownership, registered eastern berth and lamp are seeded; all subsequent quest
flags and rewards must be earned by ordinary controller input. No live writes.
Existing Round181/191 controller routes are retained, including asymmetric sea legs.
"""
import argparse
import json
from pathlib import Path
from ashfall_runner import Run

PORT = 'SceneId_NorthroadPortVeylan'
WORLD = 'SceneId_WorldMap'
TOWN = 'SceneId_Lalivero'
FLAGS = (0xb13, 0xb14, 0xb15, 0xb18, 0xb46, 0xb8b, 0xb47, 0xb8c, 0xb8d, 0xb8e, 0xb95, 0xb40, 0x160)
START = {'mode': 'diagnostic', 'scene': 'SceneId_NorthroadPortVeylan', 'entrance': 1, 'xz': [200, 284],
         'flags': ['0x160','0x161','0x111','0x845','0x847','0x89e','0x96f','0x89f','0x8e2','0x950','0x9b8','0xb13','0xb14','0xb15','0xb18','0xb46'],
         'clear': ['0x20','0x21','0x834','0xb8b','0xb47','0xb8c','0xb8d','0xb8e','0xb95','0x9a7','0x9ba','0xb40'],
         'coins': 100, 'clear_inventory': 'party'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for key in ('rom', 'elf', 'base-save', 'out'):
        p.add_argument('--' + key, type=Path, required=True)
    a = p.parse_args()
    if a.out.exists():
        p.error('output directory already exists')
    r = Run({'name': 'round238-veylan-connected-roundtrip', 'start': START}, a.rom, a.elf, Path('/tmp'), a.out, a.base_save, 'headless')
    r.s = None
    rep = r.rep
    rep.update(status='running', observations=[], sailing=[])
    i = 0

    def step(st):
        nonlocal i
        r.step(i, st)
        i += 1
        r.write_report()

    def state(label, scene, flags, coins=100, vials=0, mode=0, xy=None):
        st = r.snap(FLAGS)
        st.update(label=label, mode=r.g.read(r.sym['gSaveBlock'] + 0x1f2, 1)[0], vials=r.item_count(0xb6))
        rep['observations'].append(st)
        r.write_report()
        r.s.shot(a.out / (label + '.png'))
        assert st['scene'] == r.scene_id(scene) and st['mode'] == mode, st
        assert st['coins'] == coins and st['vials'] == vials, st
        assert all(r.flag(f) == v for f, v in {0xb13:1, 0xb14:1, 0xb18:1, 0xb46:1, 0xb40:0, **flags}.items()), st
        if xy:
            assert max(abs(st[k]-v) for k,v in zip(('x','z'),xy)) <= 3, st

    def walk(pt, scene=PORT, tol=4):
        step({'walk_to': list(pt), 'tol': tol, 'budget': 100, 'expect_scene': scene})

    def talk(actor, no=False):
        step({'press':'UP','hold':0.08,'wait':0.4})
        step({'press':'A','hold':0.12,'wait':1.2})
        step({'expect':{'dialogue':'open','talk_actor':actor}})
        step({'free':True,'max':40,'shots':True,'reject_menu':True,'wait':2, **({'pre':'RIGHT'} if no else {})})

    def save():
        step({'native_save':{'flags':[hex(f) for f in FLAGS]}})
        step({'reload':True})
        r.s.run(60)

    def sail(key, frames, expected=None):
        r.s.hold([key],frames)
        r.s.run(1)
        st = r.snap(FLAGS)
        rep['sailing'].append({'key':key,'frames':frames,'expected':expected,'actual':[st['x'],st['z']]})
        r.write_report()
        if expected is not None:
            assert [st['x'],st['z']] == expected, (key,frames,st,expected)

    try:
        r.make_save(); r.start_session(r.save); r.boot(); r.s.run(60)
        state('01-dispatch-unearned', PORT, {0xb15:1,0xb8b:0,0xb47:0,0xb8c:0,0xb8d:0,0xb8e:0,0xb95:0})
        talk(8)
        state('02-dispatch-accepted', PORT, {0xb15:1,0xb8b:1,0xb47:0,0xb8c:0,0xb8d:0,0xb8e:0})
        for pt in [(200,344),(280,344),(336,344),(376,344),(392,360),(456,360),(456,232),(488,232),(488,216),(520,216),(520,136),(536,136),(536,120)]:
            walk(pt,tol=3 if pt == (536,120) else 5)
        step({'press':'UP','hold':0.06,'wait':0.2})
        step({'press':'A','hold':0.12,'wait':1.5})
        step({'expect':{'dialogue':'open','talk_actor':11}})
        step({'press':'A','hold':0.12,'wait':3})
        state('03-eastern-mooring',WORLD,{0xb15:1,0xb8b:1,0xb47:0},xy=(7912,3928))
        step({'press':'A','hold':0.12,'wait':1.5})
        state('04-westbound',WORLD,{0xb15:1,0xb8b:1,0xb47:0},mode=3,xy=(7888,3928))
        legs = json.loads(Path(__file__).with_name('naval_ship_chart_return.json').read_text())
        for leg in legs:
            sail(leg['key'],leg['frames'],leg['end'])
        state('05-mainland-water',WORLD,{0xb15:1,0xb8b:1,0xb47:0},mode=3,xy=(6216,3000))
        step({'press':'A','wait':1.5})
        state('06-mainland-landed',WORLD,{0xb15:0,0xb8b:1,0xb47:0},xy=(6192,3000))
        save()
        state('07-mainland-continue',WORLD,{0xb15:0,0xb8b:1,0xb47:0,0x160:1},xy=(6192,3000))
        for pt in [(6184,3000),(6184,2996),(6176,2996),(6176,2992),(6168,2992),(6168,2932),(5996,2930)]:
            walk(pt,WORLD,3)
        walk((5996,2900),TOWN,3);r.s.run(120)
        state('08-lalivero-arrival',TOWN,{0xb15:0,0xb8b:1,0xb47:0})
        for pt in [(248,344),(248,280),(184,280),(184,208),(72,208)]:
            walk(pt,TOWN)
        talk(18)
        state('09-dispatch-received',TOWN,{0xb15:0,0xb8b:1,0xb47:1,0xb8d:0})
        talk(18)
        state('10-cargo-earned',TOWN,{0xb15:0,0xb8b:1,0xb47:1,0xb8d:1,0xb8e:0},vials=1)
        for pt in [(184,208),(184,280),(248,280),(248,344)]:
            walk(pt,TOWN)
        walk((248,456),WORLD); r.s.run(120)
        state('11-town-exit',WORLD,{0xb15:0,0xb8d:1},vials=1,xy=(5996,2930))
        for pt in [(6168,2932),(6168,2992),(6176,2992),(6176,2996),(6184,2996),(6184,3000),(6192,3000)]:
            walk(pt,WORLD,1)
        step({'press':'RIGHT','hold':0.06,'wait':0.2})
        step({'press':'A','hold':0.12,'wait':1.5})
        state('12-eastbound',WORLD,{0xb15:0,0xb8d:1},vials=1,mode=3,xy=(6216,3000))
        r.s.hold(['RIGHT'],240); r.s.run(4)
        st = r.snap(FLAGS); xy=(st['x'],st['z'])
        rep['sailing'].append({'key':'RIGHT','frames':240,'actual':list(xy)})
        state('13-mid-voyage',WORLD,{0xb15:0,0xb8d:1},vials=1,mode=3,xy=xy)
        save(); state('14-sea-continue',WORLD,{0xb15:0,0xb8d:1},vials=1,mode=3,xy=xy)
        sail('RIGHT',1096); sail('DOWN',740)
        state('15-veylan-water',WORLD,{0xb15:0,0xb8d:1},vials=1,mode=3,xy=(7888,3928))
        step({'press':'A','wait':1.5})
        state('16-veylan-landed',WORLD,{0xb15:1,0xb8d:1},vials=1,xy=(7912,3928))
        walk((7930,3928),WORLD,3); walk((7930,3956),WORLD,3); walk((7898,3956),PORT,1)
        r.s.run(120)
        state('17-veylan-arrival',PORT,{0xb15:1,0xb8b:1,0xb47:1,0xb8d:1,0xb8c:0,0xb8e:0},vials=1)
        for pt in [(152,344),(200,344),(200,284)]:walk(pt)
        talk(8)
        state('18-dispatch-paid',PORT,{0xb8b:1,0xb47:1,0xb8d:1,0xb8c:1,0xb8e:0},coins=160,vials=1)
        talk(8)
        state('19-cargo-delivered',PORT,{0xb8c:1,0xb8d:1,0xb8e:1,0xb95:0},coins=260)
        talk(8,no=True)
        state('20-rigging-declined',PORT,{0xb8c:1,0xb8e:1,0xb95:0},coins=260)
        talk(8)
        state('21-rigging-funded',PORT,{0xb8c:1,0xb8e:1,0xb95:1},coins=220)
        save(); state('22-final-continue',PORT,{0xb8c:1,0xb8e:1,0xb95:1},coins=220)
        talk(8); state('23-repeat',PORT,{0xb8c:1,0xb8e:1,0xb95:1},coins=220)
        rep.update(ok=True,status='passed')
    except Exception as e:
        rep.update(ok=False,status='failed',error=repr(e))
        print(repr(e),flush=True)
        if r.s:
            try:r.s.shot(a.out/'failure.png')
            except Exception:pass
    finally:
        r.write_report()
        if r.s:r.s.stop()
    print(rep.get('ok'),flush=True)
    return int(not rep.get('ok'))

if __name__ == '__main__':
    raise SystemExit(main())
