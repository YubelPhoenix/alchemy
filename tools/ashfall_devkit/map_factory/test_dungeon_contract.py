import json
import random
from pathlib import Path
import pytest
import dunforge
import mapfab

HERE=Path(__file__).resolve().parent

def test_multi_floor_flags_independent():
    d=dunforge.Dungeon.__new__(dunforge.Dungeon)
    d.puzzle={0:{},1:{},2:{}}
    assert [d.gate_flag(k) for k in d.puzzle]==['gate_open','gate2_open','gate3_open']


def test_strict_room_count_rejects_impossible_request():
    with pytest.raises(mapfab.FabError,match='requested'):
        dunforge.Floor(dict(rooms=50,strict_layout=True),0,random.Random(1),48,48)


def test_invalid_loops_rejected():
    with pytest.raises(mapfab.FabError,match='loops'):
        dunforge.Floor(dict(rooms=3,loops=-1),0,random.Random(1),48,48)


def test_pillar_search_does_not_teleport_after_cast():
    # Synthetic gate changes split the caster from the entrance at activation.
    # A solver that restarts at entry would report a valid way down.
    entry, exit_cell, start, target = (0,0),(0,1),(2,0),(3,0)
    def region(opened, origin, pillar):
        if not opened:
            return frozenset([entry,(1,0)])
        if origin==entry:
            return frozenset([entry,exit_cell])
        return frozenset([origin])
    r=dunforge.search_pillar(start,target,entry,exit_cell,{start,target},region,lambda *a:True)
    assert r['pushes'] is None
    assert r['softlock_positions']==1
