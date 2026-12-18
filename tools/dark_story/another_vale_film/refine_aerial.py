#!/usr/bin/env python3
"""R628: reconstruct aerial cloud and ground assets from native art and R627.

No new source imagery, no external tool paths, no per-pixel transparency dither.
Original tile geometry and camera world coordinates are retained. Run from any
folder; --base selects the Git revision containing the original aerial assets.
"""
import argparse
import subprocess
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

ROOT = Path(__file__).resolve().parents[3]
ART = ROOT / 'games/tbs/src/graphics/another_vale_film'
BASE_ART = ART.relative_to(ROOT)
FOG_FIRE = (11, 5, 5)
FOG_GREY = (16, 15, 16)
HORIZON = 40
SKY_ROWS = 192
GROUND_X_TILES = 34  # 272 px; the real 480-pixel map is centered in 1024 px.


def pack_rgb(rgb):
    rgb = np.clip(np.round(rgb), 0, 31).astype('<u2')
    return rgb[..., 0] | rgb[..., 1] << 5 | rgb[..., 2] << 10


def unpack_rgb(p):
    return np.stack((p & 31, p >> 5 & 31, p >> 10 & 31), -1).astype(float)


def write(name, array):
    (ART / (name + '.gfx')).write_bytes(np.asarray(array).tobytes())


