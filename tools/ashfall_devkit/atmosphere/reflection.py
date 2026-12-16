"""Reflectionforge: conservative water receiver masks from actual Map Factory layers.
This authoring stage never changes a water animation or claims a runtime renderer.
"""
import argparse, hashlib, json
from pathlib import Path
from PIL import Image, ImageChops
import atmosphereforge as base


def water_mask(plan):
    s=base.m.Source.get(plan['map']); d=s.d
    base.require(not d['issues'] and not d['packingPatch'], 'unresolved map source')
    base.require(all(l[2:6]==[16,16,0,0] for l in d['layers']), 'unsupported layer motion')
    x,y,w,h=plan['rect']; base.require(0<=x<x+w<=s.W*16 and 0<=y<y+h<=s.H*16,'receiver bounds')
    base.require(all(type(v)==int for v in (x,y,w,h)) and w<=256 and h<=256,'bounded receiver required')
    allowed=set(plan['animated_tiles']); anim=set(d['animationInventory']['destinationTiles'])
    base.require(allowed and allowed<=anim,'receiver tile is not an animation destination')
    banks=set(plan['palette_banks']); base.require(banks and banks<=set(range(14)), 'invalid receiver bank')
    order=sorted(range(3),key=lambda j:(d['header'][4+j],-j))
    mask=Image.new('L',(w,h)); used=set(); cache={}
    for dy in range(h):
        for dx in range(w):
            px,py=x+dx,y+dy
            for li in order:
                if not d['header'][4+li]: continue
                k=(py%16//8)*2+px%16//8; key=(li,px//16,py//16,k)
                if key not in cache:
                    e=d['mt'][s.cell(li,px//16,py//16)[0]&4095][k]
                    a=d['header'][7+li]*512+(e&1023)
                    cache[key]=(a,e,base.m.viewer.tile_pixels(d['art'],a,e) if 512<=a<2048 else [0]*64)
                a,e,pix=cache[key]
                if not pix[(py%8)*8+px%8]: continue
                if a-512 in allowed and e>>12 in banks:
                    mask.putpixel((dx,dy),255); used.add(a-512)
                break  # top opaque layer owns the receiver, even when it is a rim/prop
    base.require(mask.getbbox() is not None,'no visible water receiver')
    return s,mask,sorted(used)


def guaranteed_water(layers):
    """All independent animation possibilities, front-to-back. Each layer
    supplies whether it is water and every possible pixel palette index.
    A nonwater opaque variant is an occlusion, even if other frames are clear."""
    below=False
    for water,variants in reversed(layers):
        opaque=any(variants); transparent=not all(variants)
        below=(not opaque or water) and (not transparent or below)
    return below


def stable_water_mask(plan):
    """Conservative intersection over initial art and all decoded animation
    writes, including independently timed occluding foreground channels.
    No alteration to the animation script or runtime rendering."""
    from composite import Composite
    s,initial,_=water_mask(plan); d=s.d
    anim=Composite(tile_exact=True)._anim_info(s)
    base.require(anim['ok'] and set(anim['frames'])==set(d['animationInventory']['destinationTiles']), 'unresolved animation variants')
    base.require(not any(k>=1536 for k in anim['sources']) or d.get('ramPath'), 'missing animated RAM sheet')
    x,y,w,h=plan['rect']; allowed=set(plan['animated_tiles']); banks=set(plan['palette_banks']); mask=Image.new('L',(w,h)); cache={}
    order=sorted(range(3),key=lambda j:(d['header'][4+j],-j))
    for dy in range(h):
        for dx in range(w):
            if not initial.getpixel((dx,dy)):continue
            px,py=x+dx,y+dy; k=(py%16//8)*2+px%16//8; pos=(py%8)*8+px%8; layers=[]
            for li in order:
                if not d['header'][4+li]:continue
                key=(li,px//16,py//16,k)
                if key not in cache:
                    e=d['mt'][s.cell(li,px//16,py//16)[0]&4095][k]; a=d['header'][7+li]*512+(e&1023)
                    variants=[base.m.viewer.tile_pixels(d['art'],a,e)] if 512<=a<2048 else [[0]*64]
                    if 512<=a<2048:
                        variants.extend(base.m.viewer.tile_pixels(d['art'],a,e,{a-512:v}) for v in anim['frames'].get(a-512,[]))
                    cache[key]=(a-512 in allowed and e>>12 in banks,variants)
                water,variants=cache[key]; layers.append((water,[v[pos] for v in variants]))
            if guaranteed_water(layers):mask.putpixel((dx,dy),255)
    base.require(mask.getbbox() is not None,'no water guaranteed across animation variants')
    return mask,dict(channels=len(anim['channels']),destination_tiles=len(anim['frames']),frame_tile_variants=sum(map(len,anim['frames'].values())),visible_pixels=sum(bool(v) for v in mask.getdata()),sha256=hashlib.sha256(mask.tobytes()).hexdigest())


def clip_reflection(sprite,mask,at):
    """Flip a supplied RGBA sprite around its waterline, then clip every pixel.
    Authoring preview only; no GBA sprite or blend allocation."""
    base.require(sprite.mode=='RGBA' and mask.mode=='L','invalid image modes')
    out=Image.new('RGBA',mask.size); out.paste(sprite.transpose(Image.Transpose.FLIP_TOP_BOTTOM),at)
    out.putalpha(ImageChops.multiply(out.getchannel('A'),mask))
    return out


def author(plan,out):
    s,mask,used=water_mask(plan); x,y,w,h=plan['rect']
    image,missing=base.m.project().render(s.row); base.require(not missing,'unresolved render')
    crop=image.crop((x,y,x+w,y+h)); preview=crop.copy(); overlay=Image.new('RGBA',mask.size,(255,160,40,0)); overlay.putalpha(mask.point(lambda v: v//2)); preview.alpha_composite(overlay)
    out.mkdir(parents=True,exist_ok=False); crop.save(out/'water-source.png'); mask.save(out/'receiver-mask.png'); preview.save(out/'receiver-overlay.png')
    stable,animation_review=stable_water_mask(plan);stable.save(out/'stable-receiver-mask.png')
    # Full rectangles are usable by a future bounded tile renderer; partial ones require real pixel clipping.
    full=[]
    for dy in range(0,h-7,8):
        for dx in range(0,w-7,8):
            if mask.crop((dx,dy,dx+8,dy+8)).getextrema()==(255,255):full.append([x+dx,y+dy])
    receipt=dict(status='detached_receiver_mask_only',map=plan['map'],map_row=s.row,rect=plan['rect'],visible_pixels=sum(v!=0 for v in mask.getdata()),animated_tiles=used,full_8px_receivers=full,mask_sha256=hashlib.sha256(mask.tobytes()).hexdigest(),animation_review=animation_review,runtime='not registered; animation-frame occlusion and shared renderer coordination pending')
    (out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');return receipt


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('plan',type=Path);p.add_argument('--out',required=True,type=Path);a=p.parse_args(argv);print(json.dumps(author(json.loads(a.plan.read_text()),a.out),indent=2));return 0
