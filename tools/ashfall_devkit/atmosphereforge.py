#!/usr/bin/env python3
"""Detached, copy-on-write emissive authoring for ordinary native field maps.
No runtime or shared asset writes. Output must be registered with exclusive resources
and an explicit engine palette policy before it may be compiled into production.
"""
import argparse, copy, hashlib, json, sys
from pathlib import Path
from collections import defaultdict
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parent/'map_factory'))
import mapfab as m


def require(ok,message):
    if not ok: raise ValueError(message)


def rgb555(c): return sum((v>>3)<<(5*i) for i,v in enumerate(c))
def unpack(c): return tuple(((c>>(5*i))&31)*8 for i in range(3))
def mix(a,b,w):
    return sum(((((a>>s)&31)*(256-w)+((b>>s)&31)*w+128)>>8)<<s for s in (0,5,10))
def ease(n): return (n*n*(384-2*n)+4096)>>13

def grade_color(day,grade,emissive=False,*,outdoor=False):
    """Integer endpoint and smoothstep parity with ashfall_day_night.h."""
    r,g,b=((day>>s)&31 for s in (0,5,10)); lum=(2*r+4*g+b+3)//7
    sunset=(30|(21<<5)|(9<<10)) if emissive else min(31,(13*r+4*lum+8)>>4)|(((11*g+lum+8)>>4)<<5)|(((9*b+2*lum+8)>>4)<<10)
    require(not (outdoor and emissive), "outdoor terrain has no emissive slot policy")
    night=(31|(25<<5)|(11<<10)) if emissive else ((r*9+8)>>4)|(((g*11+8)>>4)<<5)|(((b*12+8)>>4)<<10)
    if outdoor: night=((3*r+3*lum+8)>>4)|(((4*g+4*lum+8)>>4)<<5)|(((6*b+8*lum+8)>>4)<<10)
    return mix(day,sunset,ease(grade)) if grade<=128 else mix(sunset,night,ease(grade-128))


def local_light_color(day,grade):
    # Match AfLocalLightEntry: warm bounced light, not a fully emissive surface.
    sunset=grade_color(day,128); night=grade_color(day,256)
    r,g,b=((day>>s)&31 for s in (0,5,10)); lum=(2*r+4*g+b+3)//7
    warm=min(31,lum+4)|(lum<<5)|(max(0,lum-7)<<10)
    sunset=mix(sunset,warm,32); night=mix(night,warm,112)
    return mix(day,sunset,ease(grade)) if grade<=128 else mix(sunset,night,ease(grade-128))