def tiles4(index):
    h, w = index.shape
    t = index.reshape(h//8, 8, w//8, 8).transpose(0, 2, 1, 3).reshape(-1, 64).astype('u1')
    return t[:, ::2] | t[:, 1::2] << 4


def smooth_periodic(texture):
    """Use the full native cloud source, not a reflected half. Feather the seam."""
    x = texture.astype(float).copy()
    seam = (x[:, :1] + x[:, -1:]) / 2
    for k in range(12):
        a = 0.5 + 0.5*np.cos(np.pi*k/12)
        x[:, k] = x[:, k]*(1-a) + seam[:, 0]*a
        x[:, -k-1] = x[:, -k-1]*(1-a) + seam[:, 0]*a
    return gaussian_filter(x, (0.65, 0.75), mode=('nearest', 'wrap'))


def indexed_sky(tex, grey):
    # Full-screen textured atmosphere behind BG2: fog blends into this layer,
    # not a flat horizontal stripe. The 192-row texture permits a gentle
    # vertical drift on the ascent without wrapping off the visible area.
    lum = np.asarray(Image.fromarray(tex.astype('u1')).resize((256, SKY_ROWS), Image.Resampling.BILINEAR))/255
    fog = np.array(FOG_GREY if grey else FOG_FIRE)
    palette = np.vstack([[0, 0, 0], np.round(fog + np.linspace(0, 1, 15)[:, None] *
                        (np.array((27, 27, 29) if grey else (30, 15, 9))-fog))])
    y = np.arange(SKY_ROWS)[:,None]
    strength = np.ones_like(y, dtype=float)*.68 if grey else .12+.88*np.clip((75-y)/65,0,1)
    val = np.clip((lum-.13)*1.6, 0, 1)*strength
    ix = np.round(val*14).astype('u1')+1
    name = 'skyg' if grey else 'sky'
    write(name+'_til', tiles4(ix));write(name+'_pal',pack_rgb(palette))


def cloud_bank(tex, height, rain, foreground, max_tiles):
    """A continuous silhouette (no stipple holes) plus native cloud tonal detail."""
    y,x = np.mgrid[:height,:256]
    t = np.asarray(Image.fromarray(tex.astype('u1')).resize((256,height),Image.Resampling.BILINEAR))/255
    phase = x*2*np.pi/256
    # Unequal periodic components make a naturally asymmetric contour; one
    # contiguous interval per column, so the mask cannot resemble a dot mesh.
    if foreground:
        # No hard silhouette: runtime HBlank alpha feather supplies the
        # leading/trailing edge and suppresses offscreen wrap.
        mask = np.ones_like(y, dtype=bool)
        edge = np.ones_like(y, dtype=float)
    else:
        top=24+9*np.sin(phase+.8)+6*np.sin(3*phase-1.8)+3*np.sin(7*phase+.2)
        mask=y>=top
        edge=np.clip((y-top)/18,0,1)
    fog=np.array(FOG_GREY if rain else FOG_FIRE)
    hi=np.array((29,29,30) if rain else (26,12,8))
    palette=np.vstack([[0,0,0],np.round(fog+np.linspace(0,1,15)[:,None]*(hi-fog))])
    intensity = np.clip((.13+.87*t)*edge,0,1)
    # Reduce tonal levels only if needed for VRAM; never approximate the mask.
    for levels in (15,12,10,8,7,6,5,4,3):
        ix=(np.round(intensity*(levels-1))*14//(levels-1)+1).astype('u1')
        ix[~mask]=0
        tiles=tiles4(ix);unique,inv=np.unique(tiles,axis=0,return_inverse=True)
        inv=inv.reshape(-1)
        if len(unique)<=max_tiles:
            zero=np.where(np.all(unique==0,axis=1))[0]
            if not len(zero):
                if len(unique)+1>max_tiles: continue
                return np.vstack([np.zeros((1,32),dtype='u1'),unique]),(inv+1).astype('<u2'),pack_rgb(palette)
            order=np.concatenate((zero,np.delete(np.arange(len(unique)),zero)))
            return unique[order],np.argsort(order)[inv].astype('<u2'),pack_rgb(palette)
    raise ValueError('Cloud tile budget exceeded')


def ground(name,read):
    pal=unpack_rgb(np.frombuffer(read(name+'_pal'),'<u2'))
    tiles=np.frombuffer(read(name+'_til'),'u1').reshape(256,8,8)
    old=np.frombuffer(read(name+'_map'),'u1').reshape(128,128)[:,:60].copy()
    # Add local contact shadows at the six native world-space house feet,
    # selecting existing tiles by their actual RGB (no new affine tile IDs).
    items=np.frombuffer(read('items'),'<i2').reshape(-1,4)
    rgb=pal[tiles].reshape(256,192)
    for cx,cy,kind,_ in items:
        if kind>=4:continue
        cy-=290
        rx=24 if kind!=3 else 15
        for row in range(max(0,(cy-9)//8),min(128,(cy+10)//8+1)):
            for col in range(max(0,(cx-rx)//8),min(60,(cx+rx)//8+1)):
                yy,xx=np.mgrid[row*8:row*8+8,col*8:col*8+8]
                s=np.maximum(0,1-((xx-cx)/rx)**2-((yy-cy)/9)**2)
                if s.max()<=0:continue
                desired=(pal[tiles[old[row,col]]]*(1-s[...,None]*.42)).reshape(192)
                old[row,col]=1+np.argmin(np.sum((rgb[1:]-desired)**2,axis=1))
    # Expand only terrain beyond the authored village. Sample the natural edge
    # tile strips, not the entire map (which repeated houses/paths/bridges).
    m=np.empty((128,128),dtype='u1');start=GROUND_X_TILES;end=start+60
    m[:,start:end]=old
    for j in range(start):
        m[:,start-1-j]=old[:,min(3,j%4)]
    for j in range(128-end):
        m[:,end+j]=old[:,59-min(3,j%4)]
    # Reduce pink light and preserve warm amber reflected firelight, leaving the
    # original tile shapes and charred map's palette order unchanged.
    if name=='fire':
        pal[:,1]=np.clip(pal[:,1]*.92+pal[:,0]*.05,0,31)
        pal[:,2]*=.74
    write(name+'_map',m);write(name+'_pal',pack_rgb(pal))


def main():
    args=argparse.ArgumentParser();args.add_argument('--base',default='54a1ed8cc1');a=args.parse_args()
    def read(n):return subprocess.check_output(['git','show',f'{a.base}:{BASE_ART}/{n}.gfx'],cwd=ROOT)
    src=ROOT/'games/tbs/src/graphics/battle_bg/dusk_clouds.png'
    tex=smooth_periodic(np.asarray(Image.open(src).convert('L'))[:112])
    for grey in (False,True):indexed_sky(tex,grey)
    for nm,height,rain,fore,budget in [('c2bank',96,False,False,220),('veil',128,False,True,350),('veilg',128,True,True,380)]:
        tiles,m,pal=cloud_bank(tex,height,rain,fore,budget);write(nm+'_til',tiles);write(nm+'_map',m);write(nm+'_pal',pal);print(nm,len(tiles),'tiles')
    # Keep the native descent's layered sky composition, but move its bright
    # magenta tones towards soot/red fire rather than oversaturated pink.
    p=unpack_rgb(np.frombuffer(read('c2sky_pal'),'<u2'));p[:,0]*=.89;p[:,1]*=.83;p[:,2]*=.70;write('c2sky_pal',pack_rgb(p))
    for nm in ('fire','grey'):ground(nm,read)

if __name__=='__main__':main()
