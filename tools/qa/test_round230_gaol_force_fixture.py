"""Diagnostic-only equipment/ability fixture; no production source changes."""
import struct
import sys
from pathlib import Path
import pytest
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/runner'))
import gaol_force_fixture as f
import save_patch as sp


def make():
    buf=bytearray(2*sp.PAY)
    sp.flag_put(buf,0,1)
    buf[f.UNIT:f.UNIT+5]=b'Isaac'
    struct.pack_into('<H',buf,f.PSYNERGY,0x808c)
    data=bytearray(b'\xff'*(16*sp.SECTOR))
    for i,rec in enumerate((0,3)):
        start=i*sp.SECTOR
        half=buf[i*sp.PAY:(i+1)*sp.PAY]
        data[start:start+7]=b'CAMELOT'
        data[start+7]=rec
        struct.pack_into('<HH',data,start+8,sum(half[:sp.SUM_BYTES])&0xffff,1)
        data[start+sp.HDR:start+sp.SECTOR]=half
    return bytes(data)


def test_exact_payload_and_original_preserved():
    source=make(); before=sp.Sav(source).buffer(0)
    result=f.prepare(source); after=sp.Sav(result).buffer(0)
    expected=bytearray(before)
    struct.pack_into('<H',expected,f.INVENTORY,0x2c8)
    struct.pack_into('<H',expected,f.PSYNERGY+4,0x408e)
    assert after==expected and sp.Sav(source).buffer(0)==before
    assert f.prepare(source)==result


def test_reject_duplicate():
    with pytest.raises(ValueError,match='without Force'):
        f.prepare(f.prepare(make()))


def test_require_move():
    s=sp.Sav(make()); b=s.buffer(0)
    struct.pack_into('<H',b,f.PSYNERGY,0)
    s.store(0,b)
    with pytest.raises(ValueError,match='lacks Move'):
        f.prepare(s.d)
