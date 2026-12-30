#!/usr/bin/env python3
"""Build a reproducible *diagnostic*, never a naturally earned save.

Uses the linked ROM's character growth/experience, class, element, and item
records. Native Continue refreshes Psynergy; persisted derived stats are reconstructed
from the same input tables, then cross-checked against native recalculation. Only a separate copy of the input cartridge is changed.
"""
import argparse
import hashlib
import json
import random
import struct
import subprocess
from pathlib import Path
import save_patch as sp

HEROES = ('Isaac', 'Garet', 'Ivan', 'Mia')
ELEMENTS = (0, 2, 3, 1)
# Existing late-game equipment, not proof of natural acquisition; no duplicate
# rare gear or encounter-specific victory rewards. One item per equip type.
GEAR = ((0x09, 0x54, 0x7c, 0x97), (0x06, 0x52, 0x7b, 0x98),
        (0x3f, 0x70, 0x8e, 0xaa), (0x40, 0x71, 0x8d, 0xab))
SUPPLIES = ((0xb6, 4), (0xba, 2), (0xbd, 2))


def digest(data):
    return hashlib.sha256(data).hexdigest()


def growth(curve, old, target, rng):
    """Native integer growth rule with explicitly synthetic deterministic RNG."""
    return sum((rng.randrange(65536) * 20 // 65536 +
                curve[min(level // 20, 4) + 1] - curve[min(level // 20, 4)]) // 20
               for level in range(old + 1, target + 1)) - (growth(curve, target, old, rng) if target < old else 0)


def shop_gear(record, unit, level):
    """An early party's: the dearest plain thing of each kind it can wear and would have the coins for."""
    best = {}; purse = 1000 * (level / 10) ** 2.5
    for item in range(1, 0xb0):
        rec = record('gItem_DefinitionTable', item, 0x2c); price, kind = struct.unpack_from('<H', rec)[0], rec[2]
        if kind in (1, 2, 3, 4) and not rec[3] & 0xb and struct.unpack_from('<H', rec, 4)[0] & (1 << unit) and 0 < price <= purse and price > best.get(kind, (0, 0))[0]:
            best[kind] = (price, item)
    return tuple(i for _, i in best.values())


def derived_stats(base, elemental, equipment, djinn_records, class_record, lit):
    """Unit_Calculate's neutral-stage, healthy-character path; reject curse.

    This is restricted to the diagnostic gear, not a general battle simulator.
    Stats order follows class multipliers: HP PP attack defense agility luck.
    """
    stats = list(base) + [0, 0, 1]  # HP regen, PP regen, turns
    elements = [list(pair) for pair in elemental]
    bonus = [0, 0]
    effects = []
    add = {1:0, 2:6, 3:1, 4:7, 5:4, 6:5, 26:8}
    scale = {7:0, 8:6, 9:1, 10:7, 11:2, 12:3, 13:4, 14:5}
    for item in equipment:
        if item[3]&3: raise ValueError('unsupported cursed gear')
        stats[2] += struct.unpack_from('<h',item,8)[0]
        stats[3] += struct.unpack_from('<b',item,10)[0]
        for off in range(0x18,0x28,4):
            kind, amount = struct.unpack_from('<Bb',item,off)
            if kind in add: stats[add[kind]] += amount
            elif 15<=kind<=18: elements[kind-15][0] += amount
            elif 19<=kind<=22: elements[kind-19][1] += amount
            elif kind in (23,24): bonus[kind-23] += amount
            elif kind in scale: effects.append((scale[kind],amount))
            elif kind not in (0,27): raise ValueError(f'unsupported equipment effect {kind}')
    for dj in djinn_records:
        for i,v in enumerate(struct.unpack_from('<6b',dj,4)): stats[i]+=v
    for i,mul in enumerate(class_record[8:14]): stats[i]=stats[i]*mul//10
    for i,mul in effects: stats[i]=stats[i]*mul//10
    if lit: stats[7]+=4
    stats=[max(0,min(v,m)) for v,m in zip(stats,(1999,1999,999,999,999,99,10000,200,2))]
    elements=[[max(0,min(v,200)) for v in pair] for pair in elements]
    return stats,elements,bonus


def generate(rom, symbols, raw, level=40, djinn=6, seed=457, *, vault=False):
    # Vault precedes Ivan joining the party. Use only the first Venus Djinni
    # and modest starter-town equipment, never the endgame gear profile.
    roster = HEROES[:2] if vault else HEROES
    counts_by_member = (1, 0) if vault else (djinn,) * len(roster)
    gear = ((0x10, 0x59, 0x7f),) * 2 if vault else GEAR
    supplies = ((0xb4, 4),) if vault else SUPPLIES
    if not ((5 <= level <= 7 and djinn == 1) if vault else
            (5 <= level <= 99 and 1 <= djinn <= 9)):
        raise ValueError('diagnostic range: Vault level 5–7, one Venus Djinni; otherwise level 5–99 (under 30 in shop gear), 1–9 per hero')
    if len(raw) != 65536:
        raise ValueError('expected isolated 64 KiB cartridge')
    def record(name, row, size):
        off = symbols[name] - 0x08000000 + row * size
        if off < 0 or off + size > len(rom):
            raise ValueError(f'{name} outside linked ROM')
        return rom[off:off+size]
    sav = sp.Sav(raw)
    b = sav.buffer(0)
    sb = sp.SAVEBLOCK_OFF
    if ([i for i in range(8) if sp.flag_get(b, i)] != list(range(len(roster))) or
            list(b[sb+0x1f8:sb+0x1f8+len(roster)]) != list(range(len(roster))) or
            sp.flag_get(b, 0x20)):
        raise ValueError('require selected adult party in native order')
    element_counts = {e: n for e, n in zip(ELEMENTS, counts_by_member)}
    if any(sp.flag_get(b, 48+20*e+j) for e in range(4) for j in range(element_counts.get(e, 0), 20)):
        raise ValueError('would remove a previously earned Djinn; choose another base')
    rng = random.Random(seed)
    series = struct.unpack('<16i', record('gClass_SeriesByElements', 0, 64))
    classes = [record('gClass_DefinitionTable', n, 0x54) for n in range(203)]
    # All selected Djinn are Set, so no recovery queue may survive the copy.
    b[sb+0x14:sb+0x118] = bytes(0x104)
    manifest = []
    for unit, element in enumerate(ELEMENTS[:len(roster)]):
        djinn = counts_by_member[unit]
        off = sb + 0x2c0 + unit*0x14c
        if b[off+0x128] != unit or b[off:off+15].split(b'\0')[0].decode() != HEROES[unit]:
            raise ValueError('base cartridge has unexpected unit identity')
        old = b[off+15]
        if old > level and level >= 30:
            raise ValueError('fixture never de-levels')
        char = record('gCharacter_DefinitionTable', unit, 0xb4)
        offsets = (0x10,0x12,0x18,0x1a,0x1c,0x1e)
        base_stats = []
        for i, pos in enumerate(offsets):
            fmt = '<B' if i == 5 else '<H'
            curve = struct.unpack_from('<6B' if i == 5 else '<6H', char, 0x50+12*i)
            value = struct.unpack_from(fmt,b,off+pos)[0]+growth(curve,old,level,rng)
            struct.pack_into(fmt,b,off+pos,value)
            base_stats.append(value)
        b[off+15] = level
        b[off+0x1f:off+0x22] = b'\x01\x00\x00'
        struct.pack_into('<I',b,off+0x124,struct.unpack('<I',record('gCharacter_LevelExpTable', unit*99+level-1,4))[0])
        masks = [0]*4; masks[element] = (1<<djinn)-1
        counts = [0]*4; counts[element] = djinn
        struct.pack_into('<8I',b,off+0xf8,*(masks+masks))
        b[off+0x118:off+0x120] = bytes(counts+counts)
        levels = [v+10*c for v,c in zip(char[0x92:0x96],counts)]
        order = sorted(range(4),key=lambda j:(-levels[j],j))
        primary,secondary = order[:2]
        s = series[4*primary+(secondary if levels[secondary]>9 else primary)]
        cls = next(i for i in range(202,0,-1) if struct.unpack_from('<i',classes[i])[0]==s and all(v>=10*r for v,r in zip(levels,classes[i][4:8])))
        b[off+0x129] = cls
        elemental=[]
        for e,v in enumerate(levels):
            pr = struct.unpack('<2H',record('gElement_PowerResistByLevel',min(v//10,15),4))
            elemental.append(tuple(x+v%10 for x in pr))
            struct.pack_into('<2H',b,off+0x24+4*e,*elemental[-1])
        # Preserve native quest items and Psynergy-granting inventory entries.
        retained = []
        for item in struct.unpack_from('<15H',b,off+0xd8):
            n = item&0x1ff
            if n:
                rec = record('gItem_DefinitionTable', n,0x2c)
                if rec[2] == 6 or rec[3]&8:
                    retained.append(item)
        inv=[]; types=set()
        for item in gear[unit] if vault or level >= 30 else shop_gear(record, unit, level):
            rec=record('gItem_DefinitionTable',item,0x2c)
            typ,flags,mask=rec[2],rec[3],struct.unpack_from('<H',rec,4)[0]
            if typ not in (1,2,3,4) or typ in types or flags&3 or not (mask&(1<<unit)):
                raise ValueError(f'illegal equipment {item:#x} for {HEROES[unit]}')
            types.add(typ); inv.append(item|0x200)
        for item,count in supplies:
            if not record('gItem_DefinitionTable',item,0x2c)[3]&0x10:
                raise ValueError('supply is not stackable')
            inv.append(item|((count-1)<<11))
        inv+=retained
        if len(inv)>15: raise ValueError('fixture cannot fit retained quest items')
        struct.pack_into('<15H',b,off+0xd8,*(inv+[0]*(15-len(inv))))
        # Reconstruct coherent save-time derived values, rather than leave
        # old midgame maxima in place until the first battle round.
        equipped=[record('gItem_DefinitionTable',v&0x1ff,0x2c) for v in inv if v&0x200]
        djinn_records=[record('gDjinn_DefinitionTable',20*element+j,12) for j in range(djinn)]
        stats, derived_elements, equip_bonus=derived_stats(base_stats,elemental,equipped,djinn_records,classes[cls],sp.flag_get(b,(0x110,0x112,0x113,0x111)[unit]))
        hp,pp,atk,defense,agi,luck,hpregen,ppregen,turns=stats
        struct.pack_into('<2H',b,off+0x14,0x4000,0x4000)
        struct.pack_into('<4h3H4B',b,off+0x34,hp,pp,hp,pp,atk,defense,agi,luck,turns,hpregen,ppregen)
        for e,pair in enumerate(derived_elements):struct.pack_into('<2H',b,off+0x48+4*e,*pair)
        b[off+0x12b:off+0x14a]=bytes(0x1f)
        b[off+0x142:off+0x144]=bytes(equip_bonus)
        for j in range(djinn):
            sp.flag_put(b,48+20*element+j,1)
            sp.flag_put(b,128+20*element+j,0)
        manifest.append(dict(unit=unit,name=HEROES[unit],inherited_level=old,level=level,base_stats=base_stats,derived_stats=dict(hp=hp,pp=pp,attack=atk,defense=defense,agility=agi,luck=luck,hp_regen=hpregen,pp_regen=ppregen,turns=turns),class_id=cls,element_levels=levels,djinn_masks=masks,inventory=inv))
    b[0x0c]=level; b[0x0d]=manifest[0]['class_id']
    b[0x18:0x1c]=bytes(counts_by_member + (0,) * (4-len(roster)))
    b[0x22]=sum(counts_by_member)
    stamp=sp.rom_build_stamp(rom,symbols['Resource_BuildStamp'])
    sp.stamp_diagnostic_buffer(b,stamp)
    sav.store(0,b)
    result=bytes(sav.d)
    if sp.Sav(result).buffer(0)!=b: raise ValueError('save sector round-trip failed')
    return result, dict(classification='synthetic diagnostic inputs; NOT natural acquisition or balance approval',level=level,djinn_per_hero=None if vault else counts_by_member[0],djinn_by_member=list(counts_by_member),seed=seed,rom_sha256=digest(rom),source_sha256=digest(raw),output_sha256=digest(result),party=manifest)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('rom','elf','base','out'): p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--level',type=int,default=40); p.add_argument('--djinn',type=int,default=6);p.add_argument('--seed',type=int,default=457); p.add_argument('--vault',action='store_true')
    a=p.parse_args()
    if a.out.exists(): raise ValueError('refuse to overwrite existing cartridge')
    symbols={x[2]:int(x[0],16) for line in subprocess.check_output(['nm',str(a.elf)],text=True).splitlines() if len(x:=line.split())==3}
    data,report=generate(a.rom.read_bytes(),symbols,a.base.read_bytes(),a.level,a.djinn,a.seed,vault=a.vault)
    report['elf_sha256']=digest(a.elf.read_bytes())
    a.out.write_bytes(data); a.out.with_suffix('.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
