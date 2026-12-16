"""R476: source-bound editorial delta, preserve choreography and restitution branches."""
import json
import re
import sys
from round_source_scope import ROOT, at, live_function, function
sys.path.insert(0, str(ROOT / 'tools'))
from dark_story_rewrite import validate, CONTROL_RE
BASE='5013be0d78900be177dd74b1954caa97968c08ff'
PO='games/tbs/text/en.po'
TIP='9bc27cf483'


def test_exact_editorial_scope():
    current=at(TIP,PO)
    old=at(BASE,PO)
    rows=json.loads((ROOT/'docs/round476-evidence/dialogue-diff.json').read_text())
    assert {r['id'] for r in rows}=={13651,13652,13653,13654,13655,13656,13657,13658,13661}
    for r in rows:
        assert current.count(r['after_block'])==1 and old.count(r['before_block'])==1
        validate(str(r['id']),r['before'],r['after'])
        assert CONTROL_RE.findall(r['before'])==CONTROL_RE.findall(r['after'])
        current=current.replace(r['after_block'],r['before_block'],1)
    assert current==old
    assert at(TIP,'games/tbs/src/scene/altin.c')==at(BASE,'games/tbs/src/scene/altin.c')
    for r in rows:
        assert (ROOT/PO).read_text().count(r['after_block'])==1


def test_eventforge_bound_choreography_matches_live_source():
    body=function(at(TIP,'games/tbs/src/scene/altin.c'),'Altin_SarahKegareExchange')
    for d in ('east','west','north','south'):
        root=ROOT/'docs/round476-evidence'
        plan=json.loads((root/f'{d}-plan.json').read_text())
        assert plan['map']=='Field_Map075' and plan['scene']=='SceneId_Altin'
        generated=(root/f'{d}-event.c').read_text()
        original=generated[generated.index('  FieldCamera_MoveWithinMapBounds'):generated.index('  Event_End();')]
        text=re.sub(r'(  Event_ShowMessageAndWait\((ACTOR_WEYARD_SARAH_ALTIN)[^\n]+;\n)',r'  GameFlag_Set(FLAG_DARK_SARAH_SPEAKING);\n\1  GameFlag_Clear(FLAG_DARK_SARAH_SPEAKING);\n',original)
        text=re.sub(r'(  Event_ShowMessageAndWait\([^\n]+;\n)',r'\1  Portrait_CloseWindow(0);\n  Portrait_CloseWindow(1);\n',text)
        assert ''.join('  '+line+'\n' for line in text.splitlines()) in body
    assert body.rindex('MsgSarahKegareAltinSarahEnd')<body.index('GameFlag_Set(FLAG_SARAH_KEGARE_ALTIN_MET)')


def test_inherited_catalogue_reconciliation_exactly_two_rows():
    path='tools/dark_story/effective_catalogue.json'
    current=json.loads(at(TIP,path))
    base=json.loads(at(BASE,path))
    for key in ('13274','13277'):
        row=current['overrides'].pop(key)
        assert row['context'] in ('MsgObservatoryRelayOpen','MsgObservatoryRelayReady')
        assert f'msgctxt "{row["context"]}"\nmsgid "{key}"\nmsgstr "{row["effective"]}"' in at(BASE,PO)
    assert current==base
