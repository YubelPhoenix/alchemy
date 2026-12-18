"""R574: author permits strike size only; preserve all non-strike frames."""
from pathlib import Path
import hashlib
from PIL import Image
ROOT = Path(__file__).resolve().parents[2]
SHEET = ROOT / 'games/tbs/src/graphics/monster/purple_beast.png'


def test_heart_strike_only():
    with Image.open(SHEET) as sheet:
        assert sheet.mode == 'P' and sheet.size == (64, 768)
        other = sheet.crop((0, 0, 64, 256)).tobytes() + sheet.crop((0, 384, 64, 768)).tobytes()
        assert hashlib.sha256(other).hexdigest() == 'c8492038f5c1de0216e8943493b282c1f8c6794776e3075a76a5d5951ad5a0c1'
        assert hashlib.sha256(bytes(sheet.getpalette())).hexdigest() == '56365008e21ae788a5c9462fd31eb21c9841e96e756b3d94e8113155853de169'
        strike = sheet.crop((0, 256, 64, 320))
        assert strike.getbbox() == (7, 14, 58, 64)
        assert strike.tobytes() == sheet.crop((0, 320, 64, 384)).tobytes()
