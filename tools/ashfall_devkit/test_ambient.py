"""atmosphere/ambient.py: effects for any map from a list, and the one routine that plays them."""
import copy
import json
import re
import subprocess
from pathlib import Path

import pytest

from atmosphere import ambient
from atmosphereforge import m

SPEC = json.loads((m.ROOT / 'tools/ashfall_devkit/map_factory/specs/port_veylan_ambient.json').read_text())
RUNTIME = (m.ROOT / 'games/tbs/src/scene/ashfall_ambient.inc').read_text()
CAPITAL = (m.ROOT / 'games/tbs/src/scene/caer_vareth_particle_runtime.inc').read_text()


def test_example_is_sound_and_written_nowhere_else(tmp_path):
    r = ambient.author(SPEC, tmp_path / 'out')
    assert r['status'] == 'static_pass' and r['native'] == 'not run' and r['emitters'] == 2
    assert sorted(p.name for p in (tmp_path / 'out').iterdir()) == ['placement.png', 'receipt.json', 'veylan_ambient.inc']


def test_rows_match_the_runtime_table(tmp_path):
    """A row must have exactly the fields of struct AmbientEmitter, in its order: compile both."""
    struct = RUNTIME[RUNTIME.index('struct AmbientEmitter {'):RUNTIME.index('};') + 2]
    c = tmp_path / 't.c'
    c.write_text('typedef short s16; typedef int s32; typedef unsigned char u8; typedef unsigned short u16;\n#define AMBIENT_NO_WIND 31\n'
                 '#define SC_WAIT(n) 0, (n)\n#define SC_SET(a, b) 21, (a), (b)\n#define SC_RELEASE 27\nenum { SW_SCALE_X, SW_SCALE_Y };\n' + struct +
                 '\nstatic int calls; static void Ambient_Emit(const struct AmbientEmitter *e) { calls += e->script[0] == 0 && e->cadence == 64; }\n' + ambient.rows(SPEC) +
                 'int main(void) { Veylan_UpdateAmbient(); return !(calls == 2 && sVeylanAmbient[0].lift == 108 && sVeylanAmbient[0].grey == 1 && sVeylanAmbient[1].spread[2] == 20 '
                 '&& sVeylanAmbient[1].minDarkness == 4 && sVeylanAmbient[1].script == sVeylanAmbient1Script); }\n')
    subprocess.run(['cc', '-std=c99', '-Wall', '-Wextra', '-Werror', str(c), '-o', str(tmp_path / 't')], check=True)
    subprocess.run([str(tmp_path / 't')], check=True)


@pytest.mark.parametrize('change, reason', [
    (dict(at=[2000, 176]), 'outside the map'), (dict(at=[138, 100]), 'outside the map'), (dict(kind='snow'), 'kind is one of'), (dict(lift=-4), 'lift'),
    (dict(spread=[0, 0]), 'spread'), (dict(colour='red'), 'unknown option'), (dict(id='autumn-tree'), 'unique')])
def test_mistakes_are_refused(change, reason):
    spec = copy.deepcopy(SPEC); spec['emitters'][0].update(change)
    with pytest.raises(ValueError, match=reason):
        ambient.validate(spec, m.Source.get(SPEC['map']))


def test_permanent_night_has_no_daylight_cadence():
    text = ambient.rows(dict(SPEC, policy='permanent_night'))
    assert re.search(r'autumn-tree \*/ \{[^}]*\}, 64, 64, 285, 1, 0, 0,.* 64, 64, 16384', text)


def test_the_capital_uses_the_same_routine():
    """Its two reviewed effects are rows now (its roofs have no chimneys); a fourth copy of the code must not come back."""
    assert CAPITAL.count('Ambient_Emit(&') == 2 and CAPITAL.count('Actor_Create(') == 1             # the cat is a resident, not an emitter
    for k in (k for k in ambient.KINDS.values() if k['sprite'] != 222):
        assert f'#define CV_{dict({285: "FLY", 24: "RIPPLE"})[k["sprite"]]}_SPRITE {k["sprite"]}' in ''.join(
            (m.ROOT / f'games/tbs/src/scene/caer_vareth_{n}.inc').read_text() for n in ('fireflies', 'ripple'))
