#!/usr/bin/env python3
"""Export source-matched compiled combat rows; no gameplay balance claims.

Optional upstream source comparison normalizes numeric and enum aliases. The
compiled table is authoritative for current numeric ability slots. No guessed
ROM addresses, and no modification to source or game content.
"""
import argparse
import csv
import hashlib
import json
import re
import struct
from pathlib import Path
if __package__:
    from .actor_budget import elf_objects
else:
    from actor_budget import elf_objects

FORMULAS = ['blank','heal_hp','effect','attack','attack_multiplied','damage',
            'enemy_damage','effect_only','summon','no_power','pp_damage','heal_pp']


def clean(text):
    return re.sub(r'/\*.*?\*/|//[^\n]*', '', text, flags=re.S)


def enum_ids(text):
    ids = {}
    for key, val in re.findall(r'\b(ABILITY_\w+)\s*=\s*(0x[0-9a-fA-F]+|\d+|ABILITY_\w+)\s*(?=,|\})', clean(text)):
        ids[key] = ids[val] if val.startswith('ABILITY_') else int(val, 0)
    return ids


def table_rows(text, symbol):
    """Top-level designated initializers, with preceding source comments."""
    body = text.split(symbol, 1)[1].split('= {', 1)[1]
    # Tables use one four-space-indented opening brace per row.
    rows = []
    for m in re.finditer(r'^    \{\s*\n(.*?)^    \},?\s*$', body, re.M | re.S):
        prev = body[:m.start()].splitlines()
        comments = []
        while prev and (not prev[-1].strip() or prev[-1].strip().startswith('//')):
            line = prev.pop().strip()
            if line.startswith('//'):
                comments.append(line[2:].strip())
        rows.append((' '.join(reversed(comments)), clean(m.group(1))))
    if not rows:
        raise ValueError('no rows in ' + symbol)
    return rows


def slots(text, ids):
    m = re.search(r'\.abilities\s*=\s*\{([^}]+)\}', text)
    tokens = [] if not m else [x.strip() for x in m[1].split(',') if x.strip()]
    values = [ids[x] if x.startswith('ABILITY_') else int(x, 0) for x in tokens]
    if len(values) > 8:
        raise ValueError('more than eight ability slots')
    return values + [0] * (8-len(values))


def unique_bytes(elf, names):
    result = {}
    for canonical, _, raw in elf_objects(elf, names):
        if canonical in result and result[canonical] != raw:
            raise ValueError('compiled copies disagree: ' + canonical)
        result[canonical] = raw
    if set(result) != names:
        raise ValueError('missing compiled data: ' + str(names-set(result)))
    return result


