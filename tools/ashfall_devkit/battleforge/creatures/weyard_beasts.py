"""One creature for each of the older dungeons, with every pose of the Lost Age's own, repainted: the night orb (Nythera's works), the grave sprite (the Ossuary), the rust
beetle (the Gaol), the cistern drake (the Aqueduct), the lantern mole (the Survey Cavern), the dust scorpion and the sundial hawk (the Observatory), the rite keeper and the
sanctum fiend (the Forbidden Sanctum and the Rift's last rooms). Run with `write` to save the sheets; the picture goes to /tmp/play/y.png."""
import sys; sys.path.insert(0, __import__('os').path.dirname(__file__)); from palettes import *
from drains import M, frames
from namaris_beasts import clear
from drains import room


def small(a):
    """The same for the small ones: a column less at the edge that is run into."""
    if (a[:, 0] > 0).sum() >= 4: a = room(a.T, 7).T
    if (a[:, -1] > 0).sum() >= 4: a = room(a[:, ::-1].T, 7).T[:, ::-1]
    return a


VV.R.update(night=[(16, 8, 40), (48, 24, 96), (96, 56, 160), (176, 136, 232)], pale=[(72, 72, 112), (144, 144, 184), (208, 216, 232), (248, 248, 248)], silver=[(48, 56, 72), (104, 112, 136), (168, 176, 200), (240, 240, 248)],
            shroud=[(24, 24, 48), (56, 64, 96), (104, 112, 152), (168, 176, 208)], rust=[(40, 16, 8), (104, 48, 24), (168, 88, 40), (224, 152, 88)], steel=[(24, 24, 32), (64, 64, 80), (112, 112, 128), (184, 184, 192)],
            coal=[(96, 16, 8), (208, 56, 8), (248, 136, 24), (248, 224, 120)], weed=[(16, 40, 32), (40, 96, 72), (96, 160, 104), (184, 224, 152)], scum=[(48, 40, 16), (104, 96, 40), (168, 160, 80), (224, 216, 144)],
            fur=[(32, 24, 24), (80, 64, 56), (136, 112, 96), (200, 176, 152)], glow=[(24, 72, 88), (40, 160, 176), (136, 232, 224), (240, 248, 240)], sand=[(72, 48, 24), (144, 104, 56), (208, 168, 104), (248, 232, 176)],
            teal2=[(8, 48, 56), (24, 104, 112), (72, 176, 168), (176, 240, 224)], bronze=[(56, 24, 16), (128, 64, 24), (200, 120, 48), (248, 208, 136)], indigo=[(16, 16, 56), (40, 48, 120), (88, 104, 184), (168, 184, 240)],
            bone3=[(56, 48, 48), (136, 120, 104), (208, 192, 168), (248, 240, 224)], blood=[(48, 0, 16), (120, 16, 32), (192, 48, 56), (240, 136, 128)], pitch=[(8, 8, 16), (40, 32, 48), (80, 64, 88), (144, 128, 152)], violet3=[(32, 8, 56), (80, 24, 120), (144, 72, 184), (216, 160, 240)])
def orb(x, y, h, s, v, l):
    if 130 <= h < 180 and s > 60: return ('night', l * .95) if l < 190 else ('pale', l)
    return 'silver', l * 1.05
def sprite(x, y, h, s, v, l):
    if (h < 26 or h > 230) and s > 130: return 'shroud', l * 1.1                 # the dress
    if 60 <= h < 140 and s > 50: return 'pale', l * .98                          # hair
    if h < 40 and s > 30: return 'pale', l * .8                                  # skin
    if 140 <= h < 200 and s > 60: return 'night', l
def beetle(x, y, h, s, v, l):
    if (h < 10 or h > 240) and s > 130: return 'coal', l * 1.05                  # eyes and fists
    if 30 <= h < 50 and v > 200: return 'pale', l
    if h < 30 and s > 80: return 'steel', l
    return 'rust', l * 1.02
def drake(x, y, h, s, v, l):
    if (h < 28 or h > 230) and s > 70: return 'scum', l * 1.0                    # wings and belly
    if 28 <= h < 60 and s > 70: return 'scum', l * 1.1
    return 'weed', l * .98
def mole(x, y, h, s, v, l):
    if 26 <= h < 50 and s > 120 and v > 130: return 'glow', l * 1.15             # the lamp on its tail
    if (h < 14 or h > 220) and s > 110: return 'coal', l * .95                   # claws and eyes
    return 'fur', l * .95
def dust(x, y, h, s, v, l):
    if 110 <= h < 215 and s > 60: return 'teal2', l * 1.2
    if h > 205 or (h < 12 and s < 150): return 'sand', l * 1.05
    return 'bronze', l * 1.05
def hawk(x, y, h, s, v, l):
    if (h < 22 or h > 235) and s > 60: return 'indigo', l * 1.1                  # the tail
    if 60 <= h < 190 and s > 60: return 'glow', l
    if 22 <= h < 60 and s > 70: return 'bronze', l * .98
def keeper(x, y, h, s, v, l):
    if 40 <= h < 110 and s > 70: return 'blood', l * 1.1                         # the front of it
    if s < 60 and v > 150: return None                                           # its knives
    if 130 <= h < 200 and s > 50: return 'pitch', l * 1.1
    return 'bone3', l * 1.12
def fiend(x, y, h, s, v, l):
    if 18 <= h < 50 and s > 80 and v > 130: return 'coal', l
    if 140 <= h < 200 and s > 80: return 'violet3', l * .95                      # wings
    return 'pitch', l * 1.02
BEASTS = (('blue_orb', orb, 'night_orb'), ('sword_imp', sprite, 'grave_sprite'), ('red_beetle', beetle, 'rust_beetle'), ('sea_dragon', drake, 'cistern_drake'), ('toad', mole, 'lantern_mole'),
          ('pink_worm', dust, 'dust_scorpion'), ('golden_bird', hawk, 'sundial_hawk'), ('mini_knight', keeper, 'rite_keeper'), ('demon_warrior', fiend, 'sanctum_fiend'))
if __name__ == '__main__':
    o = Image.new('RGB', (12 * 130, 9 * 130), (92, 92, 128))
    for r, (n, f, out) in enumerate(BEASTS):
        w, F = frames(n); G = [clear(recol(a, f)) if w == 64 else small(recol(a, f)) for a in F]
        for k, a in enumerate(G[:12]):
            q = np.array([VV.pal[i] if i < 224 else (0, 0, 0) for i in range(256)], np.uint8)[a]; o.paste(Image.fromarray(q).resize((128, 128), 0), (k * 130, r * 130), Image.fromarray(((a > 0) * 255).astype('uint8')).resize((128, 128), 0))
        if sys.argv[1:] == ['write']:
            im = Image.fromarray(np.vstack(G), 'P'); im.putpalette(Image.open(M + n + '.png').getpalette()); im.save(f'games/tbs/src/graphics/monster/{out}.png')
    o.save('/tmp/play/y.png')
