import hashlib
import pytest
from naval_terrain import ROOT, Terrain
from naval_extended_world import ExtendedTerrain
from stock_terrain_fixture import stock_root, STOCK_TABLE, STOCK_SHA256

def test_pinned_input_and_live_table_remain_distinct():
    live = ROOT / STOCK_TABLE
    before = live.read_bytes()
    stock = stock_root()
    assert hashlib.sha256((stock / STOCK_TABLE).read_bytes()).hexdigest() == STOCK_SHA256
    assert len(Terrain(stock).blocks) == 320
    rows = len(before.splitlines())
    if rows == 656:
        with pytest.raises(ValueError, match='unexpected block table dimensions'):
            Terrain(ROOT)
        assert len(ExtendedTerrain(ROOT, block_rows=656).blocks) == 656
    else:
        assert rows == 320
        assert len(Terrain(ROOT).blocks) == 320
    assert live.read_bytes() == before
