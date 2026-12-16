"""Pure host regression of approach coverage and evidence classification."""
import sys
from pathlib import Path
from types import SimpleNamespace
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import ashcol


def test_all_approaches_and_unplanned():
    m=SimpleNamespace(in_bounds=lambda x,y: 0<=x<5 and 0<=y<5, cell=lambda x,y:(x,y), kind=lambda p:'walkable' if p!=(2,2) else 'blocked')
    findings=[dict(gx=2,gz=2,kind='H1',cls='probable'),dict(gx=9,gz=9,kind='H6',cls='heuristic')]
    probes,missing=ashcol.approach_plan(m,findings,True)
    assert len(probes)==8 and len({p['name'] for p in probes})==8
    assert {p['dir'] for p in probes}=={'N','S','E','W','NE','NW','SE','SW'}
    assert missing[0]['cell']==[9,9]


def fixture():
    ident={'mode':'diagnostic','rom_sha256':'test'}
    p={'probes':[dict(name='e',target=[2,2],dir='E',expect='observe',**{'from':[1,2]}),dict(name='n',target=[2,2],dir='N',expect='observe',**{'from':[2,3]})], 'unplanned':[dict(cell=[9,9],reason='no anchor')]}
    r={'identity':ident,'probes':{'e':dict(cell=[1,2],dir='E',expect='observe',status='observed',enters=True,model_agrees=False)}}
    return p,r,ident


def test_native_partial_coverage_never_clears_candidate():
    p,r,i=fixture(); result=ashcol.reconcile_approaches(p,r,i)['results']
    assert result[0]['coverage']=='partial' and result[0]['observation']=='entered'
    assert result[0]['model_disagreement'] and result[0]['disposition']=='review-required'
    assert result[1]['coverage']=='none'
    r['probes']['n']=dict(cell=[2,3],dir='N',expect='observe',status='observed',enters=False,model_agrees=True)
    result=ashcol.reconcile_approaches(p,r,i)['results'][0]
    assert result['coverage']=='complete' and result['observation']=='mixed'


def test_reject_stale_report_and_mismatched_metadata():
    p,r,i=fixture()
    with pytest.raises(ValueError): ashcol.reconcile_approaches(p,r,dict(i,rom_sha256='different'))
    r['probes']['e']['dir']='W'
    with pytest.raises(ValueError): ashcol.reconcile_approaches(p,r,i)
