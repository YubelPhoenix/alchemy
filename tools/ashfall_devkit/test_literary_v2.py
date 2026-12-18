import json
from pathlib import Path
import pytest
from literary import review as r

ROOT=r.ROOT

def test_catalogue_keeps_numeric_fragments():
    c=r.LiteraryCatalogue(ROOT)
    assert len(c.entries)>=13674
    assert c.resolve('MsgSaveDataCorrupted',1)=='#5'
    assert c.resolve('#8')=='#8' and 'cannot resume' in c.text('#8')
    assert c.resolve('#5')!=c.resolve('#8')
    assert len(c.by_id)==len(c.entries)

def test_reject_duplicate_and_unparsed_message():
    s='msgctxt "message"\nmsgid "00001"\nmsgstr "abc"\n'
    with pytest.raises(ValueError,match='duplicate'):r.full_entries(s+s)
    with pytest.raises(ValueError,match='incomplete'):r.full_entries('msgid "00002"\nmsgstr "x"\n')

def test_nested_branches_are_not_flattened():
    b=[{'say':'A','msg':'start'},{'ask':'A','msg':'q','yes':[{'ask':'A','msg':'q2','yes':[{'say':'A','msg':'yy'}],'no':[{'say':'A','msg':'yn'}]}],'no':[{'say':'A','msg':'n'}]},{'say':'A','msg':'end'}]
    result=r.event_paths(b)
    assert sorted([tuple(x['msg'] for x in seq) for _,seq in result])==sorted([('start','q','q2','yy','end'),('start','q','q2','yn','end'),('start','q','n','end')])
    with pytest.raises(ValueError,match='budget'):r.event_paths(b,limit=2)

def test_profile_identity_is_not_inferred():
    from types import SimpleNamespace
    d=SimpleNamespace(file='x.c',func='f',speaker='0')
    assert r.speaker_for(d,{}) is None
    d.speaker='ACTOR_HEART | SPEAKER_LEFT'
    assert r.speaker_for(d,{('x.c','f'):{'ACTOR_HEART':'heart'}})=='heart'
    assert r.speaker_for(d,{}) is None
    d.speaker='ACTOR_MIA';assert r.speaker_for(d,{})=='mia'

def test_gate_reopens_changed_evidence_and_scope(tmp_path):
    p=tmp_path/'input';p.write_text('a')
    f=r.finding('speech','candidate','m',{'text':'I cannot'},'review')
    report=dict(errors=[],inputs={'input':r.filehash(p)},findings=[f],scope={'scene_names':['a.c']},eventforge=[])
    assert r.gate(report,[],tmp_path)['status']=='static_gate_pass'
    decision=dict(id=f['id'],fingerprint=f['fingerprint'],disposition='intentional',reason='emphasis')
    assert r.gate(report,[decision],tmp_path)['remaining_review']==0
    change=r.finding('speech','candidate','m',{'text':'I cannot leave'},'review')
    altered={**report,'findings':[change]}
    assert r.gate(altered,[decision],tmp_path)['status']=='failed'
    assert r.gate(altered,[],tmp_path,baseline=report)['new_or_changed_candidates']==[change['id']]
    assert r.gate({**report,'scope':{'scene_names':['b.c']}},[],tmp_path,baseline=report)['status']=='failed'
    p.write_text('b');assert r.gate(report,[],tmp_path)['status']=='failed'

def test_real_eventforge_and_source_scope():
    p=ROOT/'tools/ashfall_devkit/scene/plans/round371-sarah-empyror-east.json'
    report=r.audit(ROOT,['tolbi.c'],[p])
    assert report['errors']==[] and report['scope']['catalogue']==len(r.LiteraryCatalogue(ROOT).entries)
    assert report['scope']['scene_names']==['tolbi.c']
    assert report['eventforge'][0]['status']=='static_pass'
    assert all(l['matching_display_sites'] for l in report['eventforge'][0]['paths'][0]['dialogue'])
    assert report['literary_acceptance']=='not_evaluated'
    assert r.gate(report,[],ROOT)['status']=='static_gate_pass'

def test_source_bound_speech_retains_errors_and_unmapped_denominator():
    a=r.finding('speech','candidate','a',dict(scope='source_display',locations=[{'scene':'kalay.c'}]),'review')
    b=r.finding('speech','candidate','b',dict(scope='unmapped_dialogue_range',locations=[]),'review')
    report=dict(status='failed',errors=['stale review binding'],scope={'scene_names':['kalay.c']},
                native_status='unverified',source_commit='fixture',findings=[a,b])
    selected=r.source_bound_speech(report)
    assert selected['findings']==[a] and selected['selection']['excluded_unmapped']==1
    assert selected['status']=='failed' and selected['errors']==report['errors']
    assert selected['literary_acceptance']=='not_evaluated'
    with pytest.raises(ValueError):r.source_bound_speech({**report,'scope':{}})

def test_real_scoped_speech_counts_are_source_bound():
    report=r.audit(ROOT,['kalay.c'])
    selection=r.source_bound_speech(report)
    assert selection['selection']['selected']>0
    assert selection['selection']['excluded_unmapped']>0
    assert report['scope']['mapped_messages'] < len(r.LiteraryCatalogue(ROOT).entries)
    assert all(f['evidence']['locations'] and all(l['scene']=='kalay.c' for l in f['evidence']['locations']) for f in selection['findings'])
    assert selection['selection']['total_candidates']==selection['selection']['selected']+selection['selection']['excluded_unmapped']
    cat=r.LiteraryCatalogue(ROOT)
    model=r.SceneModel(ROOT,files=[ROOT/'games/tbs/src/scene/kalay.c'],mixed_predicates=True)
    contexts={cat.resolve(d.symbol,d.offset) for d,reach,_ in model.displays() if reach}
    contexts.discard(None)
    assert report['scope']['mapped_messages']==len(contexts)
    assert report['scope']['mapped_messages']+report['scope']['unmapped_messages']==report['scope']['catalogue']
    assert all(set(f['evidence']['contexts'])<=contexts for f in report['findings'] if f['module']=='repetition')
