#!/usr/bin/env python3
"""R467: source-bound optional settlement lighting coverage; native read-only bus."""
import argparse, hashlib, json, struct
from pathlib import Path
from ashfall_runner import Run
from lighting_clock_trace import TAG, phase, elapsed
from lighting_frame_profile import hardware_banks
from atmosphere.lighting_coverage import compile_matrix, ROUTE_BINDINGS, ROUTES, ROOT
import save_patch as sp


def run_case(binding,label,initial,a):
    out=a.out/binding['id']/label;out.mkdir(parents=True,exist_ok=False)
    route=ROOT/ROUTES/binding['route'];raw=route.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==binding['route_sha256']
    sc=json.loads(raw);sc['name']=f"lighting-coverage-{binding['id']}-{label}";steps=sc['steps'];sc['steps']=[]
    sav=sp.Sav(a.base.read_bytes());b=sav.buffer(0);struct.pack_into('<I',b,sp.SAVEBLOCK_OFF+8,TAG|initial);sav.store(0,b)
    seed=out/'seed.sav';seed.write_bytes(sav.d)
    r=Run(sc,a.rom,a.elf,'.',out,seed,'headless');r.s=None;rep=r.rep;rep.update(ok=False,seed_phase=initial,route_sha256=binding['route_sha256']);rows=[]
    def observe(label):
        pal=r.g.read(0x05000000,1024);s=r.snap();row=dict(label=label,frame=r.s.frames,engine=int.from_bytes(r.g.read(r.sym['gPlayTimeFrames'],4),'little'),phase=phase(int.from_bytes(r.g.read(r.sym['gSaveBlock']+8,4),'little')),scene=s['scene'],xz=[s['x'],s['z']],palette=hardware_banks(pal));rows.append(row);return row
    def hold(name,scene):
        start=observe(name+'-0');r.shot(name+'-000');group=[start]
        for i in range(1,61):
            r.s.run(10);q=observe(name+f'-{i*10}');group.append(q)
            if i%6==0:r.shot(name+f'-{i*10:03}')
        result=dict(engine=group[-1]['engine']-start['engine'],clock=elapsed(start['phase'],group[-1]['phase']),emulated=group[-1]['frame']-start['frame'],bad_intervals=[i for i,(x,y) in enumerate(zip(group,group[1:])) if y['engine']-x['engine']!=10 or elapsed(x['phase'],y['phase'])!=10 or y['frame']-x['frame']!=10],palettes={k:len({x['palette'][k] for x in group}) for k in start['palette']},start_phase=start['phase'],end_phase=group[-1]['phase'],scene_constant=all(x['scene']==r.scene_id(scene) for x in group),position_constant=all(x['xz']==start['xz'] for x in group),first_palette=start['palette'],last_palette=group[-1]['palette'])
        result['strict_pass']=result['emulated']==result['engine']==result['clock']==600 and not result['bad_intervals'] and result['scene_constant'] and result['position_constant'];return result
    try:
        r.make_save();r.start_session(r.save);r.boot();r.s.run(60)
        assert r.snap()['scene']==r.scene_id(binding['scene'])
        rep['exterior']=hold('exterior',binding['scene'])
        r.s.press('START',wait=1.5);assert r.flag(0x106),'menu failed';p=observe('menu-before')['phase'];r.s.run(120);rep['menu_paused']=observe('menu-after')['phase']==p;r.s.press('B',wait=1.5);assert not r.flag(0x106),'menu did not close'
        if label in ('day','night'):
            # Original route is executed unmodified. At the interior expectation,
            # collect an independent hold before continuing to the exterior.
            for i,step in enumerate(steps):
                r.step(i,step)
                if step.get('expect',{}).get('scene')==binding['interior'] and 'interior' not in rep:
                    r.s.run(60);rep['interior']=hold('inside',binding['interior'])
            assert r.snap()['scene']==r.scene_id(binding['scene']);r.s.run(60);rep['returned']=observe('returned');r.shot('returned-final')
            rep['return_palette_same']=rep['returned']['palette']['ambient_bg']==rep['exterior']['first_palette']['ambient_bg']
        rep['timing_pass']=rep['exterior']['strict_pass'] and rep.get('interior',{}).get('strict_pass',True) and rep['menu_paused']
        rep['transition_observed']=rep['exterior']['palettes']['ambient_bg']>1 if label in ('dusk','dawn') else None
        if label=='rollover':
            ex=rep['exterior'];rep['rollover_observed']=ex['start_phase']>107000 and ex['end_phase']<1000
            r.step(0,{'native_save':{}});saved=phase(struct.unpack_from('<I',sp.Sav(r.saved.read_bytes()).buffer(0),sp.SAVEBLOCK_OFF+8)[0]);r.step(1,{'reload':True});loaded=observe('continued');rep['save_continue']=dict(saved=saved,loaded=loaded['phase'],delta=elapsed(saved,loaded['phase']),scene=loaded['scene'],pass_=loaded['scene']==r.scene_id(binding['scene']) and elapsed(saved,loaded['phase'])<300);r.shot('continued')
        rep['protected_banks_stable']=all(rep['exterior']['palettes'][k]==1 for k in ('reserved_bg','reserved_obj','actor_obj'))
        rep['ok']=rep['timing_pass'] and rep['transition_observed'] is not False and rep['protected_banks_stable'] and rep.get('return_palette_same',True) and rep.get('rollover_observed',True) and rep.get('save_continue',{}).get('pass_',True)
    except Exception as e:
        import traceback
        rep['error']=repr(e);rep['traceback']=traceback.format_exc()
    finally:
        if r.s:r.s.stop()
        rep['status']='passed' if rep['ok'] else 'failed';r.write_report();(out/'trace.json').write_text(json.dumps(rows,indent=2))
    result={k:rep.get(k) for k in ('ok','error','exterior','interior','menu_paused','transition_observed','protected_banks_stable','return_palette_same','timing_pass','rollover_observed','save_continue','rom_sha256','elf_sha256')}
    print(binding['id'],label,json.dumps({k:result[k] for k in ('ok','error','transition_observed','protected_banks_stable','return_palette_same','timing_pass')}),flush=True);return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('rom','elf','base','out'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--case',choices=tuple(ROUTE_BINDINGS));p.add_argument('--rollover',action='store_true');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
    matrix=compile_matrix();results={}
    for binding in matrix['routes']:
        if a.case and binding['id']!=a.case:continue
        if a.rollover:
            case=run_case(binding,'rollover',107600,a);results[binding['id']]=dict(cases={'rollover':case},ok=case['ok']);(a.out/'summary.json').write_text(json.dumps(results,indent=2));continue
        cases={label:run_case(binding,label,initial,a) for label,initial in binding['phases'].items()}; day=cases['day'];night=cases['night'];result=dict(cases=cases)
        result['outdoor_day_night_distinct']=bool(day.get('exterior') and night.get('exterior') and day['exterior']['first_palette']['ambient_bg']!=night['exterior']['first_palette']['ambient_bg'])
        result['interior_day_night_identical']=bool(day.get('interior') and night.get('interior') and day['interior']['first_palette']==night['interior']['first_palette'] and all(v==1 for c in (day,night) for v in c['interior']['palettes'].values()))
        result['protected_banks_across_phases']=all(c.get('exterior') for c in cases.values()) and all(len({c['exterior']['first_palette'][k] for c in cases.values()})==1 for k in ('reserved_bg','reserved_obj','actor_obj'))
        result['ok']=all(c['ok'] for c in cases.values()) and result['outdoor_day_night_distinct'] and result['interior_day_night_identical'] and result['protected_banks_across_phases'];results[binding['id']]=result
        (a.out/'summary.json').write_text(json.dumps(results,indent=2));print(binding['id'],result['ok'],result['outdoor_day_night_distinct'],result['interior_day_night_identical'],flush=True)
    return 0 if results and all(r['ok'] for r in results.values()) else 1
if __name__=='__main__':raise SystemExit(main())
