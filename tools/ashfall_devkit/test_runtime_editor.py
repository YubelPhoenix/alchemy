import json
import pytest
from atmosphere.runtime_editor import compile_editor, defaults, validate

@pytest.mark.parametrize('bad',[{}, {'schema':True,'sound_radius':80,'ripple_cadence':64}, {'schema':1,'sound_radius':120,'ripple_cadence':64}, {'schema':1,'sound_radius':80,'ripple_cadence':96}, {'schema':1,'sound_radius':80,'ripple_cadence':64,'map':'nythera'}, {'schema':1,'sound_radius':'80','ripple_cadence':64}])
def test_reject(bad):
    with pytest.raises(ValueError):validate(bad)

def test_default_and_edit(tmp_path):
    default=compile_editor(defaults(),tmp_path/'default')
    assert len(default['adapters'])==9 and all(a['matches_installed'] for a in default['adapters'])
    assert len(default['guard_headers'])==4 and len(default['regional_profiles'])==14
    changed=compile_editor(dict(schema=1,sound_radius=64,ripple_cadence=128),tmp_path/'changed')
    assert {a['id'] for a in changed['adapters'] if not a['matches_installed']}=={'sound','ripple'}
    assert '#define CV_SOUND_RADIUS 64\n' in (tmp_path/'changed/sound/caer_vareth_sound.inc').read_text()
    assert '#define CV_RIPPLE_CADENCE 128\n' in (tmp_path/'changed/ripple/caer_vareth_ripple.inc').read_text()
    assert 'not verified' in changed['native_status']
    assert (tmp_path/'changed/Editor.html').is_file()
    for row in changed['maps'].values():assert (tmp_path/'changed'/row['image']).is_file()
    with pytest.raises(FileExistsError):compile_editor(defaults(),tmp_path/'default')
