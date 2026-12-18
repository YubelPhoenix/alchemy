import struct
from pathlib import Path

from flight_continuity import camera_signature, candidates, fade_amount, groups, match, projection, review

ASSETS = Path(__file__).resolve().parents[3] / 'games/tbs/src/graphics/another_vale_film'


def row(frame, expected, actual, **extra):
    return dict(frame=frame+100, shot_frame=frame, expected=expected, actual=actual,
                missing=sorted(set(expected)-set(actual)), unknown=[], **extra)


def test_equal_total_cannot_hide_a_missing_identity():
    result = review([row(0, [0, 1], [0, 1]), row(1, [0, 1], [0, 2])], 2)
    assert result['status'] == 'review'
    assert result['failures'][0]['missing'] == [1]


def test_missing_or_repeated_frames_never_pass():
    assert review([row(0, [0], [0]), row(2, [0], [0])], 3)['status'] == 'unresolved'
    assert review([row(0, [0], [0]), row(0, [0], [0])], 1)['status'] == 'unresolved'
    assert review([row(0, [0], [0])], 1, [{'frame': 100}])['status'] == 'unresolved'


def test_only_confirmed_full_fade_exempts_missing_geometry():
    assert review([row(0, [0], [], fully_faded=True)], 1)['status'] == 'continuous'
    assert review([row(0, [0], [], fully_faded=False)], 1)['status'] == 'review'


def test_duplicate_and_ambiguous_identity_rejected():
    assert review([row(0, [0, 1], [0, 0, 1])], 1)['status'] == 'review'
    r = row(0, [0], [0]); r['unknown'] = [[0, 1]]
    assert review([r], 1)['status'] == 'review'


def test_camera_path_and_hardware_identity():
    path = list(struct.iter_unpack('<6i', (ASSETS/'camA.gfx').read_bytes()))
    items = list(struct.iter_unpack('<4h', (ASSETS/'items.gfx').read_bytes()))
    assert len(set(map(camera_signature, path))) == len(path) == 540
    p = projection(path[0], items[0], 0)
    option = next(iter(candidates(p)))
    oam = [[0x200, 0, 0, 0] for _ in range(128)]
    for i, (a0, a1, tile, pa, pd) in enumerate(option):
        oam[i][:3] = [a0, a1, tile]
    oam[0][3], oam[3][3] = pa & 65535, pd & 65535
    raw = b''.join(struct.pack('<4H', *v) for v in oam)
    assert groups(raw) == [option]
    result = match(path[0], items, 0, raw)
    assert result['actual'] == [0] and result['missing'] == [1, 2, 3, 4, 5]


def test_native_fade_quantization_cannot_waive_midshot_blank():
    assert [fade_amount(i, 540, False) for i in (0, 1, 2, 200, 538, 539)] == [32, 32, 31, 0, 31, 32]
    assert fade_amount(172, 600, True) == 0
    r = row(0, [0], [0], unexpected_blank=True)
    assert review([r], 1)['status'] == 'review'
