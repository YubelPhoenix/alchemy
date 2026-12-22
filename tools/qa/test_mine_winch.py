"""The Survey Cavern's lever and winch are things, not marks on the floor one can stand on."""
from pathlib import Path
R = Path(__file__).resolve().parents[2]
S = (R/'games/tbs/src/scene/survey_excavation_scene.inc').read_text()
def test_controls_stand_on_their_marks():
    g = [r.split() for r in (R/'games/tbs/src/map/map_editor_kalaysurveyexcavationoriginal/map.txt').read_text().split('\n')[1:] if r]
    for x, z, b in ((120, 376, '32'), (344, 296, '33')):
        assert g[z//16][x//16].split(':')[1] == b
        assert '{SPRITE_MINE_WINCH, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,PIXELS(%d),0,PIXELS(%d)' % (x, z) in S
def test_they_answer_and_show_their_state():
    for a, e in (('LEVER', 'Release'), ('WINCH', 'Operate')):
        assert '{TRIGGER_TALK,SURVEY_ACTOR_%s,CONDITION_ALWAYS,EVENT(SurveyExcavation_%s)}' % (a, e) in S
    assert S.count('SurveyExcavation_ShowControls();') == 3
def test_sprite_registered():
    d = R/'games/tbs/src/graphics/sprite'
    for b in ('sprites', 'spriteja', 'spriteit'): assert '\nSPR_100\t32\t32\t0x100' in (d/(b+'.tsv')).read_text()
    assert 'SPR_100' in (d/'layout.tsv').read_text().split() and (d/'spr_100.tsv').read_text().count('anim\t') == 5