def author(plan,out):
    s=m.Source.get(plan['map']); p=m.project(); d=copy.deepcopy(s.d)
    require(not d['issues'],'unresolved source dependencies')
    require(all(l[2:6]==[16,16,0,0] for l in d['layers']),'unsupported scroll')
    require(d['blendText'] is not None and d['blendText'].strip()=='end','blend review required')
    require(not d['packingPatch'],'packed grid patch requires explicit review')
    base,missing=p.render(s.row); require(not missing,'unresolved source render')
    bank=plan['exclusive_bank']; require(type(bank) is int and 0<=bank<14,'bank must be a field bank')
    slot=bank*16+15; animated=set(d['animationInventory']['destinationTiles'])
    # Conservative: reserve every referenced tile in the entire packed grid, not just the current view.
    used=set(); entries={}
    for li in range(3):
        charbase=d['header'][7+li]*512
        for y in range(s.H):
            for x in range(s.W):
                c=s.cell(li,x,y); words=d['mt'][c[0]&4095]
                for k,e in enumerate(words):
                    a=charbase+(e&1023); used.add(a)
                    if 512<=a<2048 and e>>12<14:
                        entries[(li,x,y,k)]=(a,e)
    # All metatiles, including hidden state donors: conservative allocation in every charbase.
    for cb in set(d['header'][7:10]):
        used.update(cb*512+(e&1023) for row in d['mt'] for e in row)
    require(bank not in {e>>12 for row in d['mt'] for e in row},'exclusive bank referenced by existing metatiles')
    used.update(a+512 for a in animated)
    used.update(a+512 for a in d['animationInventory']['sourceTiles'] if a<1536)
    # Multiple source colors are used for reflected illumination; preserve each
    # daylight shade instead of collapsing the patch to an emitter color.
    targets=[tuple(c) for c in plan.get('source_rgbs',[plan.get('source_rgb',[])])]
    local=plan.get('mode')=='local_light'
    require(1<=len(targets)<=4 and len(set(targets))==len(targets) and (local or len(targets)==1),'invalid target colors')
    require(all(len(c)==3 and all(type(v) is int and 0<=v<=248 and v%8==0 for v in c) for c in targets),'source RGB must be RGB555-aligned')
    target_slots={c:16-len(targets)+i for i,c in enumerate(targets)}
    selected=defaultdict(set); expected=set(); order=sorted(range(3),key=lambda j:(d['header'][4+j],-j))
    for src in plan['sources']:
        x,y,w,h=src['rect']; require(w>0 and h>0 and x>=0 and y>=0 and x+w<=base.width and y+h<=base.height,'source bounds')
        count=0
        for py in range(y,y+h):
            for px in range(x,x+w):
                pixel=base.getpixel((px,py))
                if pixel[3]!=255 or pixel[:3] not in target_slots: continue
                target=pixel[:3]
                require((px,py) not in expected,'overlapping emitters'); expected.add((px,py)); count+=1
                for li in order:
                    if d['header'][4+li]==0: continue
                    k=(py%16//8)*2+px%16//8; key=(li,px//16,py//16,k)
                    if key not in entries: continue
                    a,e=entries[key]; n=(py%8)*8+px%8; pix=m.viewer.tile_pixels(d['art'],a,e)
                    if pix[n]:
                        require(d['palette'][(e>>12)*16+pix[n]]==target,'provenance disagrees with composite')
                        require(a-512 not in animated,'emitter overlaps animated tile')
                        selected[key].add(n); break
                else: raise ValueError('no opaque provenance')
        require(count==src['expected_pixels'],f"{src['id']}: mask changed ({count})")
    require(expected,'no emitters')
    # One dedicated bank, preserving all nonemissive colors in modified tiles exactly.
    colors=set(); tiles={}
    for key,mask in selected.items():
        a,e=entries[key]; pix=m.viewer.tile_pixels(d['art'],a,e)
        require(not local or not any(v and (e>>12)*16+v in plan.get('existing_emissive_slots',[]) for v in pix),'local light tile contains an existing emissive pixel')
        cols=[d['palette'][(e>>12)*16+v] if v else None for v in pix]; tiles[key]=cols
        colors.update(c for i,c in enumerate(cols) if c is not None and i not in mask)
    require(len(colors)<=15-len(targets),'exclusive bank cannot hold all nonemissive colors')
    colors=sorted(colors); lut={c:i+1 for i,c in enumerate(colors)}
    for c,i in lut.items(): d['palette'][bank*16+i]=c
    for c,i in target_slots.items(): d['palette'][bank*16+i]=c
    replacements={}; alloc={}; original_count=len(d['mt']); changes={}
    for key,cols in sorted(tiles.items()):
        li,x,y,k=key; cb=d['header'][7+li]*512
        idx=tuple(target_slots[c] if i in selected[key] else lut[c] if c is not None else 0 for i,c in enumerate(cols))
        cache=(cb,idx)
        if cache not in alloc:
            a=next((a for a in range(max(512,cb),min(2048,cb+1024)) if a not in used),None)
            require(a is not None,'no safe copy-on-write tile capacity'); used.add(a); alloc[cache]=a
            block,t=divmod(a,512); width,data=d['art'][block-1]; sx=t%(width//8)*8; sy=t//(width//8)*8
            for yy in range(8): data[(sy+yy)*width+sx:(sy+yy)*width+sx+8]=idx[yy*8:yy*8+8]
        a=alloc[cache]; cell=(li,x,y)
        if cell not in replacements: replacements[cell]=list(d['mt'][s.cell(li,x,y)[0]&4095])
        replacements[cell][k]=(bank<<12)|(a-cb)
    for (li,x,y),words in replacements.items():
        words=list(words); require(len(d['mt'])<4096,'metatile capacity'); d['mt'].append(words)
        ox,oy=s.offs[li]; gx,gy=(ox+x)%128,(oy+y)%128; i=gy*128+gx; old=d['cells'][i]
        c=((old[0]&0xf000)|(len(d['mt'])-1),old[1],old[2]); d['cells'][i]=c; changes[(gx,gy)]=c
    day,missing,_=p.render_detailed(s.row,scene_data=d); require(not missing and day.tobytes()==base.tobytes(),'day art changed')
    # Sentinel validates exactly the intended visible pixels changed, no spill to other windows/terrain.
    probe=copy.deepcopy(d)
    for i in target_slots.values(): probe['palette'][bank*16+i]=(248,0,248)
    sentinel,missing,_=p.render_detailed(s.row,scene_data=probe); require(not missing,'sentinel render unresolved')
    delta={(x,y) for y in range(day.height) for x in range(day.width) if day.getpixel((x,y))!=sentinel.getpixel((x,y))}
    require(delta==expected,'emissive mask leaks or is occluded')
    if local:
        # Day equality alone cannot detect accidental loss of existing nighttime
        # emission. Compare complete rendered maps under each native grade.
        previous=set(plan.get('existing_emissive_slots',[])); slots={bank*16+j for j in target_slots.values()}
        for g in (64,128,192,256):
            before=copy.deepcopy(s.d); after=copy.deepcopy(d)
            before['palette']=[unpack(grade_color(rgb555(c),g,i in previous)) for i,c in enumerate(before['palette'])]
            after['palette']=[unpack(local_light_color(rgb555(c),g) if i in slots else grade_color(rgb555(c),g,i in previous)) for i,c in enumerate(after['palette'])]
            bi,miss,_=p.render_detailed(s.row,scene_data=before); ai,miss2,_=p.render_detailed(s.row,scene_data=after)
            require(not miss and not miss2,'grade ownership render unresolved')
            from PIL import ImageChops
            # RGB conversion prevents RGBA getbbox's alpha-only default.
            difference=ImageChops.difference(bi.convert('RGB'),ai.convert('RGB'))
            box=difference.getbbox()
            if box:
                x0,y0,x1,y1=box
                require(all((x,y) in expected for y in range(y0,y1) for x in range(x0,x1) if difference.getpixel((x,y))!=(0,0,0)),'graded spill changes existing art outside mask')

    require(all(old[1:]==new[1:] and old[0]&0xf000==new[0]&0xf000 for old,new in zip(s.d['cells'],d['cells'])),'collision/behavior metadata changed')
    out.mkdir(parents=True,exist_ok=False)
    base.save(out/'Original.png'); day.save(out/'Day.png'); sentinel.save(out/'Mask.png')
    for name,g in [('Sunset',128),('Night',256),('Dawn-midpoint',64)]:
        grade=copy.deepcopy(d); grade['palette']=[unpack(local_light_color(rgb555(c),g) if local and i in {bank*16+j for j in target_slots.values()} else grade_color(rgb555(c),g,(i==slot and not local) or (local and i in plan.get('existing_emissive_slots',[])))) for i,c in enumerate(d['palette'])]
        im,missing,_=p.render_detailed(s.row,scene_data=grade); require(not missing,'grade render unresolved'); im.save(out/f'{name}.png')
    # Export candidate native-format resources; no registration or source mutation.
    src=m.ROOT/m.MAPDIR/s.dir
    lines=(src/'map.txt').read_text().splitlines(); rows=[r.split() for r in lines[1:]]
    for (x,y),c in changes.items(): require(y<len(rows) and x<len(rows[y]),'packed grid missing'); rows[y][x]=m.hexcell(c)
    (out/'map.txt').write_text(lines[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
    (out/'metatiles.tsv').write_text(m.table_text((src/'metatiles.tsv').read_text().splitlines()[0],d['mt'],True))
    pal=Image.new('P',(16,14)); pal.putpalette([v for c in d['palette'] for v in c]+[0]*96); pal.putdata(list(range(224))); pal.save(out/'palette.png')
    for i,(width,data) in enumerate(d['art']):
        source=p.path(p.source(p.labels[s.labels[i+2]],'TILE'))
        dest=out/f'tiles_{"abc"[i]}.png'
        if data==s.d['art'][i][1]: dest.write_bytes(source.read_bytes())
        else:
            with Image.open(source) as im: candidate=im.copy()
            candidate.putdata(data); candidate.save(dest)
    receipt=dict(status='detached_static_pass',map=plan['map'],map_row=s.row,slot=slot,windows=len(plan['sources']),emissive_pixels=len(expected),new_tiles=len(alloc),new_metatiles=len(d['mt'])-original_count,changed_cells=len(changes),day_pixel_identical=True,mask_exact=True,collision_metadata_identical=True,additional_sprite_slots=0,additional_blend_layers=0,shared_dependencies=d['dependencies'],source_commit=__import__('subprocess').check_output(['git','-C',str(m.ROOT),'rev-parse','HEAD'],text=True).strip(),runtime='not registered or compiled; explicit palette policy and Claude coordination required',files={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in out.iterdir()})
    if local: receipt.update(mode='local_light',graded_mask_isolated=True,light_slots={str(bank*16+i):list(c) for c,i in target_slots.items()})
    (out/'Receipt.json').write_text(json.dumps(receipt,indent=2)+'\n'); return receipt

if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='runtime-editor':
        from atmosphere.runtime_editor import main
        raise SystemExit(main(sys.argv[2:]))
    if len(sys.argv)>1 and sys.argv[1]=='fieldfx':
        from atmosphere.fieldfx import main
        raise SystemExit(main(sys.argv[2:]))
    if len(sys.argv)>1 and sys.argv[1]=='particles':
        from atmosphere.particles import main
        raise SystemExit(main(sys.argv[2:]))
    if len(sys.argv)>1 and sys.argv[1]=='summit-heat':
        from atmosphere.summit_heat import main
        raise SystemExit(main(sys.argv[2:]))
    if len(sys.argv)>1 and sys.argv[1]=='rift-distortion':
        from atmosphere.rift_distortion import main
        raise SystemExit(main(sys.argv[2:]))
    if len(sys.argv)>1 and sys.argv[1]=='reactive-vegetation':
        from atmosphere.reactive_vegetation import main
        raise SystemExit(main(sys.argv[2:]))
    if len(sys.argv)>1 and sys.argv[1]=='vegetation':
        from atmosphere.vegetation import main
        raise SystemExit(main(sys.argv[2:]))
    if len(sys.argv)>1 and sys.argv[1]=='canopy':
        from atmosphere.canopy import main
        raise SystemExit(main(sys.argv[2:]))
    if len(sys.argv)>1 and sys.argv[1]=='shaft-transition':
        from atmosphere.shaft_transition import main
        raise SystemExit(main(sys.argv[2:]))
    if len(sys.argv)>1 and sys.argv[1]=='depth':
        from atmosphere.depth import main
        raise SystemExit(main(sys.argv[2:]))
    if len(sys.argv)>1 and sys.argv[1]=='machinery':
        from atmosphere.machinery import main
        raise SystemExit(main(sys.argv[2:]))
    if len(sys.argv)>1 and sys.argv[1]=='routines':
        from atmosphere.routines import main
        raise SystemExit(main(sys.argv[2:]))
    if len(sys.argv)>1 and sys.argv[1]=='cinematic-fire':
        from atmosphere.cinematic_fire import main
        raise SystemExit(main(sys.argv[2:]))
    if len(sys.argv)>1 and sys.argv[1]=='soundscape':
        from atmosphere.soundscape import main
        raise SystemExit(main(sys.argv[2:]))
    if len(sys.argv)>1 and sys.argv[1]=='admission':
        from atmosphere.admission import main
        raise SystemExit(main(sys.argv[2:]))
    if len(sys.argv)>1 and sys.argv[1]=='regional':
        from atmosphere.regional import main
        raise SystemExit(main(sys.argv[2:]))
    if len(sys.argv)>1 and sys.argv[1]=='weather':
        from atmosphere.weather import main
        raise SystemExit(main(sys.argv[2:]))
    if len(sys.argv)>1 and sys.argv[1]=='wildlife':
        from atmosphere.wildlife import main
        raise SystemExit(main(sys.argv[2:]))
    if len(sys.argv)>1 and sys.argv[1]=='reflection':
        from atmosphere.reflection import main
        raise SystemExit(main(sys.argv[2:]))
    if len(sys.argv)>1 and sys.argv[1]=='lighting-coverage':
        from atmosphere.lighting_coverage import main
        raise SystemExit(main(sys.argv[2:]))
    if len(sys.argv)>1 and sys.argv[1]=='lighting-audit':
        from atmosphere.lighting_audit import main
        raise SystemExit(main(sys.argv[2:]))
    if len(sys.argv)>1 and sys.argv[1] in ('profile','preview','govern','native-gate','event-bind','compile'):
        from atmosphere.profile import main
        raise SystemExit(main(sys.argv[1:]))
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('plan',type=Path); ap.add_argument('--out',required=True,type=Path); args=ap.parse_args()
    print(json.dumps(author(json.loads(args.plan.read_text()),args.out),indent=2))
