#!/usr/bin/env python3
"""More battle pictures (the author, 30 December 2026: "we do need more backgrounds for battles"; "they have to match nereth. so modification will be needed. and they have to make sense for placement").
Each is one of The Lost Age's own that the first game never had, chosen by what the room looks like when it is walked through. In Nereth: no sun, no daylight blue, the violet cloud and
its one pale moon wherever the sky is seen.   more_backdrops.py [FOLDER to draw them in instead]"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
from nereth_backdrop import MOON, TLA, OUT, moon, store
art = lambda n: np.asarray(Image.open(TLA/f'{n}.png').convert('RGB')).astype(float)[:120, :256]
rows, cols = np.mgrid[:120, :256]
grey = lambda a: (a*(.3, .59, .11)).sum(-1, keepdims=True)
done = lambda a: Image.fromarray(np.clip(a, 0, 255).astype('uint8'))
tint = lambda a, keep, by, plus=(0, 0, 0): (a*keep+grey(a)*(1-keep))*by+plus            # `keep` of its own colour, then by moonlight or lamplight
def night(centre):
    """Nereth's sky, with the moon at `centre`."""
    out = art('dusk_clouds')*(.54, .43, .74)+(0, 0, 8); face = moon(); away = np.hypot(cols+.5-centre[0], rows+.5-centre[1]); r = MOON/2-.5
    out += np.clip(1-(away-MOON/2)/34, 0, 1)[..., None]**2*(52, 34, 62)
    for y, x in zip(*np.where(away < r+.5)):
        c = min(1, r+.5-away[y, x])*.88; out[y, x] = face[y-centre[1]+MOON//2, x-centre[0]+MOON//2]*c+out[y, x]*(1-c)
    return out
def above(a, like, down):
    """What is sky: every dot like it that hangs together with the picture's top edge, down to row `down`."""
    ok = like(a[..., 0], a[..., 1], a[..., 2]) & (rows < down); seen = np.zeros(ok.shape, bool); todo = [(0, x) for x in range(256) if ok[0, x]]
    while todo:
        y, x = todo.pop()
        if 0 <= y < 120 and 0 <= x < 256 and ok[y, x] and not seen[y, x]: seen[y, x] = True; todo += [(y+1, x), (y-1, x), (y, x+1), (y, x-1), (y+1, x+1), (y+1, x-1)]
    return seen
day = lambda r, g, b: (b > r+6) & (b > 110) | (np.minimum(np.minimum(r, g), b) > 186)
def under(a, sky, down, like=day):
    m = above(a, like, down); near = sum(np.roll(m, s, (0, 1)) for s in ((1, 0), (-1, 0), (0, 1), (0, -1))) > 0; pale = near & ~m & (a.mean(2) > 150) & (rows < down); m |= pale; return m, sky
def cathedral(): return done(tint(art('angel_hall'), .72, (.62, .56, .70), (4, 0, 8)))
def foundry():
    a = art('lava_temple'); hot = (a[..., 0] > 205) & (a[..., 1] > 88) & (a[..., 2] < 120) & (rows > 22); out = tint(a, .30, (.50, .43, .42), (6, 3, 4))
    glow = np.clip(1-np.hypot((cols-128)/150, (rows-92)/64), 0, 1)[..., None]; out += glow*grey(a)*(.34, .15, .02); out[hot] = (a*(1, .92, .8))[hot]; return done(out)
def canyon():
    a = art('red_mesa'); m, s = under(a, night((74, 30)), 62); far = np.clip((58-rows)/26, 0, 1)[..., None]; out = tint(a, .12, (.60, .55, .86), (2, 0, 14)); out = out*(1-far*.45)+np.array((52, 36, 86))*far*.45; out[m] = s[m]; return done(out)
def forest():
    a = art('dense_forest'); g = grey(a); leaf = (a[..., 1] > a[..., 0]+8)[..., None]; bright = np.clip((g-120)/90, 0, 1)
    out = np.where(leaf, g*(.62, .34, .80)+(6, 0, 18), g*(.44, .36, .54)+(4, 0, 12)); out = out*(1-bright*.25); return done(out)
def grotto():
    a = art('imil_fuchin_falls'); r, b = a[..., 0], a[..., 2]; water = (b > r+70) & (rows > 56); w = grey(a); lit = (np.clip((r-150)/90, 0, 1)*np.clip((56-rows)/8, 0, 1))[..., None]          # the picture's torches are the cave's pale crystal
    out = np.where(rows[..., None] < 56, w, np.minimum(w, 150+(w-150)*.2)); out = out*(.50, .43, .80)+(4, 0, 16)+lit*w*(.30, .30, .22); out[water] = (w*(.62, .44, 1.0)+(8, 0, 24))[water]; return done(out)
def namaris():
    a = art('misty_hills'); line = np.interp(cols[0], (0, 10, 24, 26, 40, 50, 55, 75, 87, 92, 105, 112, 118, 120, 128, 147, 165, 180, 190, 200, 212, 222, 225, 238, 250, 255), (33, 36, 33, 22, 16, 10, 4, 2, 4, 14, 24, 36, 30, 24, 19, 17, 17, 22, 26, 30, 34, 36, 38, 30, 26, 28))
    m = (rows < line-1) | (rows < line+4) & (a[..., 2] > a[..., 1]-6) & (a.min(2) > 160); far = np.clip((56-rows)/40, 0, 1)[..., None]*(cols < 112)[..., None]
    out = tint(a, .10, (.46, .44, .70), (0, 0, 12)); out = out*(1-far*.5)+np.array((50, 38, 88))*far*.5; s = night((222, 24)); out[m] = s[m]; return done(out)
def zealandia():
    a = art('canyon_meadow'); m, s = under(a, night((160, 28)), 60); out = tint(a, .42, (.46, .44, .54), (0, 0, 10)); out[m] = s[m]; return done(out)
def ossuary(): return done(tint(art('green_ruins'), .22, (.66, .66, .82), (0, 0, 6)))
def nythera(): return done(tint(art('blue_ruins'), .85, (1.0, 1.06, 1.12), (18, 14, 22)))
def observatory(): return done(tint(art('stone_corridor'), .10, (.42, .52, .92), (4, 4, 18)))
def crown():
    a = art('spike_hall').copy()
    for l, r in ((22, 88), (132, 200)): a[75:89, l:r] = a[61:75, l:r]                      # the row of spikes gives way to the wall's own foot
    return done(tint(a, .10, (.74, .64, .84), (4, 0, 8)))
def sepulcher(): return done(tint(art('face_temple'), .25, (.72, .74, .74), (0, 4, 6)))
def house():
    """A house in Nereth (the bakery's hunt): the first game's room by lamplight."""
    a = np.asarray(Image.open(OUT.parent/'interior.png').convert('RGB')).astype(float)[:120, :256]; lamp = np.clip(1-np.hypot((cols-150)/120, (rows-96)/60), 0, 1)[..., None]
    return done(tint(a, .32, (.50, .44, .56), (2, 0, 10))+lamp*grey(a)*(.26, .15, .02))
def mine():
    """Under Cinderpost: black glass round a lake of fire."""
    a = art('lava_cave'); from scipy.ndimage import grey_closing; hot = np.clip((grey_closing(a[..., 0]-a[..., 2], 5)-90)/50, 0, 1)[..., None]*(a[..., 0:1] > 96); return done((grey(a)*(.56, .44, .82)+(2, 0, 12))*(1-hot)+a*(1.0, .90, .78)*hot)
def seal():
    """Before the seal: the same rock, and through a crack in the old door daylight, which nobody in Nereth has seen."""
    from the_seal import door
    a = art('purple_cave'); out = tint(a, .35, (.56, .46, .78), (2, 0, 12)); d, crack = door(); n = d.shape[0]; k = 78; im = np.asarray(Image.fromarray(d).resize((k, k), Image.Resampling.BOX)).astype(float); x0, y0 = 128-k//2, -6; r = np.hypot(cols-128, rows-(y0+k/2))
    out += (np.clip(1-(r-k/2)/40, 0, 1)**2)[..., None]*(46, 34, 20); on = np.zeros((120, 256), bool)
    for y in range(k):
        for x in range(k):
            if im[y, x, 3] > 128 and 0 <= y+y0 < 72: out[y+y0, x+x0] = im[y, x, :3]*(.92, .86, 1.0); on[y+y0, x+x0] = True
    f = np.clip(1-np.abs(cols-128)/(8+(rows-68)*1.2), 0, 1)[..., None]*(rows > 70)[..., None]; out += f*(74, 60, 28); return done(out)
OURS = {'nereth_mine': mine, 'nereth_seal': seal, 'nereth_house': house, 'nereth_cathedral': cathedral, 'nereth_foundry': foundry, 'nereth_canyon': canyon, 'nereth_forest': forest, 'nereth_grotto': grotto, 'nereth_namaris': namaris, 'nereth_zealandia': zealandia, 'ossuary': ossuary, 'nythera': nythera,
        'observatory': observatory, 'hollow_crown': crown, 'sepulcher': sepulcher, 'aqueduct': lambda: done(art('blue_cave')), 'survey_cavern': lambda: done(art('purple_cave')), 'observatory_cliffs': lambda: done(art('gold_rocks'))}
if __name__ == '__main__':
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT.parent; out.mkdir(parents=True, exist_ok=True)
    for n, f in OURS.items(): store(f(), out/f'{n}.png')
