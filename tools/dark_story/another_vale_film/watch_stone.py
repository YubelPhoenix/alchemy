"""Project Vale's native pond landmark into the wide watch/departure shots.

Assetforge supplies indexed-transparency upper artwork from the exact native
map. The cinematic plate is a fixed-camera upright projection, not real-time
polygon rendering. Remove the old flattened sample from the perspective floor.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd

ROOT = Path(__file__).resolve().parents[3]
ART = Path('games/tbs/src/graphics/another_vale_film')
BASE = '71010bcc6377164900a0007ddf2a3a41b09954e7'
sys.path.insert(0, str(ROOT / 'tools/ashfall_devkit/map_factory'))
import assetforge

SOURCE = 'map_003@4'
SEED = (13, 44)
CAM_X, CAM_Y, FOCAL, HEIGHT, HORIZON = 250, 905, 130, 74, 25
ANCHOR_X, ANCHOR_Y = 216, 722


def baseline(name):
    return subprocess.check_output(['git', 'show', f'{BASE}:{ART / (name + ".gfx")}'], cwd=ROOT)


def tile_bytes(pixels):
    h, w = pixels.shape
    return pixels.reshape(h//8, 8, w//8, 8).transpose(0, 2, 1, 3).reshape(-1, 64)


def pack_rgb5(a):
    a = np.clip(np.round(a), 0, 31).astype('<u2')
    return a[..., 0] | a[..., 1] << 5 | a[..., 2] << 10


def palette_rgb(pal):
    return np.stack((pal & 31, pal >> 5 & 31, pal >> 10 & 31), -1).astype(float)


def build():
    image, donor = assetforge.cinematic_donor(SOURCE, SEED)
    rgba = np.array(image)
    r, g, b = rgba[..., :3].astype(int).transpose(2, 0, 1)
    # The connected source component includes a few cyan water rim pixels
    # and green grass fragments. Preserve the crystal and pedestal only.
    solid = ((rgba[..., 3] != 0) & ~((b > r+15) & (g > r+8)) &
             ~((g > r+20) & (g > b+20)))
    labels, _ = nd.label(solid)
    solid = labels == 1 + np.argmax(np.bincount(labels.ravel())[1:])
    rgba[..., 3] = solid * 255
    native = Image.fromarray(rgba)
    assert native.getbbox() == (0, 12, 48, 80)
    # Same focal length / ground ray as the original approved wide shot.
    ox, oy, _, _ = donor['rect']; ox *= 16; oy *= 16
    flat = np.zeros((160,240), bool)
    for y in range(HORIZON+1, 160):
        z = HEIGHT * FOCAL / (y-HORIZON)
        wy = int(CAM_Y-z)
        wx = np.clip(CAM_X+(np.arange(240)-120)*z/FOCAL,0,479).astype(int)
        inside = (wx >= ox) & (wx < ox+rgba.shape[1])
        if oy <= wy < oy+rgba.shape[0]:
            flat[y,inside] = solid[wy-oy,wx[inside]-ox]
    assert flat.sum() == 254
    original = np.frombuffer(baseline('fgB_til'), np.uint8).reshape(20,30,8,8).transpose(0,2,1,3).reshape(160,240)
    cleaned = original.copy()
    # Fill only old landmark rays, with adjacent native pond texture on
    # the same scanline. No change to house, ridge, or shoreline pixels.
    for y in np.flatnonzero(flat.any(axis=1)):
        left,right = np.flatnonzero(flat[y])[[0,-1]]
        donor_x = np.r_[np.arange(left-7,left-2),np.arange(right+3,right+8)]
        assert min(donor_x)>=0 and max(donor_x)<240
        for x in np.flatnonzero(flat[y]):
            cleaned[y,x] = original[y, donor_x[(x+3*y)%len(donor_x)]]
    assert np.all(cleaned[~flat] == original[~flat])
    distance = CAM_Y - ANCHOR_Y
    cx = round(120 + (ANCHOR_X-CAM_X)*FOCAL/distance)
    bottom = round(HORIZON + HEIGHT*FOCAL/distance)
    # The houses are drawn upright with the same vertical art factor (.8).
    cropped = native.crop(native.getbbox())
    w = round(cropped.width*FOCAL/distance)
    h = round(cropped.height*FOCAL/distance*.8)
    assert (cx,bottom,w,h) == (96,78,34,39)
    scaled = cropped.resize((w,h), Image.Resampling.NEAREST)
    obj = Image.new('RGBA',(64,64)); obj.alpha_composite(scaled,((64-w)//2,64-h))
    a = np.array(obj); opaque = a[...,3]>0
    rgb = a[...,:3].astype(float)/255*31
    lum = (rgb @ np.array([2,4,1])) / 7
    # Firelight and cool ash grades share an indexed shape. No emissive glow:
    # this landmark is inert, not an unexplained additional Psynergy event.
    warm = rgb*.30 + lum[...,None]*.34 + [3.0,1.3,1.4]
    cold = rgb*.14 + lum[...,None]*.43 + [2.4,2.1,2.4]
    sample = np.concatenate((warm[opaque],cold[opaque]),axis=-1)
    order = np.argsort(sample.sum(axis=1))
    centers = sample[order[np.linspace(0,len(order)-1,15).astype(int)]].copy()
    for _ in range(24):
        labels = ((sample[:,None]-centers[None])**2).sum(-1).argmin(1)
        for k in range(15):
            if np.any(labels==k): centers[k]=sample[labels==k].mean(0)
    wa,ca = pack_rgb5(centers[:,:3]),pack_rgb5(centers[:,3:])
    centers = np.concatenate((palette_rgb(wa),palette_rgb(ca)),axis=1)
    idx = np.zeros((64,64),np.uint8)
    idx[opaque] = ((sample[:,None]-centers[None])**2).sum(-1).argmin(1)+1
    tiles = tile_bytes(idx)
    pack4 = (tiles[:,0::2] | tiles[:,1::2]<<4).tobytes()
    assets = dict(fgB_til=tile_bytes(cleaned).tobytes(),watch_stone_til=pack4,
                  watch_stone_palA=np.r_[np.uint16(0),wa].astype('<u2').tobytes(),
                  watch_stone_palB=np.r_[np.uint16(0),ca].astype('<u2').tobytes())
    receipt=dict(donor=donor, source_base=BASE, ground_changed_pixels=int(np.count_nonzero(original!=cleaned)),
                 removed_projection_pixels=int(flat.sum()), screen_anchor=[cx,bottom], object_size=[w,h],
                 palette_banks=[2], obj_tiles=[64,127], palette_policy='nonemissive warm/cold cinematic grade',
                 sha256={k:hashlib.sha256(v).hexdigest() for k,v in assets.items()})
    return assets, receipt


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true');p.add_argument('--receipt',type=Path);a=p.parse_args()
    assets,receipt=build()
    for name,data in assets.items():
        path=ROOT/ART/(name+'.gfx')
        if a.check:
            assert path.read_bytes()==data, f'stale {name}'
        else: path.write_bytes(data)
    if a.receipt: a.receipt.write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt,indent=2))

if __name__=='__main__':main()
