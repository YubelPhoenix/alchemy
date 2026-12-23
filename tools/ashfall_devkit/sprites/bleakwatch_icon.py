"""Bleakwatch on Nereth's map: crusted roofs and two lamps behind a wall of salt, drawn by hand in the world map icons' own colours (spr_267)."""
import argparse
from pathlib import Path
from PIL import Image
S = Path(__file__).resolve().parents[3]/'games/tbs/src/graphics/sprite'
KEY = {'#': (24, 20, 40), 'a': (80, 72, 112), 'b': (120, 112, 152), 'c': (160, 152, 192), 'd': (200, 196, 224), 'e': (240, 240, 248), 'w': (72, 48, 40), 'v': (112, 80, 56), 'y': (248, 224, 64), 'o': (248, 144, 24), 'g': (40, 48, 48)}
ART = """
................................
................................
................................
............##..................
...........#ed#.................
..........#eddc#.........##.....
.........#edddcb#.......#ed#....
....##..#eddddccb#.....#eddc#...
...#ed##edddddcccb#...#edddcb#..
..#eddc#dddddccccbb#.#eddddccb#.
.#edddcb#dddcccccbba#edddddcccb#
#eddddccb#ccc#wwwwwww#dddddcccba
#ddddcccba#ww#wvyyvwv#wwwwwwww#.
.#wwwwwww#wvw#wvoyvwv#wvwyywvw#.
.#wvyyvww#wvw#wvwwvwv#wvwoywvw#.
.#wvoyvww#www#wwwwwww#wwwwwwww#.
.#wwwwwww#dccddcdddccddcdddcdc#.
..#dddccddcddddccddddddccddddc..
.#edeeddeeeddeeeedddeeeeddeeed#.
#eeddeeeedddeeeddeeeedddeeeeddc#
#ddccdddccddddccdddccddddccddcb#
#ccbbcccbbccccbbcccbbccccbbccba#
#bbabbbabbbbabbbbabbbbabbbbabba#
#cbbaccbbabccbbaccbbabccbbaccba#
#bbaabbbaabbbaabbbaabbbaabbbaaa#
.#baaabbaaabbaaabbaaabbaaabbaa#.
..##aa##aaa##aaa##aaa##aaa###...
....##..###..###..###..###......
................................
................................
................................
................................
""".strip('\n').split('\n')
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--png'); ap.add_argument('--write', type=int); a = ap.parse_args()
    assert len(ART) == 32 and all(len(r) == 32 for r in ART), [(i, len(r)) for i, r in enumerate(ART) if len(r) != 32]
    donor = Image.open(S/'spr_267.png'); pal = donor.getpalette()[:672]
    near = lambda c: min(range(1, 224), key=lambda i: sum((p-q)**2 for p, q in zip(pal[3*i:3*i+3], c)))
    IX = {k: near(v) for k, v in KEY.items()}; IX['.'] = 0
    im = Image.new('P', (32, 32)); im.putpalette(donor.getpalette()); im.putdata([IX[c] for r in ART for c in r])
    if a.png: im.save(a.png, transparency=0)
    if a.write: im.save(S/f'spr_{a.write:03d}.png', transparency=0); (S/f'spr_{a.write:03d}.tsv').write_bytes((S/'spr_267.tsv').read_bytes())
