"""Bounded post-action HP damage and Reaper decrement from native turn_end.c.
Inputs are after native Unit_Calculate and the battle-continues decision.
No RNG, status hit chance, regeneration, gauge recalculation, or action simulation.
"""
import hashlib,re
from status_state import ROOT, END, UNIT, integer
UNITS=ROOT/'games/tbs/src/game/game/units.c'


def policy():
    raw=END.read_text(); body=raw[raw.index('// Damage at the turn\'s end'):raw.index('  Unit_CalculateFar(unitId);\n}',raw.index('// Damage at the turn\'s end'))]
    required=['if (battleContinues != 0)', 'if (plan->hauntDamage != 0)', 'Unit_AddHpFar(unitId, -plan->hauntDamage)', 'if (*poison != 0)', 's32 damage = unit->hpMax * *poison / 10;', 'Unit_AddHpFar(unitId, -damage)', 'if (unit->grimReaper != 0)', '--unit->grimReaper == 0 && Unit_AddHpFar(unitId, 0xc0000000) == 0']
    positions=[body.find(x) for x in required]
    if -1 in positions or positions!=sorted(positions):raise ValueError('native turn-end damage sequence changed')
    units=UNITS.read_text()
    if not all(x in units for x in ('s32 value = currentHp + delta;', 'result = Unit_ClampGaugeValue(value, maximumHp);','unit->hp = result;','if (value > maximum)','if (value >= 0)')):raise ValueError('native HP clamp changed')
    if not all(x in UNIT.read_text() for x in ('#define POISON_NORMAL 1','#define POISON_VENOM 2')):raise ValueError('native poison enum changed')


def review(c):
    if set(c)!={'schema','mode','battle_continues','hp','hp_max','haunt_damage','poison','grim_reaper'} or c['schema']!=1 or c['mode']!='post_action_status_damage':raise ValueError('explicit post-action contract required')
    if type(c['battle_continues']) is not bool:raise ValueError('explicit battle-continues flag required')
    maximum=integer(c['hp_max'],1,32767); hp=integer(c['hp'],0,maximum); haunt=integer(c['haunt_damage'],0,32767); poison=integer(c['poison'],0,2); reaper=integer(c['grim_reaper'],0,7)
    policy();events=[]
    def apply(kind,damage):
        nonlocal hp
        old=hp;hp=max(0,hp-damage);events.append(dict(kind=kind,nominal_damage=damage,hp_before=old,hp_after=hp))
    if c['battle_continues']:
        if haunt:apply('haunt',haunt)
        if poison:apply('poison',maximum*poison//10)
        if reaper:
            reaper-=1
            if not reaper:apply('grim_reaper',0x40000000)
    return dict(status='static_pass',scope='post-action HP mutations and Reaper countdown only; no native hit eligibility or recalculation',hp_after=hp,grim_reaper_after=reaper,events=events,sources={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (END,UNIT,UNITS)})
