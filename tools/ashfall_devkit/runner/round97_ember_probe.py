#!/usr/bin/env python3
"""Diagnostic signature unlock and live cast, not natural balance acceptance.
Level 11/12 copies alter only Garet's level, for menu eligibility (not stats).
The actual cast uses the existing unmodified level-35 party as its base.
"""
import argparse, json, struct, hashlib
from pathlib import Path
from ashfall_runner import Run
from battle_controller import BattleReader, menu_up
from battle_readback import read_battle_snapshot
from tactical_probe import menu, select, tap, actions, committed
from save_patch import Sav, SAVEBLOCK_OFF

SCENARIO=Path(__file__).resolve().parent/'scenarios/pass457/ossuary-escort-entry.json'
ABILITY=131

def stage_data(r,b):
    p=int.from_bytes(r.g.read(r.sym['gEnemyUnits'],4),'little')
    return {str(e['unit']):struct.unpack('<b',r.g.read(p+(e['unit']-128)*0x14c+0x137,1))[0] for e in b['enemies']}

def run(rom,elf,base,out,level=None):
    out.mkdir(parents=True,exist_ok=False)
    if level is not None:
        sav=Sav(base.read_bytes()); b=sav.buffer(0); b[SAVEBLOCK_OFF+0x2c0+0x14c+15]=level; sav.store(0,b)
        base=out/'level-only-base.sav'; base.write_bytes(sav.d)
    sc=json.loads(SCENARIO.read_text()); sc['name']='round97-ember-'+out.name
    r=Run(sc,rom,elf,'',out,base,'headless'); records=[]; result={}
    try:
        r.make_save();r.start_session(r.save);r.boot()
        for i,st in enumerate(sc['steps']):r.step(i,st)
        reader=BattleReader(r.g,r.sym)
        for _ in range(12):
            if menu_up(r.s): break
            r.s.press('A',.4)
        assert menu_up(r.s)
        tap(r.s,'A',.5)
        select(r.s,reader,'defend',out,0)
        assert menu(reader)['actor']==1
        tap(r.s,'RIGHT');tap(r.s,'A',.65)
        m=menu(reader); assert m['phase']=='submenu' and m['actor']==1,m
        available=m['abilities']; available=available[:available.index(0)] if 0 in available else available
        initial=read_battle_snapshot(r.g,r.sym); result.update(level=initial['party'][1]['level'],abilities=available,initial=initial)
        r.s.frame(out/'garet-psynergy.png')
        if level is not None:
            assert result['level']==level
            assert (ABILITY in available)==(level>=12),available
            return result
        idx=available.index(ABILITY)
        def cursor():
            ptr=reader._ptr('gBattleMenuWork')
            row,page=struct.unpack('<ii',r.g.read(ptr+0x30,8))
            return page,row
        page,row=cursor()
        for _ in range(7):
            if page==idx//5*5: break
            tap(r.s,'RIGHT',.25);page,row=cursor()
        assert page==idx//5*5,(page,row,idx)
        for _ in range(5):
            if row==idx%5: break
            tap(r.s,'DOWN',.25);page,row=cursor()
        assert page+row==idx,(page,row,idx)
        r.s.frame(out/'ember-selected.png'); before=actions(reader)
        tap(r.s,'A',.5); r.s.frame(out/'ember-target.png'); tap(r.s,'A',.5)
        assert committed(before,actions(reader),1,1,ABILITY),actions(reader)
        result['queued_action']=[a for a in actions(reader) if a['unit']==1 and a['parameter']==ABILITY]
        for actor in (2,3):
            assert menu(reader)['actor']==actor,menu(reader)
            select(r.s,reader,'defend',out,actor)
        for i in range(120):
            r.s.press('A',.18,hold=.05); shot=f'play-{i:03}'; r.s.frame(out/(shot+'.png'))
            b=read_battle_snapshot(r.g,r.sym)
            if not b.get('active'):break
            records.append(dict(shot=shot,frame=r.s.frames,battle=b,stages=stage_data(r,b)))
            if i>5 and menu_up(r.s):break
        assert records and menu_up(r.s),'next round not reached'
        pp=[x['battle']['party'][1]['pp'] for x in records]; start=initial['party'][1]['pp']; assert start-8 in pp,(start,pp)
        result['pp_start']=start;result['pp_min']=min(pp)
        initial_hp={e['unit']:e['hp'] for e in initial['enemies']}
        result['damaged']=[u for u,h in initial_hp.items() if any(e['unit']==u and e['hp']<h for x in records for e in x['battle']['enemies'])]
        result['lowered_resistance']=[u for u in initial_hp if any(x['stages'].get(str(u),0)<0 for x in records)]
        assert len(result['damaged'])>=2,result
        assert result['lowered_resistance'],result
        return result
    finally:
        if getattr(r,'s',None):r.s.stop()
        result.update(rom_sha256=r.rep['rom_sha256'],elf_sha256=r.rep['elf_sha256'],base_sha256=hashlib.sha256(base.read_bytes()).hexdigest(),records=records)
        (out/'trace.json').write_text(json.dumps(result,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--rom',type=Path,required=True);p.add_argument('--elf',type=Path,required=True);p.add_argument('--base',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--case',choices=('11','12','cast'),required=True);a=p.parse_args()
    r=run(a.rom,a.elf,a.base,a.out,None if a.case=='cast' else int(a.case));print(json.dumps({k:v for k,v in r.items() if k!='records'},indent=2))
