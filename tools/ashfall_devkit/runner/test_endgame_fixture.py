"""Pure host guards for the diagnostic late-game party builder."""
import random
import struct
import pytest
from endgame_fixture import growth, derived_stats, generate


def test_growth_deterministic_and_no_level_change():
    curve = (20, 120, 220, 320, 420, 520)
    assert growth(curve, 21, 21, random.Random(457)) == 0
    assert growth(curve, 21, 40, random.Random(457)) == 95


def test_derived_stats_neutral_equipment_and_djinn():
    item = bytearray(44)
    struct.pack_into('<h', item, 8, 30)
    struct.pack_into('<b', item, 10, 10)
    struct.pack_into('<Bb', item, 24, 1, 5)
    djinn = bytearray(12)
    struct.pack_into('<6b', djinn, 4, 10, 5, 2, 3, 1, 0)
    cls = bytearray(84)
    cls[8:14] = bytes([12, 10, 11, 10, 10, 10])
    stats, elements, bonus = derived_stats([100, 50, 40, 30, 20, 3], [(80, 90)] * 4, [item], [djinn], cls, True)
    assert stats == [138, 55, 79, 43, 21, 3, 0, 4, 1]
    assert elements == [[80, 90]] * 4
    assert bonus == [0, 0]


def test_curse_and_unsupported_effect_rejected():
    item = bytearray(44)
    item[3] = 1
    with pytest.raises(ValueError, match='cursed'):
        derived_stats([1]*6, [(0,0)]*4, [item], [], bytes(84), False)
    item[3] = 0
    item[24] = 99
    with pytest.raises(ValueError, match='unsupported equipment effect'):
        derived_stats([1]*6, [(0,0)]*4, [item], [], bytes(84), False)


def test_bad_fixture_inputs_fail_closed():
    with pytest.raises(ValueError, match='diagnostic range'):
        generate(b'', {}, b'', level=99)
    with pytest.raises(ValueError, match='64 KiB'):
        generate(b'', {}, b'')


def test_vault_profile_requires_early_level_and_one_venus_djinni():
    for level, djinn in ((4, 1), (8, 1), (7, 2)):
        with pytest.raises(ValueError, match='diagnostic range'):
            generate(b'', {}, b'', level=level, djinn=djinn, vault=True)
    with pytest.raises(ValueError, match='64 KiB'):
        generate(b'', {}, b'', level=7, djinn=1, vault=True)
