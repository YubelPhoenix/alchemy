"""Townforge recipes can explicitly request reviewed, lossless tile-level packing."""
import json
from pathlib import Path
import pytest
import townforge as tf
import mapfab as mf
ROOT=Path(tf.__file__).resolve().parents[3]
E=ROOT/'docs/round322-evidence'

def town():
    return json.loads((E/'Town-Input.json').read_text())

def test_curated_town_replays_exact_palette_contract():
    t=town(); spec=tf.Plan(t).build().exterior_spec()
    assert spec==json.loads((E/'Architecture-Spec.json').read_text())
    assert spec['palette_strategy']=='tile_exact'
    b=mf.Builder(spec); b.build()
    assert b.resource_budget['status']=='passed'
    assert b.resource_budget['actual']['max_channel_error']==0
    assert mf.reachability(b)['status']=='passed'
    assert not b.terrain_reviews['grass']['flags']
    assert len(b.terrain_reviews['grass']['blocks'])==10

@pytest.mark.parametrize('bad',['legacy',True,''])
def test_reject_unknown_town_strategy(bad):
    t=town(); t['palette_strategy']=bad
    with pytest.raises(mf.FabError,match='palette_strategy requires'):
        tf.Plan(t).build().exterior_spec()

def test_strategy_requires_explicit_zero_error_budget():
    t=town(); t['resource_budget']['max_channel_error']=1
    with pytest.raises(mf.FabError,match='palette_strategy requires'):
        tf.Plan(t).build().exterior_spec()

def test_organic_avoids_previously_repeated_neighbor():
    t=town(); t.pop('avoid_adjacent_repeats')
    old=tf.Plan(t).build().exterior_spec(); new=tf.Plan(town()).build().exterior_spec()
    def adjacent(s):
        b=mf.Builder(s); b.build()
        rows=[p for p in b.m.placements if 'building' in b.lib.prefabs[p['prefab']]['tags']]
        return [(a,c) for i,a in enumerate(rows) for c in rows[i+1:]
                if a['prefab']==c['prefab'] and a['y']==c['y'] and abs(a['x']-c['x'])<=a['w']+2]
    assert adjacent(old) and not adjacent(new)
    assert new['generator']['avoid_adjacent_repeats'] is True

def test_repeat_policy_requires_boolean():
    t=town();t['avoid_adjacent_repeats']=1
    with pytest.raises(mf.FabError,match='must be boolean'):tf.Plan(t).build()
