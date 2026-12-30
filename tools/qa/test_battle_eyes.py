"""Aja's eyes in battle: red on our left, blue on our right, in every pose that shows her face; and nobody's far eye is the only one open."""
from pathlib import Path
from PIL import Image
SHEET = Path(__file__).resolve().parents[2] / 'games/tbs/src/graphics/monster/aja.png'
FACES = (0, 2, 3, 4, 6, 8, 12, 16, 18, 22, 26, 34, 35)


def test_her_right_eye_is_red_and_her_left_is_blue():
    im = Image.open(SHEET); rgb = im.convert('RGB')
    for k in FACES:
        red = [(x, y) for y in range(4, 26) for x in range(64) if (lambda c: c[0] > 170 and c[1] < 40 and c[2] < 70)(rgb.getpixel((x, k * 64 + y)))]
        blue = [(x, y) for y in range(4, 26) for x in range(64) if (lambda c: c[2] > 150 and c[0] < 70 and c[1] < 110)(rgb.getpixel((x, k * 64 + y)))]
        assert red, k
        assert k in (34, 35) or any(b[0] == r[0] + 2 and b[1] == r[1] for r in red for b in blue), (k, red, blue)
