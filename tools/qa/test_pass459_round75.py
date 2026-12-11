"""Preserve optional visitor separation, source contracts and exact text revisions."""
from round_anchor import anchored
import json,re,subprocess,sys
from test_pass295_continuity import ROOT
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab
sys.path.insert(0,str(ROOT/'tools/dark_story'))
from verify_effective_catalogue import parse_catalogue
BASE='ae46c9c503'
SCENE='games/tbs/src/scene/lalivero.c'
PO='games/tbs/text/en.po'

def old(p):return subprocess.check_output(['git','show',BASE+':'+p],cwd=ROOT,text=True)

@anchored('b534c358cf')  # round guard: checked at its own round
def test_visitor_position_not_in_any_fixed_approach_or_farewell_lane():
    s=(ROOT/SCENE).read_text()
    pat=r'SPRITE_MOONLIGHT_BURGUNDY, IF_FLAG_SET\(FLAG_MOONLIGHT_ATTACK_SEEN\), MOVEMENT_TYPE_STAND,\s*PIXELS\((\d+)\), 0, PIXELS\((\d+)\)'
    assert re.findall(pat,s)==[('376','184'),('376','184')]
    # No other scene code, trigger, actor ID, or availability condition changes.
    assert s.replace('PIXELS(376), 0, PIXELS(184), FACING_WEST, TALK_FACING_PARTY, 0 },','PIXELS(392), 0, PIXELS(296), FACING_WEST, TALK_FACING_PARTY, 0 },')==old(SCENE)
    x,z=376,184
    lanes=[(392,288),(392,296),(392,312),(392,328),(376,328),(376,344),(328,344),(328,328),(424,328),(280,312)]
    assert all(abs(x-a)>16 or abs(z-b)>16 for a,b in lanes)
    src=mapfab.Source.get('map_159@164')
    for px,pz in [(x,z),(352,184),(360,184)]:
        _,beh,shape=src.cell(0,px//16,pz//16)
        assert beh==0 and src.d['shapes'][shape]==[0,0,0,0]

def test_exact_dialogue_changes_are_registered_not_new_or_vanilla():
    original,_=parse_catalogue(old(PO))
    # The historical exact diff belongs to its own commit; later work may
    # legitimately revise unrelated messages without invalidating that proof.
    current,_=parse_catalogue(subprocess.check_output(['git','show','f402a2c349:'+PO],cwd=ROOT,text=True))
    live,_=parse_catalogue((ROOT/PO).read_text())
    ledger=json.loads((ROOT/'docs/ashfall-pass459-round75-dialogue.json').read_text())
    assert ledger['new_ids']==ledger['vanilla_replacements']==0
    rows=ledger['revisions'];assert len(rows)==8 and original.keys()==current.keys()
    assert {i for i in original if original[i]!=current[i]}=={int(r['id']) for r in rows}
    for r in rows:
        i=int(r['id']);assert original[i]==(r['context'],r['original']);assert current[i]==(r['context'],r['revised']);assert live[i]==current[i]
        assert all(len(line.replace('{end_wait}',''))<=27 for line in r['revised'].split(r'\n'))
