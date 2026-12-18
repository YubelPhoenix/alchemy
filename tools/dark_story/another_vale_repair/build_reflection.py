#!/usr/bin/env python3
"""Native Wise One pond reflection, made from the original field sprite.

Flipped vertically, compressed to the water plane, with an animated horizontal
ripple and subdued native-palette luminance. No painted pond or custom palette.
"""
from pathlib import Path
import math
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[3]
SPR = ROOT / 'games/tbs/src/graphics/sprite'

def build():
    src = Image.open(SPR / 'spr_252.png')
    pal = np.asarray(src.getpalette(), dtype=np.int16).reshape(-1, 3)
    frames = [np.zeros((32,32), dtype=np.uint8)]
    def reflect(pose, phase, strength):
        a = np.array(src.crop((0, pose*32, 32, (pose+1)*32)))[::-1]
        # 24-pixel water-plane height, not another floating globe.
        a = a[np.arange(24)*32//24]
        # Blend toward the dark pond rather than throwing away the blue-green
        # iris. The eye stays readable without looking like a lit solid orb.
        water = np.array([24, 28, 36])
        rgb = water + (pal[a] - water) * (.08 + .52 * strength)
        delta = rgb[:,:,None,:] - pal[None,None,1:224,:]
        ix = (delta**2).sum(-1).argmin(-1).astype(np.uint8)+1
        ix[a==0] = 0
        out = np.zeros((32,32),dtype=np.uint8)
        for y in range(24):
            shift = round(1.6*math.sin(y*.62+phase*math.pi/4))
            row = np.roll(ix[y],shift)
            if shift>0:row[:shift]=0
            elif shift<0:row[shift:]=0
            out[8+y]=row
        return out
    for k in range(1,7): frames.append(reflect(13,k,k/6))
    for pose in (13,3):
        for k in range(8): frames.append(reflect(pose,k,1))
    im=Image.fromarray(np.concatenate(frames), 'P');im.putpalette(src.getpalette())
    im.save(SPR/'spr_517.png',transparency=0)
    (SPR/'spr_517.tsv').write_text('anim\tframe 0 1, hold\n' +
        'anim\t'+', '.join(f'frame {i} 8' for i in range(1,7))+', hold\n'+
        'anim\t'+', '.join(f'frame {i} 6' for i in range(7,15))+', loop\n'+
        'anim\t'+', '.join(f'frame {i} 6' for i in range(15,23))+', loop\n')
if __name__=='__main__':build()
