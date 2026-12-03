#!/usr/bin/env python3
"""Read-only combat-cap audit; compare declared vs initialized caps, not balance."""
import json,re,subprocess,sys
from pathlib import Path

def report(root):
    root=Path(root); game=root/'games/tbs'; units=(game/'src/game/game/units.c').read_text(); hdr=(game/'include/battle/battle_unit.h').read_text(); rounds=(game/'src/battle/battle/round.c').read_text(); party=(game/'src/game/game/party.c').read_text()
    hp=int(re.search(r'^#define UNIT_HP_MAX\s+(\d+)',hdr,re.M)[1]); turns=int(re.search(r'CLAMP\(stats->turns, 0, (\d+)\);',units)[1])
    assert 'CLAMP(stats->hp, 0, statLimit);' in units and 'unit->hpMax = stats->hp;' in units
    assert 'statLimit = UNIT_HP_MAX;' in units and 'unit->actionsPerRound = stats->turns;' in units
    assert 'for (copyIndex = 0; copyIndex < unit->actionsPerRound; copyIndex++)' in rounds
    assert 'Unit_Calculate(unitId);' in party and 'unit->classId = 0;' in party
    routes=json.loads(subprocess.check_output([sys.executable,str(root/'tools/dark_story/check_weyard_combat_routes.py')]))
    rows=[]
    for route in routes['routes']:
        if route['name']=='Sarah':continue
        for e in route['enemies']:
            rows.append(dict(name=route['name'],row=e['row'],configuredHP=e['hp'],initialHPCap=min(e['hp'],hp),configuredActions=e['turns'],initialActionCap=min(e['turns'],turns)))
    rows.append(dict(name='Heart (preserved superboss)',row=101,configuredHP=11500,initialHPCap=min(11500,hp),configuredActions=3,initialActionCap=min(3,turns)))
    rows.append(dict(name='Kegare (preserved superboss)',row=104,configuredHP=9500,initialHPCap=min(9500,hp),configuredActions=3,initialActionCap=min(3,turns)))
    for e in routes['sarahStages']:
        rows.append(dict(name='Sarah stage '+str(e['stage']),row=135,configuredHP=e['hp'],initialHPCap=min(e['hp'],hp),configuredActions=e['turns'],initialActionCap=min(e['turns'],turns)))
    return dict(scope='Source-derived initial caps, not a runtime test except separately recorded Heart; Sarah HP can scale upward within cap; reflects current source; not approval of combat balance.',enemyHPCap=hp,actionCap=turns,rows=rows)
if __name__=='__main__':
    print(json.dumps(report(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[2]),indent=2))
