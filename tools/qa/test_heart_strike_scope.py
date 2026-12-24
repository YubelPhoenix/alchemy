"""R574: author permits strike size only; preserve all non-strike frames. R664 (author): the skirt moves in the idle, on frames 10-13."""
from pathlib import Path
import hashlib
from PIL import Image
ROOT = Path(__file__).resolve().parents[2]
SHEET = ROOT / 'games/tbs/src/graphics/monster/purple_beast.png'


def test_heart_strike_only():
    with Image.open(SHEET) as sheet:
        assert sheet.mode == 'P' and sheet.size == (64, 896)
        # 24 December: the author had the struck pose (8, 9) redone; every other frame is as it was
        with Image.open(ROOT / 'assets/heart/battle_first_struck.png') as first:
            old = first.crop((0, 0, 64, 256)).tobytes() + first.crop((0, 384, 64, 640)).tobytes()
            assert hashlib.sha256(old).hexdigest() == '2fdeb7595e185d6e81cee201ad75680f94c5694de70901d4ae46968c82f6f83d'
            for n in range(14):
                same = sheet.crop((0, n * 64, 64, n * 64 + 64)).tobytes() == first.crop((0, n * 64, 64, n * 64 + 64)).tobytes()
                assert same == (n not in (8, 9)), n
        assert hashlib.sha256(bytes(sheet.getpalette())).hexdigest() == '56365008e21ae788a5c9462fd31eb21c9841e96e756b3d94e8113155853de169'
        strike = sheet.crop((0, 256, 64, 320))
        assert strike.getbbox() == (7, 14, 58, 64)
        assert strike.tobytes() == sheet.crop((0, 320, 64, 384)).tobytes()


def test_the_skirt_moves_and_the_feet_do_not():
    with Image.open(SHEET) as sheet:
        cut = lambda n, top, bottom: sheet.crop((0, n * 64 + top, 64, n * 64 + bottom)).tobytes()
        for a, b in ((0, 10), (0, 12), (10, 12), (1, 11), (1, 13)):
            assert cut(a, 42, 51) != cut(b, 42, 51) and cut(a, 55, 64) == cut(b, 55, 64)
