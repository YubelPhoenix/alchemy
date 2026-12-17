"""Lower Weyard rescue must not depend on surface daylight."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_world_aware_departure_preserves_rescue_prerequisites():
    source = (ROOT / 'games/tbs/src/scene/northroad.c').read_text()
    talk = source.split('static void Northroad_DunrathTalkPrisoner(s32 actor) {', 1)[1].split('static void Northroad_DunrathRestore', 1)[0]
    gate = 'Northroad_IsBelow() || AshfallClock_Phase(gSaveBlock.ashfallDayClock) >= ASHFALL_DUSK_START'
    assert talk.index('FLAG_DUNRATH_CELL_RELEASED') < talk.index('FLAG_DUNRATH_PRISONER_RESCUED') < talk.index('FLAG_DUNRATH_PRISONER_DEPARTED') < talk.index(gate) < talk.index('Northroad_DunrathDeparture();')
    escort = source.split('static void Northroad_DunrathEscort(void) {', 1)[1].split('static void Northroad_DunrathDeparture', 1)[0]
    assert escort.index('if (Northroad_IsBelow())') < escort.index('MsgDunrathRescueGuardAfter') < escort.index('} else {') < escort.index('MsgDunrathRescueEscort')


def test_exact_build_departure_receipts():
    evidence = ROOT / 'docs/round620-evidence'
    result = json.loads((evidence / 'summary.json').read_text())
    cases = {c['case']: c for c in result['cases']}
    for key in ('below-day', 'below-night', 'below-connected', 'below-record', 'below-move', 'below-gate', 'surface-day', 'surface-dusk', 'below-cinematic'):
        report = json.loads((evidence / key / 'report.json').read_text())
        assert cases[key]['ok'] and report['ok']
        assert report['rom_sha256'] == result['rom_sha256']
    assert result['cinematic']['status'] == 'continuous'
    assert result['cinematic']['frames'] == 473
    assert result['cinematic']['actors']['ACTOR_DUNRATH_PRISONER']['largest_step'] < 2.1
