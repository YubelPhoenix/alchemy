import pytest
from native_build_receipt import header_checks


def fixture():
    rom=bytearray(8*1024**2); elf=bytearray(52)
    rom[0xac:0xb0]=b'AGSE'; rom[0xb2]=0x96
    rom[0xbd]=(-sum(rom[0xa0:0xbd])-0x19)&255
    elf[:6]=b'\x7fELF\x01\x01'; elf[16]=2; elf[18]=40
    return rom,elf


def test_english_arm_header():
    header_checks(*fixture())


@pytest.mark.parametrize('which,offset,value', [('rom',0xac,0),('rom',0xbd,0),('elf',18,3),('elf',16,1),('elf',5,2)])
def test_invalid_artifact(which,offset,value):
    rom,elf=fixture(); (rom if which=='rom' else elf)[offset]=value
    with pytest.raises(ValueError): header_checks(rom,elf)
