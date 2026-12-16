import pytest
from atmosphere.vegetation import bend

@pytest.mark.parametrize('amount',range(-2,3))
def test_bend(amount):
    p=[0]*2304
    for y in range(48):p[y*48+24]=4
    q=bend(p,amount)
    assert sum(bool(x) for x in q)==48
    assert q[24+amount]==4
    assert q[47*48+24]==4
    assert all(v in (0,4) for v in q)
    if not amount: assert p==q

def test_invalid():
    with pytest.raises(ValueError):bend([0]*2304,3)