def write_csv(path, rows):
    with path.open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def export(root, elf, dest, upstream=None):
    game = root / 'games/tbs'
    ids = enum_ids((game/'include/ability_ids.h').read_text())
    ar = table_rows((game/'src/game/abilities.c').read_text(), 'gAbilityDefinitions')
    er = table_rows((game/'src/game/enemies.c').read_text(), 'gEnemy_Definitions')
    names = {'gAbilityDefinitions','gEnemy_Definitions','gSarahStages'}
    data = unique_bytes(elf, names)
    ab, en, sa = (data[n] for n in ('gAbilityDefinitions','gEnemy_Definitions','gSarahStages'))
    if len(ab)!=16*len(ar) or len(en)!=84*len(er) or len(sa)!=36*4:
        raise ValueError('source and compiled table size mismatch')
    abilities=[]
    for i,(name,_) in enumerate(ar):
        target,flags,element,effect,icon,_,_,_,rng,pp,power,field,*_ = struct.unpack_from('<10BH4B', ab, 16*i)
        formula = flags & 15
        abilities.append(dict(ability_id=i, source_comment=name, aliases='|'.join(k for k,v in ids.items() if v==i),
            target_mode=target, flags=flags, formula_id=formula, formula=FORMULAS[formula] if formula<len(FORMULAS) else 'unknown',
            element=element,effect=effect,range=rng,pp_cost=pp,power=power,field_psynergy=field,icon=icon))
    enemies=[]; enemy_slots=[]
    for i,(name,row) in enumerate(er):
        raw=en[84*i:84*(i+1)]
        level=raw[15]; hp,pp,atk,defense,agi=struct.unpack_from('<5H',raw,16)
        actual=list(struct.unpack_from('<8H',raw,56)); expected=slots(row,ids)
        if actual!=expected:
            raise ValueError(f'enemy row {i} source/compiled slot mismatch: {expected} vs {actual}')
        enemies.append(dict(enemy_row=i,enemy_id=i+8,source_comment=name,level=level,hp=hp,pp=pp,attack=atk,defense=defense,agility=agi,luck=raw[26],turns=raw[27],hp_regen=raw[28],pp_regen=raw[29],element_preset=raw[52],target_strategy=struct.unpack_from('<b',raw,53)[0],action_strategy=struct.unpack_from('<b',raw,54)[0],item_action_mask=raw[55],ability_slots='|'.join(map(str,actual)),runtime_override='Sarah stage, party scaling, AI overrides' if i==135 else ''))
        for j,aid in enumerate(actual):
            if aid>=len(abilities): raise ValueError(f'enemy {i} has invalid ability {aid}')
            a=abilities[aid]
            enemy_slots.append(dict(enemy_row=i,slot=j,ability_id=aid,ability_name=a['source_comment'],formula=a['formula'],power=a['power'],pp_cost=a['pp_cost'],range=a['range'],element=a['element'],effect=a['effect'],item_slot=int(bool(raw[55]&(1<<j)))))
    stages=[]
    for i,place in enumerate(('Vault','Kalay','Tolbi','Lalivero')):
        level,turns,*rest=struct.unpack_from('<2B16H2x',sa,36*i)
        hp,atk,defense,agi,luck,coins,xp=rest[:7]; moves=rest[7:15]; potions=rest[15]
        # Native compiled stage stride is 36 bytes, including two tail padding bytes.
        stages.append(dict(stage=i,place=place,level=level,turns=turns,hp=hp,attack=atk,defense=defense,agility=agi,luck=luck,coins=coins,xp=xp,abilities='|'.join(map(str,moves)),potions=potions,scales_up=i>0))
    dest.mkdir(parents=True,exist_ok=True)
    for name,rows in [('abilities',abilities),('enemies',enemies),('enemy_slots',enemy_slots),('sarah_stages',stages)]:
        write_csv(dest/(name+'.csv'),rows)
    report=dict(elf_sha256=hashlib.sha256(elf.read_bytes()).hexdigest(),ability_rows=len(abilities),enemy_rows=len(enemies),source_verified_slots=len(enemy_slots),sarah_stage_rows=len(stages),upstream_comparison='not supplied')
    if upstream:
        upids=enum_ids((upstream/'games/tbs/include/ability_ids.h').read_text())
        upr=table_rows((upstream/'games/tbs/src/game/enemies.c').read_text(),'gEnemy_Definitions')
        diffs=[]
        for i,(_,row) in enumerate(upr[:len(er)]):
            old=slots(row,upids); new=list(map(int,enemies[i]['ability_slots'].split('|')))
            if old!=new:
                for j,(a,b) in enumerate(zip(old,new)):
                    if a!=b: diffs.append(dict(enemy_row=i,slot=j,upstream_ability=a,current_ability=b,current_ability_name=abilities[b]['source_comment']))
        if diffs: write_csv(dest/'upstream_slot_diff.csv',diffs)
        report.update(upstream_comparison='normalized source numeric IDs; same-ID definition changes not covered',upstream_rows=len(upr),changed_slots=len(diffs),changed_rows=len({d['enemy_row'] for d in diffs}))
    (dest/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    return report


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[2]);p.add_argument('--elf',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--upstream',type=Path)
    a=p.parse_args();print(json.dumps(export(a.root,a.elf,a.out,a.upstream),indent=2))

if __name__=='__main__': main()
