"""Nereth's design map (docs/nereth-reference/nereth-world-map.png, the author's approved layout) as terrain classes.
One pixel is 8 world px, so 4 by 4 pixels are one 32 px cell. Lettering is filled from what lies around it."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, binary_dilation
ROOT = Path(__file__).resolve().parents[3]; PICTURE = ROOT/'docs/nereth-reference/nereth-world-map.png'
DEEP, SHELF, DROWNED, GROUND, WOOD, ROCK, SAND, PIT, STREAM, CRYSTAL, WALL, ABYSS = range(12)
COLOURS = {(20, 44, 120): DEEP, (28, 66, 158): SHELF, (52, 106, 198): DROWNED, (150, 158, 168): DROWNED,
           (74, 150, 148): GROUND, (92, 174, 92): GROUND, (138, 150, 92): GROUND, (106, 166, 138): GROUND, (74, 66, 76): GROUND, (112, 170, 108): GROUND,
           (72, 58, 142): WOOD, (90, 74, 156): WOOD, (34, 106, 68): WOOD, (18, 98, 52): WOOD, (58, 84, 48): WOOD, (74, 98, 58): WOOD, (28, 100, 84): WOOD, (42, 106, 98): WOOD,
           (132, 132, 138): ROCK, (140, 136, 170): ROCK, (122, 114, 148): ROCK, (116, 114, 114): ROCK, (138, 146, 148): ROCK, (118, 106, 98): ROCK, (140, 122, 114): ROCK, (134, 130, 122): ROCK, (44, 42, 50): ROCK, (30, 28, 36): ROCK,
           (218, 202, 148): SAND, (200, 202, 178): SAND, (194, 194, 202): SAND, (28, 22, 34): PIT, (252, 122, 32): PIT, (62, 132, 220): STREAM, (180, 242, 250): CRYSTAL,
           (52, 44, 58): WALL, (66, 58, 66): WALL, (10, 8, 18): ABYSS, (150, 188, 236): SHELF}

def classes():
    im = np.array(Image.open(PICTURE).convert('RGB'))[46:942].astype(int); keys = np.array(list(COLOURS)); val = np.array(list(COLOURS.values()))
    d = np.abs(im[:, :, None]-keys[None, None]).sum(-1); c = val[d.argmin(-1)]
    text = (im.max(-1) < 7) | (im.min(-1) > 236) | ((im[..., 0] > 240) & (im[..., 1] > 200) & (im[..., 2] < 190)) | ((im == (160, 200, 255)).all(-1))
    text = binary_dilation(text, iterations=2) & (im.sum(-1) >= 0); text[854:] = False
    # lava and chasms are never lettering
    text &= ~((np.abs(im-np.array([252, 122, 32])).sum(-1) < 40))
    _, (iy, ix) = distance_transform_edt(text, return_indices=True); return c[iy, ix], im

def cells(c, share=.5):
    """most common class of each cell, streams and pits kept when they cross it"""
    h, w = c.shape[0]//4, c.shape[1]//4; b = c.reshape(h, 4, w, 4).transpose(0, 2, 1, 3).reshape(h, w, 16)
    n = np.stack([(b == k).sum(-1) for k in range(12)], -1); out = n.argmax(-1); out[n[..., PIT] >= 5] = PIT; out[(n[..., STREAM] >= 3) & (out != PIT)] = STREAM; return out
if __name__ == '__main__':
    c, im = classes(); k = cells(c); P = np.array([(20,44,120),(28,66,158),(90,140,220),(90,170,90),(20,90,50),(140,140,140),(220,205,150),(0,0,0),(60,200,255),(255,255,255),(60,40,60),(120,0,0)], np.uint8)
    Image.fromarray(P[k]).resize((1152, 896), 0).save('/tmp/design_cells.png'); print(k.shape, np.bincount(k.ravel(), minlength=12))
