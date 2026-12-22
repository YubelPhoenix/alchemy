import pytest
from atmosphere.lighting_coverage import ROOT, HEADER, SCENES, policies, compile_matrix


def test_source_bound_matrix():
    m=compile_matrix()
    assert m['registered_count']==67 and m['targeted_count']==5
    assert set(m['source_registered'].values())=={'town','dungeon'}
    assert {r['id'] for r in m['routes']}=={'mournhollow','veilrest','forsaken-parish','eldermere','blackmere'}
    assert all(r['interior'] not in m['source_registered'] for r in m['routes'])
    assert len(m['outside_this_matrix'])==62
    assert m['native_status']=='not_run'


def test_unrecognized_policy_clause_fails_closed():
    h=(ROOT/HEADER).read_text();s=(ROOT/SCENES).read_text()
    with pytest.raises(ValueError,match='unexpected policy clause'):
        policies(h.replace('(scene) == (s16)(s32)&SceneId_Vale ||','1 ||'),s)


def test_duplicate_scene_rejected():
    h=(ROOT/HEADER).read_text();s=(ROOT/SCENES).read_text()
    with pytest.raises(ValueError,match='duplicate or undeclared'):
        policies(h.replace('&SceneId_ValePlaza','&SceneId_Vale'),s)


def test_nythera_and_moonlight_never_admitted():
    h=(ROOT/HEADER).read_text();s=(ROOT/SCENES).read_text()
    with pytest.raises(ValueError,match='protected moonlight'):
        policies(h.replace('&SceneId_ValePlaza','&SceneId_NorthroadMoonlightVillage'),s)


def test_missing_scene_declaration_rejected():
    h=(ROOT/HEADER).read_text();s=(ROOT/SCENES).read_text().replace('extern char SceneId_Vale;','')
    with pytest.raises(ValueError,match='duplicate or undeclared'):
        policies(h,s)
