"""Signed native tiers and conservative fringe evidence; no game changes."""
import pytest
import assetforge as af
import mapfab as mf


def test_negative_tier_grove():
    r=af.projected_footprint('map_119',[32,20,5,4]); tier=r['tiers'][0]
    assert tier['elevation']==-4 and tier['shift']==-2 and tier['matched']==20
    assert [1,3] in tier['solid'] and [3,3] in tier['solid']
    assert [2,4] in tier['fringe_solid']
    assert r['status']=='review-required'
    assert r==af.projected_footprint('map_119',[32,20,5,4])


def test_explicit_tier_and_no_wrap():
    r=af.projected_footprint('map_119',[0,0,2,2],-4)
    assert len(r['tiers'])==1 and len(r['tiers'][0]['ambiguous'])==4
    assert r['tiers'][0]['matched']==0
    with pytest.raises(mf.FabError,match='invalid source tier'):
        af.projected_footprint('map_119',[32,20,5,4],-3)
    with pytest.raises(mf.FabError,match='outside source'):
        af.projected_footprint('map_119',[-1,20,5,4])
