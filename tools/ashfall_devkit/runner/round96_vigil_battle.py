#!/usr/bin/env python3
"""Paired native Vigil Ring test from actual Round 86 equip/unequip saves.
Diagnostic field start and injury only; no live memory writes or combat sim.
Requires exact ROM/ELF and corresponding native cartridge saves.
"""
import argparse
import hashlib
import json
from pathlib import Path
from ashfall_runner import Run
from battle_readback import read_battle_snapshot
from battle_controller import menu_up
from round86_vigil_readback import compare

SCENARIO = Path(__file__).resolve().parent / 'scenarios/pass457/ossuary-escort-entry.json'


def run_case(rom, elf, base, out, equipped, hp=350):
    out.mkdir(parents=True, exist_ok=False)
    sc = json.loads(SCENARIO.read_text())
    sc['name'] = 'round96-vigil-' + out.name
    sc['start']['injure'] = dict(hp=hp, pp=104, gauge_hp=(hp * 0x4000 + 579) // 580, gauge_pp=0x4000)
    r = Run(sc, rom, elf, '', out, base, 'headless')
    records = []
    def snap(name):
        r.s.frame(out / (name + '.png'))
        b = read_battle_snapshot(r.g, r.sym)
        records.append(dict(name=name, frame=r.s.frames, battle=b, menu=menu_up(r.s)))
        print(sc['name'], name, [(p['unit'],p['hp']) for p in b.get('party',[])], flush=True)
    try:
        r.make_save(); r.start_session(r.save); r.boot()
        for i, st in enumerate(sc['steps']): r.step(i, st)
        snap('opening')
        for _ in range(12):
            if menu_up(r.s): break
            r.s.press('A', 0.4)
        assert menu_up(r.s), 'Fight menu unavailable'
        snap('menu')
        r.s.press('A', 0.5); snap('command-start')
        for i in range(4):
            r.s.press('LEFT', 0.25); snap(f'defend-select-{i}')
            r.s.press('A', 0.4); snap(f'defend-confirm-{i}')
        for i in range(120):
            r.s.press('A', 0.18, hold=0.05); snap(f'play-{i:03}')
            if i > 5 and menu_up(r.s): break
        assert records[-1]['menu'], 'Next round menu not reached'
        assert all(rec['battle']['formation'] == 405 for rec in records)
        assert records[0]['battle']['party'][0]['hp'] == hp
        assert all(rec['battle']['party'][0]['hp_max'] == 580 for rec in records)
    finally:
        if getattr(r, 's', None): r.s.stop()
        (out/'trace.json').write_text(json.dumps(dict(rom_sha256=r.rep['rom_sha256'], elf_sha256=r.rep['elf_sha256'], base_sha256=hashlib.sha256(Path(base).read_bytes()).hexdigest(), start=sc['start'], records=records), indent=2))
    return records


def healing_events(records, unit=0):
    prev = None; changes = []
    for r in records:
        p = next(p for p in r['battle']['party'] if p['unit'] == unit)
        hp = p['hp']
        if prev is not None and hp != prev:
            changes.append(dict(frame=r['frame'], shot=r['name'], before=prev, after=hp, delta=hp-prev))
        prev = hp
    return changes


def main():
    p=argparse.ArgumentParser(); p.add_argument('--rom',type=Path,required=True);p.add_argument('--elf',type=Path,required=True);p.add_argument('--equipped',type=Path,required=True);p.add_argument('--removed',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args(); a.out.mkdir(parents=True,exist_ok=False)
    stat=compare(a.equipped,a.removed)
    on=run_case(a.rom,a.elf,a.equipped,a.out/'equipped',True)
    off=run_case(a.rom,a.elf,a.removed,a.out/'removed',False)
    cap=run_case(a.rom,a.elf,a.equipped,a.out/'near-cap',True,577)
    full=run_case(a.rom,a.elf,a.equipped,a.out/'full',True,580)
    x,y,z,w=map(healing_events,(on,off,cap,full))
    summary=dict(stats=stat, equipped_hp_events=x, removed_hp_events=y, near_cap_hp_events=z, full_hp_events=w, rom_sha256=hashlib.sha256(a.rom.read_bytes()).hexdigest(),elf_sha256=hashlib.sha256(a.elf.read_bytes()).hexdigest())
    (a.out/'comparison.json').write_text(json.dumps(summary,indent=2))
    assert [v['delta'] for v in x if v['delta']>0]==[6], x
    assert not y, y
    assert [v['delta'] for v in z if v['delta']>0]==[3], z
    assert cap[-1]['battle']['party'][0]['hp']==580
    assert not w, w
    print(json.dumps(summary,indent=2))

if __name__=='__main__': main()
