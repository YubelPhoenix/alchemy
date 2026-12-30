"""The rare monsters (the author, 30 December 2026: "Each area has one tough named monster that seldom shows up. It has its own moves and drops something you can't get anywhere else"): twelve of the Lost Age's own that nothing
else in this game uses, each with every pose it has there, only drawn in where a pose touched its frame. Run with `write` to save the sheets; the picture goes to /tmp/play/y.png."""
import sys; sys.path.insert(0, __import__('os').path.dirname(__file__)); from palettes import *
from drains import M, frames
from namaris_beasts import clear
RARES = (('ostrich', 'longlegs'), ('man_eater', 'old_briar'), ('green_ogre', 'grumm'), ('mummy', 'linen_jack'), ('skull_mage', 'marrow'), ('pink_ogre', 'brand'), ('green_mage', 'verdigris'), ('red_beast', 'kingsmane'), ('club_troll', 'hobnail'),
         ('blue_devil', 'deepwing'), ('beast_lord', 'burrtail'), ('gold_dragon', 'old_gold'))
if __name__ == '__main__':
    o = Image.new('RGB', (12 * 130, len(RARES) * 130), (92, 92, 128))
    for r, (n, out) in enumerate(RARES):
        w, F = frames(n); G = [clear(a) for a in F]
        for k, a in enumerate(G[:12]):
            q = np.array([VV.pal[i] if i < 224 else (0, 0, 0) for i in range(256)], np.uint8)[a]; o.paste(Image.fromarray(q).resize((128, 128), 0), (k * 130, r * 130), Image.fromarray(((a > 0) * 255).astype('uint8')).resize((128, 128), 0))
        if sys.argv[1:] == ['write']:
            im = Image.fromarray(np.vstack(G), 'P'); im.putpalette(Image.open(M + n + '.png').getpalette()); im.save(f'games/tbs/src/graphics/monster/rare_{out}.png')
    o.save('/tmp/play/y.png')
