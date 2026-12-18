#!/usr/bin/env python3
"""Separate 4bpp multi-bank sky for the two aerial flights.
Native dusk cloud donor; 8 local banks in BG0 palette 128..255.
Preserves ground geometry, title sky, sprites and camera paths.
"""
from pathlib import Path
import numpy as np
from PIL import Image
from refine_aerial import pack_rgb, unpack_rgb, smooth_periodic

ROOT = Path(__file__).resolve().parents[3]
ART = ROOT / 'games/tbs/src/graphics/another_vale_film'
BANKS, COLOURS = 8, 15


def sky_rgb(grey):
    native = Image.open(ROOT / 'games/tbs/src/graphics/battle_bg/dusk_clouds.png').convert('L')
    texture = smooth_periodic(np.asarray(native)[:112])
    lum = np.asarray(Image.fromarray(texture.astype('u1')).resize((256,192), Image.Resampling.BILINEAR))/255.
    y = np.arange(192)[:,None]
    depth = np.exp(-((y-35)/38)**2)
    t = np.clip((lum-.12)*1.25, 0, 1)
    # Fire warms the cloud undersides near the horizon, not the entire sky.
    shadow, light, glow = (np.array(v) for v in (((11.,12.,15.),(23.,24.,27.),(3.,2.,1.)) if grey else ((8.,4.,5.),(19.,10.,10.),(8.,4.,1.))))
    return np.clip(shadow + t[...,None]*(light-shadow) + depth[...,None]*glow,0,31)


def quantize(rgb, fog):
    samples = rgb.reshape(24,8,32,8,3).transpose(0,2,1,3,4).reshape(-1,64,3)
    order = np.argsort(samples.mean(axis=1) @ np.array([.3,.59,.11]))
    banks = np.empty(len(samples), dtype=int)
    for i, inds in enumerate(np.array_split(order,BANKS)):
        banks[inds] = i
    palette = np.zeros((BANKS,16,3), dtype=float)
    for _ in range(4):
        for b in range(BANKS):
            pix = samples[banks == b].reshape(-1,3)
            if not len(pix):
                continue
            unique,counts = np.unique(pack_rgb(pix), return_counts=True)
            values = unpack_rgb(unique)
            seeds = values[np.argsort(-counts, kind='stable')[:COLOURS]]
            if len(seeds)<COLOURS:
                seeds = np.resize(seeds,(COLOURS,3))
            for j in range(10):
                assigned = np.argmin(((values[:,None]-seeds[None])**2).sum(-1),axis=1)
                for k in range(COLOURS):
                    sel=assigned==k
                    if sel.any():
                        seeds[k]=np.round(np.average(values[sel],axis=0,weights=counts[sel]))
            palette[b,0]=fog
            palette[b,1:]=seeds
        d = ((samples[:,None,:,None,:]-palette[None,:,None,1:,:])**2).sum(-1)
        banks = d.min(-1).sum(-1).argmin(-1)
    assigned = ((samples[:,:,None,:]-palette[banks,None,1:,:])**2).sum(-1).argmin(-1)+1
    packed = assigned[:,::2] | assigned[:,1::2]<<4
    tilemap = np.arange(len(banks),dtype=np.uint16) | ((banks.astype(np.uint16)+8)<<12)
    return packed.astype('u1'), tilemap.astype('<u2'), pack_rgb(palette)


def main():
    for grey,name,fog in ((False,'flight_sky',(11,5,5)),(True,'flight_skyg',(16,15,16))):
        tiles, tilemap, pal = quantize(sky_rgb(grey),fog)
        for suffix, value in (('til',tiles),('map',tilemap),('pal',pal)):
            (ART/f'{name}_{suffix}.gfx').write_bytes(value.tobytes())
        print(name, len(tiles), 'tiles;', len(np.unique(pal)), 'RGB555 colours;', len(np.unique(tilemap>>12)), 'banks')


if __name__ == '__main__':
    main()
