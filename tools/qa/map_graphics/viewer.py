"""Standalone, read-only viewer for the legacy Ashfall map layout.
Rendering algorithm based on GS Map Editor v0.5.0 (Timothy Rosenvall, MIT).
No ROM, build tools, Git commands, source-writing operations, or network downloads.
"""
import argparse
import csv
import hashlib
import io
import json
import re
import secrets
import sys
from collections import defaultdict
from functools import lru_cache
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
from PIL import Image, ImageChops
import animation
import window_reference
import camera
import terrain
import scene_preview

SRC = 'games/tbs/src'
MAP = SRC + '/map'
HEX = re.compile(r'[0-9a-fA-F]+\Z')

class FormatError(ValueError):
    pass

def require(ok, msg):
    if not ok:
        raise FormatError(msg)

def pixels(image):
    method=getattr(image,'get_flattened_data',None)
    return list(method() if method else image.getdata())

def integer(s):
    return int(s.strip(), 0)

def args(s):
    return [integer(v) for v in s.split(',')]

def english(text):
    """Select English per ed_asm.h: EDITION_INTERNATIONAL=1. Reject unknown conditions."""
    out, stack, active = [], [], True
    for line in text.splitlines():
        s = line.split('@', 1)[0].strip()
        m = re.fullmatch(r'\.(ifdef|ifndef)\s+((?:TBS|TLA)_EDITION_\w+)', s)
        if m:
            yes = m[2] == 'TBS_EDITION_EN'
            if m[1] == 'ifndef': yes = not yes
            stack.append((active, yes, False)); active = active and yes
        elif s in ('.ifeq EDITION_INTERNATIONAL', '.ifne EDITION_INTERNATIONAL'):
            yes = s.startswith('.ifne')
            stack.append((active, yes, False)); active = active and yes
        elif s == '.else':
            require(stack and not stack[-1][2], 'Unmatched/duplicate .else')
            parent, yes, _ = stack[-1]; stack[-1] = (parent, yes, True); active = parent and not yes
        elif s == '.endif':
            require(stack, 'Unmatched .endif'); active = stack.pop()[0]
        elif re.match(r'\.(?:if\w*|elseif)\b', s):
            # Do not guess nesting, even in an inactive branch.
            raise FormatError('Unsupported nested assembly conditional: '+s)
        elif active: out.append(s)
    require(not stack, 'Unclosed assembly conditional')
    return '\n'.join(out)

def directory(text):
    require('Resource_DirectoryTable:' in text, 'Resource directory label missing')
    entries = []
    for line in text.split('Resource_DirectoryTable:', 1)[1].splitlines():
        s = line.split('@', 1)[0].strip()
        if re.fullmatch(r'\w+:', s): break
        if not s: continue
        if s.startswith(('.global ', '.balign ')): continue
        require(not s.startswith('.'), 'Unsupported resource directory directive: '+s)
        # Assembly indentation may use tabs between mnemonic and arguments.
        op, body = s.split(None, 1)
        fields = [x.strip() for x in body.split(',')]
        if op == 'resource' and len(fields) == 2: entries.append(fields[1])
        elif op == 'group' and len(fields) >= 2: entries.extend(fields[0]+'_'+x for x in fields[1:])
        elif op == 'tileset' and len(fields) >= 3:
            setname, sheets, *maps = fields
            require(re.fullmatch(r'[A-D]+|-', sheets), 'Unsupported tileset sheet list')
            entries.extend('Field_Map'+m for m in maps); entries.append('Tileset_'+setname+'Palette')
            entries.extend('Tileset_'+setname+'Tiles'+s for s in sheets if s != '-')
        elif op == 'recolor' and len(fields) >= 2:
            entries.extend('Field_Map'+m for m in fields[1:]); entries.append('Tileset_Palette'+fields[0])
        elif op == 'overlays': entries.extend('Resource_Overlay'+x for x in fields)
        elif op == 'unused' and len(fields) == 1:
            n=integer(fields[0]); require(0 <= n <= 10000, 'Invalid unused count'); entries.extend(['0']*n)
        else: raise FormatError('Unknown resource directive: '+s)
    require('Field_Map001' in entries, 'Resource base Field_Map001 absent')
    return entries

def map_rows(text, entries):
    m = re.search(r'\bgMaps\s*\[\s*\]\s*=\s*\{(.*?)\n\s*\};', text, re.S)
    require(m, 'gMaps initializer missing')
    body = re.sub(r'/\*.*?\*/|//[^\n]*', '', m[1], flags=re.S)
    rows = []
    base = entries.index('Field_Map001')
    for line in body.splitlines():
        if not line.strip(): continue
        r = re.fullmatch(r'\s*\{\{([^{}]+)\}\}\s*,?\s*', line)
        require(r, 'Unrecognized gMaps row: '+line)
        offsets = args(r[1]); require(len(offsets)==6, 'Expected six resources per map')
        require(all(0<=base+x<len(entries) for x in offsets), 'Map resource out of bounds')
        rows.append([entries[base+x] for x in offsets])
    require(rows, 'No maps'); return rows

def scene_rows(text, count):
    require('gScenes:' in text, 'Missing gScenes')
    out=defaultdict(list)
    for line in text.split('gScenes:',1)[1].splitlines():
        s=line.split('@',1)[0].strip()
        if not re.match(r'scene\s',s): continue
        f=[v.strip() for v in s.split(None,1)[1].split(',')]
        require(len(f)==5,'Invalid scene row: '+s)
        i=1 if f[4]=='MapIndex_World' else integer(f[4])
        require(0<=i<count,'Scene map index out of range')
        out[i].append(f[0] or '(unnamed scene)')
    return out

def hexcell(s, fill=False):
    p=s.split(':'); require(len(p)==3 if fill else 1<=len(p)<=3,'Bad cell: '+s)
    require(all(HEX.fullmatch(v) for v in p),'Non-hexadecimal cell: '+s)
    vals=[int(v,16) for v in p]+[0]*(3-len(p))
    require(all(0<=v<=lim for v,lim in zip(vals,(65535,255,255))),'Cell out of range: '+s)
    return tuple(vals)

def grid(text):
    lines=text.splitlines(); require(lines,'Missing grid header')
    h=re.fullmatch(r'grid:(\d+)x(\d+)\tat:(\d+),(\d+)\tfill:(\S+)',lines[0])
    require(h,'Unexpected grid header')
    w,hgt,left,top=map(int,h.groups()[:4]); require((w,hgt)==(128,128),'Only 128×128 layered grids supported')
    require(0<=left<=w and 0<=top<=hgt,'Grid offset out of bounds')
    fill=hexcell(h[5],True); cells=[fill]*(w*hgt)
    for y,line in enumerate(lines[1:],top):
        row=line.split(); require(y<hgt and left+len(row)<=w,'Grid row outside bounds')
        for x,t in enumerate(row,left): cells[y*w+x]=hexcell(t)
    resolved=[]; n=0
    for p,b,s in cells:
        if p&4095==4095: p=(p&0xf000)|n; n+=1; require(n<=4095,'Too many placeholders')
        resolved.append((p,b,s))
    return cells,resolved,n


def grid_bytes(cells):
    """Compiler's uncompressed shipped grid: behavior, shape, LE metatile planes."""
    out=bytearray(len(cells)*4); n=len(cells)
    for i,(p,b,z) in enumerate(cells):
        out[i]=b; out[n+i]=z; out[2*n+2*i]=p&255; out[2*n+2*i+1]=p>>8
    return out

def validate_grid_patch(text, original):
    """Check pack/ship metadata against raw encoded cells; never apply pack bytes."""
    rows=list(csv.reader(io.StringIO(text),delimiter='\t'))
    require(len(rows)>=2 and rows[0]==['position','pack','ship','proof'],'Invalid grid packing patch header')
    raw=grid_bytes(original); previous=-1; result=[]
    for r in rows[1:]:
        require(len(r)==4 and r[3].strip(),'Packing patch requires four fields and proof')
        require(re.fullmatch(r'[0-9]+',r[0].strip()),'Invalid patch position')
        at=int(r[0]); pack,ship=integer(r[1]),integer(r[2])
        require(previous<at<len(raw) and 0<=pack<=255 and 0<=ship<=255 and pack!=ship,'Invalid patch row at '+str(at))
        require(raw[at]==ship,f'Packing patch disagrees with grid at byte {at}: expected 0x{ship:02x}, found 0x{raw[at]:02x}')
        n=len(original)
        plane='behavior' if at<n else 'shape' if at<2*n else 'metatile'
        cell=at if at<n else at-n if at<2*n else (at-2*n)//2
        result.append(dict(position=at,plane=plane,grid=[cell%128,cell//128],pack=pack,ship=ship))
        previous=at
    return result

def table(text, types):
    rows=list(csv.reader(io.StringIO(text),delimiter='\t'))
    require(rows and len(rows[0])==len(types),'Invalid table header')
    require([x.split(':')[-1] for x in rows[0]]==types,'Unexpected table field types')
    out=[]
    for row in rows[1:]:
        require(len(row)==len(types),'Incorrect table row width')
        v=[integer(x) for x in row]
        require(all(0<=x<= (65535 if t=='u16' else 255) for x,t in zip(v,types)),'Table value out of range')
        out.append(v)
    require(out,'Empty table'); return out

def animation_inventory(text):
    """Conservative union of all frame source/destination ranges, not a simulator.
    Tile offsets are relative to BG block 1; 0x600 starts the RAM animation sheet.
    Includes paused/unreachable frames deliberately, for future protection.
    """
    source, destination = set(), set()
    frames=0
    for line in text.splitlines():
        f=line.split('\t'); cmd=f[0]
        sizes={'channel':1,'jump':1,'stop':0,'end':0,'frame':4}
        require(cmd in sizes and len(f)==sizes[cmd]+1,'Unsupported animation command: '+line)
        vals=[integer(x) for x in f[1:]]
        require(all(0<=v<=65535 for v in vals),'Animation argument out of range')
        if cmd in ('channel','jump'): require(vals[0]<=255,'Animation opcode argument out of range')
        if cmd=='frame':
            a,n,b,wait=vals
            require(n>0 and a+n<=2048 and b+n<=1536 and not a<1536<a+n,'Animation tile range outside supported memory')
            source.update(range(a,a+n));destination.update(range(b,b+n));frames+=1
    return dict(frameCommands=frames,sourceTiles=sorted(source),destinationTiles=sorted(destination))

def blend_program(text):
    """Decode compiler halfwords and validate jump boundaries."""
    words=[]; starts=set(); counts=defaultdict(int)
    for line in text.splitlines():
        f=line.split('\t'); op=f[0]
        sizes={'control':1,'level':2,'jump':1,'stop':0,'end':0}
        require(op in sizes and len(f)==sizes[op]+1,'Unsupported blend command: '+line)
        vals=[integer(v) for v in f[1:]]
        require(all(0<=v<=65535 for v in vals),'Blend argument out of range')
        starts.add(len(words)); counts[op]+=1
        if op=='control':
            require(vals[0]&0xf000==0x3000,'Invalid blend control word'); words.extend(vals)
        elif op=='level':
            require(vals[0]<0x3000,'Level collides with control/opcode'); words.extend(vals)
        elif op=='jump':
            require(vals[0]<=255,'Invalid blend jump'); words.append(0xfe00|vals[0])
        else: words.append(0xfeff if op=='stop' else 0xffff)
    require(words,'Empty blend script')
    for i in starts:
        v=words[i]
        if 0xfe00<=v<0xfeff: require((v&255)*2 in starts,'Blend jump does not land on a command')
    return words, starts, dict(counts)

def blend_inventory(text):
    """Legacy first-wait inventory; independent of the sampled task clock."""
    words, starts, counts = blend_program(text)
    control=0; alpha=None; brightness=None; pc=0; seen=set(); wait=0; stopped=False
    if words[0]==0xffff: stopped=True
    else:
        while True:
            require(pc in starts,'Blend cursor outside script')
            require(pc not in seen,'Blend script loops without waiting'); seen.add(pc)
            word=words[pc]
            if word==0xffff: pc=0; continue
            if word==0xfeff: stopped=True; break
            if word&0xff00==0xfe00: pc=(word&255)*2; continue
            if word&0xf000==0x3000: control=word; pc+=1; continue
            if control&0xc0==0x40: alpha=word
            else: brightness=word
            wait=words[pc+1]; pc+=2
            if wait: break
    return dict(commands=dict(counts),halfwords=len(words),control=f'0x{control:04x}',effect=('none','alpha','brighten','darken')[(control>>6)&3],firstTargets=[name for b,name in enumerate(('BG0','BG1','BG2','BG3','OBJ','backdrop')) if control&(1<<b)],secondTargets=[name for b,name in enumerate(('BG0','BG1','BG2','BG3','OBJ','backdrop')) if control&(1<<(b+8))],alpha=alpha,brightness=brightness,waitFrames=wait,stopped=stopped)

def blend_timeline(text, ticks):
    """Sample BlendScript_Run from map load, after each task invocation.

    MapGrid_LoadMap clears BLDCNT and blendControl, but does not establish
    BLDALPHA or BLDY here. Keep unwritten levels unknown, independently.
    No scene overrides or transition tasks are executed.
    """
    require(type(ticks) is int and 0 <= ticks <= animation.MAX_TICKS, 'Invalid blend tick')
    words, starts, counts = blend_program(text) if text is not None else ([],set(),{})
    control=0; alpha=None; brightness=None; pc=0; delay=0; writes=0
    active=bool(words and words[0]!=0xffff); stopped=False
    for _ in range(ticks):
        if not active or stopped: break
        seen=set()
        while delay==0:
            require(pc in starts, 'Blend cursor outside script')
            require(pc not in seen, f'Blend script loops without waiting at halfword {pc}')
            seen.add(pc); word=words[pc]
            if word==0xffff: pc=0; continue
            if word==0xfeff: stopped=True; break
            if word&0xff00==0xfe00: pc=(word&255)*2; continue
            if word&0xf000==0x3000:
                control=word; pc+=1
            else:
                if control&0xc0==0x40: alpha=word
                else: brightness=word
                delay=words[pc+1]; pc+=2
            writes+=1
        if delay: delay-=1
    names=('BG0','BG1','BG2','BG3','OBJ','backdrop')
    return dict(ticks=ticks,control=f'0x{control:04x}',effect=('none','alpha','brighten','darken')[(control>>6)&3],
                firstTargets=[n for b,n in enumerate(names) if control&(1<<b)],
                secondTargets=[n for b,n in enumerate(names) if control&(1<<(b+8))],
                alpha=alpha,brightness=brightness,delayRemaining=delay,cursor=pc if active else None,
                active=active,stopped=stopped,registerWrites=writes)


def tile_pixels(art, absolute, entry, overrides=None):
    """Read a tile from loaded map art, applying GBA horizontal/vertical flips."""
    if overrides is not None and absolute-512 in overrides:
        tile=overrides[absolute-512]
        return [tile[(7-y if entry&2048 else y)*8+(7-x if entry&1024 else x)] for y in range(8) for x in range(8)]
    block,t=divmod(absolute,512); width,indices=art[block-1]; cols=width//8
    sx,sy=t%cols*8,t//cols*8
    return [indices[(sy+(7-y if entry&2048 else y))*width+sx+(7-x if entry&1024 else x)] for y in range(8) for x in range(8)]

def initial_blend_preview(layers, state, size):
    """Composite a supplied blend state, map-only. Black backdrop is an assumption.
    Layer records are (BG name, RGBA known pixels, L unknown mask), front first.
    Never promotes a partial source render to clean.
    """
    zero=Image.new('L',size,0); full=Image.new('L',size,255)
    union=ImageChops.lighter; intersect=ImageChops.darker; minus=ImageChops.subtract
    first=zero.copy(); second=zero.copy(); first_target=zero.copy()
    unknown_first=zero.copy(); unknown_second=zero.copy()
    top_masks={}; second_masks={}; colors={}
    effect=state['effect'] if state else 'none'
    targets=set(state['firstTargets']) if state else set()
    targets2=set(state['secondTargets']) if state else set()
    raw=Image.new('RGB',size,(0,0,0))
    for name,im,unknown in [*layers,('backdrop',Image.new('RGBA',size,(0,0,0,255)),zero)]:
        opaque=im.getchannel('A'); rgb=im.convert('RGB'); colors[name]=rgb
        unknown_first=union(unknown_first,minus(unknown,first))
        if effect=='alpha':
            unknown_second=union(unknown_second,intersect(minus(unknown,second),first_target))
        tm=minus(opaque,first); sm=intersect(minus(opaque,second),first)
        top_masks[name]=tm;second_masks[name]=sm
        raw.paste(rgb,(0,0),tm)
        if name in targets: first_target=union(first_target,tm)
        second=union(second,sm);first=union(first,tm)
    def count(mask): return mask.histogram()[255]
    backdrop=top_masks['backdrop'].copy(); applied=zero.copy()
    def expand(v): return (v<<3)|(v>>2)
    if effect=='alpha':
        require(state['alpha'] is not None,'Alpha coefficients unknown in sampled state')
        eva=min(16,state['alpha']&31); evb=min(16,(state['alpha']>>8)&31)
        def alpha_color(a,b):
            # GBA computes sum before truncation; keep quotient and remainder separately.
            def lut(k, remainder): return [((v>>3)*k)%16 if remainder else ((v>>3)*k)//16 for v in range(256)]
            output=[]
            for ac,bc in zip(a.split(),b.split()):
                q=ImageChops.add(ac.point(lut(eva,False)),bc.point(lut(evb,False)))
                r=ImageChops.add(ac.point(lut(eva,True)),bc.point(lut(evb,True))).point([v//16 for v in range(256)])
                output.append(ImageChops.add(q,r).point([expand(min(31,v)) for v in range(256)]))
            return Image.merge('RGB',output)
        for a,tm in top_masks.items():
            if a not in targets: continue
            for b,sm in second_masks.items():
                if b not in targets2: continue
                mask=intersect(tm,sm)
                if mask.getbbox() is None: continue
                raw.paste(alpha_color(colors[a],colors[b]),(0,0),mask);applied=union(applied,mask)
                if b=='backdrop' and evb: backdrop=union(backdrop,mask)
    elif effect in ('brighten','darken'):
        require(state['brightness'] is not None,'Brightness coefficient unknown in sampled state')
        k=min(16,state['brightness']&31)
        lut=[expand((v>>3)+((31-(v>>3))*k)//16 if effect=='brighten' else (v>>3)-((v>>3)*k)//16) for v in range(256)]
        raw.paste(raw.point(lut*3),(0,0),first_target);applied=first_target
    uncertain=union(unknown_first,unknown_second)
    return raw.convert('RGBA'),dict(effect=effect,appliedPixels=count(applied),unknownTopPixels=count(unknown_first),unknownSecondCandidatePixels=count(unknown_second),potentialUnknownPixels=count(uncertain),assumedBackdropPixels=count(backdrop),assumption='Black backdrop; no BG0, OBJ, windows, animation, scroll or scene overrides. Unknown source pixels omitted; uncertainty is conservative.')

class Project:
    def __init__(self, root):
        self.root=Path(root).resolve(strict=True)
        self.entries=directory(self.read(SRC+'/system/resource/directory.s'))
        self.rows=map_rows(self.read(SRC+'/field/maps.c'),self.entries)
        self.scenes=scene_rows(self.read(SRC+'/field/scenes.s'),len(self.rows))
        self.labels={}; self.headers={}; self.errors={}; self.users=defaultdict(set)
        for path in sorted(self.path(MAP).rglob('map.s')):
            rel=path.relative_to(self.root).as_posix()
            try:
                raw=self.read(rel); s=english(raw)
                # Field_* also names local palette/tile assets in custom maps.
                fields=re.findall(r'^(Field_\w+):\s*\nmap_header\s+',s,re.M)
                require(len(fields)<=1, 'Multiple map headers in '+rel)
                require(not any(label in self.headers for label in fields),'Duplicate map label in '+rel)
                # Collect locally: a rejected assembly must not publish partial entries.
                labels={}
                for label, asset in re.findall(r'^(\.?\w+):\s*\n\s*\.incbin\s+"([^"]+)"',s,re.M):
                    if label.startswith('Tileset_') or (label.startswith('Field_') and re.search(r'\.(?:gbapal\.lz|4bpp\.mtf)$',asset)):
                        require(label not in labels,'Duplicate asset label '+label)
                        require(label not in self.labels,'Conflicting asset label '+label)
                        labels[label]=asset
                self.labels.update(labels)
                self.headers.update({label:(rel,s) for label in fields})
            except (OSError,ValueError) as e: self.errors[rel]=str(e)
        for i,row in enumerate(self.rows):
            for label in set(row): self.users[label].add(i)
        # Also track physical files shared by distinct labels and map headers.
        self.physical=defaultdict(set)
        for i,row in enumerate(self.rows):
            for j,label in enumerate(row[1:]):
                if label in self.labels:
                    try: self.physical[self.source(self.labels[label], 'PALETTE' if j==0 else 'TILE')].add(i)
                    except FormatError as e: self.errors[label]=str(e)
            if row[0] in self.headers:
                _,s=self.headers[row[0]]
                for kind,asset in re.findall(r'^\.LField_\w+?_(METATILES|SHAPES|GRID|ANIMATION|BLEND):\s*\n\s*\.incbin\s+"([^"]+)"',s,re.M):
                    try:
                        source=self.source(asset,kind); self.physical[source].add(i)
                        if kind=='GRID':
                            patch=source.removesuffix('.txt')+'_patch.tsv'
                            if self.path(patch).is_file(): self.physical[patch].add(i)
                    except FormatError as e: self.errors[row[0]]=str(e)
    def path(self,rel):
        p=(self.root/rel).resolve(); require(p.is_relative_to(self.root),'Path escapes source root: '+str(rel)); return p
    def read(self,rel): return self.path(rel).read_text(encoding='utf-8')
    def catalog(self):
        return [{'row':i,'label':r[0],'scenes':self.scenes.get(i,[]),'resources':r,'world':i==1,'scenePreviews':scene_preview.choices(self.scenes.get(i,[]))} for i,r in enumerate(self.rows)]
    @staticmethod
    def source(asset,kind):
        suffix={'GRID':r'\.grid\.lz$','METATILES':r'\.delta[012]\.lz$','SHAPES':r'\.table\.lz$','ANIMATION':r'\.script\.lz$','BLEND':r'\.script\.lz$','PALETTE':r'\.gbapal\.lz$','TILE':r'\.4bpp\.mtf$'}[kind]
        ext='.txt' if kind=='GRID' else '.png' if kind in ('PALETTE','TILE') else '.tsv'
        p,n=re.subn(suffix,ext,asset); require(n==1,'Unknown '+kind+' asset: '+asset); return p
    @lru_cache(maxsize=4)
    def load(self,i):
        require(0<=i<len(self.rows),'Unknown map row'); require(i!=1,'World map renderer is deliberately unsupported')
        label,pal,*sheets=self.rows[i]; require(label in self.headers,'No supported assembly header for '+label)
        rel,s=self.headers[label]; h=re.findall(r'^map_header\s+(.+)$',s,re.M); require(len(h)==1,'Expected one English map header')
        hd=args(h[0]); layers=[args(x) for x in re.findall(r'^map_layer\s+(.+)$',s,re.M)]
        require(len(hd)==12 and len(layers)==3 and all(len(x)==8 for x in layers),'Unexpected layer/header layout')
        require(all(0<=p<=3 for p in hd[4:10]),'Unsupported priority or character base')
        require(all(0<=x<=256 for x in hd[:4]) and hd[2]>hd[0] and hd[3]>hd[1],'Bad map bounds')
        bin_matches=re.findall(r'^\.L'+re.escape(label)+r'_(METATILES|SHAPES|GRID|ANIMATION|BLEND):\s*\n\s*\.incbin\s+"([^"]+)"',s,re.M)
        bins=dict(bin_matches)
        require(len(bins)==len(bin_matches),'Duplicate map data reference for '+label)
        require(all(k in bins for k in ('GRID','METATILES','SHAPES')),'Missing map data references')
        grid_path=self.source(bins['GRID'],'GRID')
        original,cells,placeholders=grid(self.read(grid_path))
        patch_path=grid_path.removesuffix('.txt')+'_patch.tsv'
        packing_patch=validate_grid_patch(self.read(patch_path),original) if self.path(patch_path).is_file() else []
        mt=table(self.read(self.source(bins['METATILES'],'METATILES')),['u16']*4)
        shapes=table(self.read(self.source(bins['SHAPES'],'SHAPES')),['u8']*4)
        require(all((p&4095)<len(mt) and z<len(shapes) for p,b,z in cells),'Grid has invalid metatile or shape reference')
        require(pal in self.labels,'Missing palette label '+pal)
        image_paths=[self.source(self.labels[pal],'PALETTE')]
        for sh in sheets[:3]:
            require(sh in self.labels,'Missing tile label '+sh); image_paths.append(self.source(self.labels[sh],'TILE'))
        with Image.open(self.path(image_paths[0])) as im:
            require(im.size==(16,14),'Expected 16×14 palette image'); palette=pixels(im.convert('RGB'))
        art=[]
        for p in image_paths[1:]:
            with Image.open(self.path(p)) as im:
                require(im.mode=='P' and im.width%8==0 and im.height%8==0 and im.width*im.height==32768,'Expected indexed sheet containing 512 8×8 tiles: '+p)
                # Ashfall tools/ags-graphics/graphics.c tiles(): each 4bpp pixel is masked with 15.
                pix=[v & 15 for v in pixels(im)]; art.append((im.width,pix))
        warnings=['Source map preview; optional modes sample tileset and blend tasks. No sprites, parallax or story-state changes.','Behavior bytes are raw values, not certified walkability.']
        if any(l[2:6]!=[16,16,0,0] for l in layers): warnings.append('Nonstandard scroll/drift: preview is approximate.')
        markers=[args(x) for x in re.findall(r'^treasure_spot\s+(.+)$',s,re.M)]
        deps={self.source(v,k):sorted(self.physical[self.source(v,k)]) for k,v in bins.items()}
        for p in image_paths: deps[p]=sorted(self.physical[p])
        if sheets[3] in self.labels:
            p=self.source(self.labels[sheets[3]],'TILE'); deps[p]=sorted(self.physical[p])
        issues=[]
        if sheets[3] not in self.labels: issues.append('Animation sheet label unresolved: '+sheets[3])
        if packing_patch:
            deps[patch_path]=sorted(self.physical[patch_path])
            warnings.append(f'{len(packing_patch)} packing-patch bytes verified; these cells require extra care in future edits.')
        for p in sorted(deps):
            if not self.path(p).is_file(): issues.append('Missing referenced dependency: '+p)
        anim=None; anim_text=None; ram_path=None
        if sheets[3] in self.labels: ram_path=self.source(self.labels[sheets[3]],'TILE')
        if 'ANIMATION' in bins:
            path=self.source(bins['ANIMATION'],'ANIMATION')
            if self.path(path).is_file():
                try:
                    anim_text=self.read(path); anim=animation_inventory(anim_text)
                except (ValueError,OSError) as e: issues.append('Animation inventory unavailable: '+str(e))
        else: anim=dict(frameCommands=0,sourceTiles=[],destinationTiles=[])
        blend=None; blend_text=None
        if 'BLEND' in bins:
            path=self.source(bins['BLEND'],'BLEND')
            if self.path(path).is_file():
                try:
                    blend_text=self.read(path); blend=blend_inventory(blend_text)
                except (ValueError,OSError) as e: issues.append('Blend inventory unavailable: '+str(e))
        return dict(animText=anim_text,ramPath=ram_path,blendText=blend_text,blendExpected='BLEND' in bins,blendInventory=blend,animationInventory=anim,row=i,label=label,scenes=self.scenes.get(i,[]),header=hd,layers=layers,cells=cells,original=original,mt=mt,shapes=shapes,palette=palette,art=art,placeholders=placeholders,markers=markers,warnings=warnings,issues=issues,dependencies=deps,assembly=rel,packingPatch=packing_patch)
    def render(self,i,selected=None):
        im,missing,_=self.render_detailed(i,selected); return im,missing
    def animation_state(self,i,ticks):
        return self.animation_state_for(self.load(i),ticks)
    def animation_state_for(self,d,ticks):
        """Use the supplied generated/source scene, not its donor map row."""
        require(type(ticks) is int and 0<=ticks<=animation.MAX_TICKS,'Invalid animation tick')
        if d['animText'] is None:
            require(d['animationInventory'] is not None,'Animation script unavailable')
            return {},dict(ticks=ticks,channels=0,pausedChannels=[],frameCopies=0,writtenTiles=0,changedTiles=0,channelState=[])
        ram=None
        if d['ramPath'] and self.path(d['ramPath']).is_file():
            with Image.open(self.path(d['ramPath'])) as im:
                require(im.mode=='P' and im.width%8==0 and im.height%8==0 and im.width*im.height==32768,'Invalid animation RAM sheet')
                ram=(im.width,[v&15 for v in pixels(im)])
        return animation.simulate(d['animText'],d['art'],ram,ticks)
    def blend_state(self,i,ticks):
        d=self.load(i)
        require(not d['blendExpected'] or d['blendInventory'] is not None,'Blend script unavailable or invalid')
        return blend_timeline(d['blendText'],ticks)
    @lru_cache(maxsize=1)
    def window_reference(self):
        return window_reference.load(self)
    def render_detailed(self,i,selected=None,blend_report=None,animation_ticks=None,animation_report=None,dynamic_blend=False,reference_report=None,scene_data=None):
        d=self.load(i) if scene_data is None else scene_data; hd=d['header']; w=(hd[2]-hd[0])*8; h=(hd[3]-hd[1])*8
        require(not dynamic_blend or blend_report is not None,'Dynamic blend requires a blend report')
        if dynamic_blend and animation_ticks is None: animation_ticks=0
        if dynamic_blend:
            require(not d['blendExpected'] or d['blendInventory'] is not None,'Blend script unavailable or invalid')
            blend_state=blend_timeline(d['blendText'],animation_ticks)
        else:
            blend_state=d['blendInventory']
        overrides=None
        if animation_ticks is not None:
            overrides,state=self.animation_state_for(d,animation_ticks)
            if animation_report is not None: animation_report.update(state)
        require(reference_report is None or blend_report is None,'Window reference preview is raw only')
        reference=self.window_reference() if reference_report is not None else None
        if reference is not None:
            reference_report.update(reference['metadata'],conditionalOccurrences=0,unavailableOccurrences=0)
            ref_out=Image.new('RGBA',(w,h));ref_cache={}
        blend_layers=[]; require(blend_report is None or selected is None,'Blend preview requires composite layers')
        out=Image.new('RGBA',(w,h)); missing=defaultdict(int); cache={}; index_cache={}; findings={}; anim=d['animationInventory']; destinations=set(anim['destinationTiles']) if anim is not None else None
        # Front-to-back: BG1 (layer 2) wins ties over BG2 and BG3.
        for li in sorted(range(3),key=lambda j:(hd[4+j],-j)):
            if hd[4+li]==0 or (selected is not None and selected!=li): continue
            front=out.getchannel('A'); layer=Image.new('RGBA',(w,h)); unknown=Image.new('L',(w,h)) if blend_report is not None else None; ox,oy=d['layers'][li][:2]; base=hd[7+li]
            if reference is not None: ref_layer=Image.new('RGBA',(w,h))
            # Bounds and offsets are in 8-pixel tiles; retain odd half-metatile offsets.
            start_x,start_y=ox+hd[0],oy+hd[1]
            dx,dy=(start_x%2)*8,(start_y%2)*8
            for y in range((h+dy+15)//16):
                for x in range((w+dx+15)//16):
                    gx=(start_x//2+x)%128; gy=(start_y//2+y)%128
                    n=d['cells'][gy*128+gx][0]&4095
                    for corner,e in enumerate(d['mt'][n]):
                        px0,py0=x*16+corner%2*8-dx,y*16+corner//2*8-dy
                        if px0>=w or py0>=h or px0+8<=0 or py0+8<=0: continue
                        a=base*512+(e&1023); block=a//512; pr=e>>12
                        key=(base,e)
                        if not 1<=block<=3 or pr>=14:
                            # A missing palette has no effect when all visible indexed pixels are zero.
                            # This proves only the static source image, not an animated frame.
                            animated=None if destinations is None else a-512 in destinations
                            if not 1<=block<=3:
                                reason=('window/text tile (0–255)' if a<256 else 'screen-map VRAM (320–511)' if 320<=a<512 else 'other unloaded character memory')
                                classification='unresolved-character-memory'; nonzero=None
                            else:
                                if key not in index_cache: index_cache[key]=tile_pixels(d['art'],a,e,overrides)
                                idx=index_cache[key]
                                nonzero=sum(bool(idx[yy*8+xx]) for yy in range(max(0,-py0),min(8,h-py0)) for xx in range(max(0,-px0),min(8,w-px0)))
                                reason='reserved palette (outside 14 map palettes)'
                                classification='unresolved-reserved-palette' if nonzero else 'transparent-static'
                            # Only a raw, unblended composite can use this occlusion evidence.
                            # Unknown character tiles conservatively treat every in-bounds pixel as unknown.
                            xlo,xhi=max(0,-px0),min(8,w-px0); ylo,yhi=max(0,-py0),min(8,h-py0)
                            covered=pixels(front.crop((px0+xlo,py0+ylo,px0+xhi,py0+yhi)))
                            potential=0; total=0; k=0
                            for yy in range(ylo,yhi):
                                for xx in range(xlo,xhi):
                                    if nonzero is None or idx[yy*8+xx]:
                                        total+=1; potential+=covered[k]!=255
                                    k+=1
                            ident=(classification,li,a,pr)
                            if ident not in findings:
                                findings[ident]=dict(classification=classification,reason=reason,layer=li,absoluteTile=a,palette=pr,animationDestination=animated,occurrences=0,rawCompositePotentialPixels=0,rawCompositeOccludedPixels=0,fullyOccludedOccurrences=0,visibleNonzeroPixels=0 if nonzero is not None else None,example=dict(grid=[gx,gy],pixel=[px0,py0],entry=f'0x{e:04x}'))
                            f=findings[ident]; f['occurrences']+=1
                            if block==0: f['memoryRegion']=window_reference.memory_region(a)
                            elif pr>=14: f['memoryRegion']='window palette bank 15' if pr==15 else 'highlight palette bank 14'
                            f['rawCompositePotentialPixels']+=potential; f['rawCompositeOccludedPixels']+=total-potential
                            if total and not potential: f['fullyOccludedOccurrences']+=1
                            if nonzero is not None: f['visibleNonzeroPixels']+=nonzero
                            if classification!='transparent-static':
                                if reference is not None:
                                    if key not in ref_cache:
                                        ref_cache[key]=window_reference.preview_tile(reference,a,e,d['palette'],idx if 1<=block<=3 else None)
                                    rt=ref_cache[key]
                                    if rt is not None:
                                        ref_layer.paste(rt,(px0,py0));reference_report['conditionalOccurrences']+=1
                                    else: reference_report['unavailableOccurrences']+=1
                                missing[f'char block {block}, palette {pr}']+=1
                                if unknown is not None:
                                    mask=Image.new('L',(8,8),255) if nonzero is None else Image.new('L',(8,8))
                                    if nonzero is not None: mask.putdata([255 if c else 0 for c in idx])
                                    unknown.paste(mask,(px0,py0))
                            continue
                        if key not in cache:
                            px=[(*d['palette'][pr*16+c],255) if c else (0,0,0,0) for c in tile_pixels(d['art'],a,e,overrides)]
                            tile=Image.new('RGBA',(8,8)); tile.putdata(px); cache[key]=tile
                        layer.paste(cache[key],(px0,py0))
                        if reference is not None: ref_layer.paste(cache[key],(px0,py0))
            if reference is not None:
                ref_layer.alpha_composite(ref_out);ref_out=ref_layer
            if unknown is not None: blend_layers.append((f'BG{3-li}',layer.copy(),unknown))
            layer.alpha_composite(out); out=layer
        background=Image.new('RGBA',(w,h),(0,0,0,255)); background.alpha_composite(out)
        if reference is not None:
            background=Image.new('RGBA',(w,h),(0,0,0,255));background.alpha_composite(ref_out)
        if blend_report is not None:
            background,diagnostic=initial_blend_preview(blend_layers,blend_state,(w,h)); blend_report.update(diagnostic)
            if dynamic_blend:
                blend_report.update(state=blend_state,mode='synchronized',assumption='Black backdrop; no BG0, OBJ, windows, scroll, transitions or scene overrides. Tile and blend tasks sampled at the same tick. Unknown source pixels omitted; uncertainty is conservative.')
        return background,dict(missing),list(findings.values())
    def camera_preview(self,i,focus_x,focus_y,height=0,camera_ticks=0,task_ticks=0):
        d=self.load(i); hd=d['header']; state=camera.camera_state(hd,d['layers'],focus_x,focus_y,height,camera_ticks)
        overrides,anim=self.animation_state(i,task_ticks); blend=self.blend_state(i,task_ticks)
        size=(camera.WIDTH,camera.HEIGHT); layers=[]; missing=defaultdict(int); cache={}; findings=[]
        for li in sorted(range(3),key=lambda j:(hd[4+j],-j)):
            if not hd[4+li]: continue
            record=state['layers'][li]; im=Image.new('RGBA',size); unknown=Image.new('L',size); base=hd[7+li]; stale=0; uninitialized=0
            for x,y,source,expected in camera.visible_tiles(record):
                if source is None:
                    uninitialized+=1; unknown.paste(255,(x,y,x+8,y+8)); missing['uninitialized screen-map entry']+=1; continue
                if source!=expected: stale+=1
                gx,gy=source; n=d['cells'][(gy//2)*128+gx//2][0]&4095; e=d['mt'][n][(gy%2)*2+gx%2]; a=base*512+(e&1023); pr=e>>12; key=(base,e)
                if key not in cache:
                    idx=tile_pixels(d['art'],a,e,overrides) if 512<=a<2048 else None
                    tile=Image.new('RGBA',(8,8)); mask=Image.new('L',(8,8))
                    if idx is None: mask.paste(255,(0,0,8,8))
                    elif pr>=14: mask.putdata([255 if c else 0 for c in idx])
                    else: tile.putdata([(*d['palette'][pr*16+c],255) if c else (0,0,0,0) for c in idx])
                    cache[key]=(tile,mask)
                tile,mask=cache[key]; im.paste(tile,(x,y)); unknown.paste(mask,(x,y))
                if mask.getbbox(): missing[f'char block {a//512}, palette {pr}']+=1
            findings.append(dict(layer=li,staleTileOccurrences=stale,uninitializedTileOccurrences=uninitialized))
            layers.append((f'BG{3-li}',im,unknown))
        image,diagnostic=initial_blend_preview(layers,blend,size)
        report={k:v for k,v in state.items() if k!='layers'};report['layers']=[{k:v for k,v in l.items() if k!='ring'} for l in state['layers']];report.update(screenMapDiagnostics=findings,animation=anim,blend=blend,composite=diagnostic,assumption='Fixed followed point; tick 0 after SetCameraCenter plus immediate UpdateLayerScroll. Separate task tick for tile/blend. No scene overrides, shake, sprites, windows, actual backdrop or preexisting screen-map contents. Stale screen slots preserved.')
        return image,dict(missing),report
    @lru_cache(maxsize=1)
    def terrain_tables(self):
        return terrain.tables(self.read(SRC+'/field/curve_data.c'))
    def terrain_preview(self,i,li,ground=0,mode='height'):
        require(-1024<=ground<=2040,'Actor ground height out of range')
        return terrain.render(self.load(i),self.terrain_tables(),li,ground*terrain.Q,mode)
    def inspect_terrain(self,i,li,x,z,ground=0):
        require(-1024<=ground<=2040,'Actor ground height out of range')
        d=self.load(i);x0,z0,x1,z1=terrain.bounds(d)
        require(0<=x<x1-x0 and 0<=z<z1-z0,'Pixel outside terrain display bounds')
        return terrain.point(d,self.terrain_tables(),li,x+x0,z+z0,ground*terrain.Q)
    def inspect_camera(self,i,li,x,y,focus_x,focus_y,height=0,camera_ticks=0):
        require(li in range(3) and 0<=x<camera.WIDTH and 0<=y<camera.HEIGHT,'Invalid camera pixel or layer')
        d=self.load(i);state=camera.camera_state(d['header'],d['layers'],focus_x,focus_y,height,camera_ticks);layer=state['layers'][li]
        require(layer['enabled'],'Layer disabled');source=camera.source_at(layer,x,y)
        require(source is not None,'Screen-map entry not initialized by modeled camera')
        tx,ty=source;gx,gy=tx//2,ty//2;p,b,z=d['cells'][gy*128+gx];return dict(grid=[gx,gy],sourceTile=[tx,ty],metatile=p&4095,flags=f'0x{p>>12:x}',behavior=f'0x{b:02x}',shape=z,shapeDefinition=d['shapes'][z],entry=f'0x{d["mt"][p&4095][(ty%2)*2+tx%2]:04x}',cameraPixel=[x,y],raw=':'.join(f'{v:x}' for v in d['original'][gy*128+gx]))
    def inspect(self,i,li,x,y,pixel=False,scene_data=None):
        d=self.load(i) if scene_data is None else scene_data; hd=d['header']; require(li in range(3),'Invalid layer')
        if not pixel: x,y=x*16,y*16
        require(0<=x<(hd[2]-hd[0])*8 and 0<=y<(hd[3]-hd[1])*8,'Cell outside layer')
        ox,oy=d['layers'][li][:2]; gx=((ox+hd[0])*8+x)//16%128; gy=((oy+hd[1])*8+y)//16%128
        raw=d['original'][gy*128+gx]; p,b,z=d['cells'][gy*128+gx]; shape=d['shapes'][z]
        affected=[r for r in d['packingPatch'] if r['grid']==[gx,gy]]
        return dict(grid=[gx,gy],packingPatch=affected,raw=':'.join(f'{v:x}' for v in raw),metatile=p&4095,flags=f'0x{p>>12:x}',behavior=f'0x{b:02x}',shape=z,shapeDefinition=shape,entries=[f'0x{v:04x}' for v in d['mt'][p&4095]],marker=[m for m in d['markers'] if m[:2]==[gx,gy]])

def serve(project,port):
    token=secrets.token_urlsafe(24)
    html=Path(__file__).with_name('index.html').read_text(encoding='utf-8')
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*a): pass
        def send(self,body,status=200,kind='application/json'):
            if not isinstance(body,bytes): body=json.dumps(body).encode()
            self.send_response(status); self.send_header('Content-Type',kind); self.send_header('Content-Length',str(len(body))); self.send_header('Cache-Control','no-store'); self.send_header('X-Content-Type-Options','nosniff'); self.send_header('Referrer-Policy','no-referrer'); self.end_headers(); self.wfile.write(body)
        def do_POST(self): self.send({'error':'Read-only: write operations disabled'},405)
        do_PUT=do_PATCH=do_DELETE=do_POST
        def do_GET(self):
            try:
                require(self.headers.get('Host')==f'127.0.0.1:{self.server.server_port}','Invalid Host')
                u=urlsplit(self.path); q=parse_qs(u.query); require(secrets.compare_digest(q.get('token',[''])[0],token),'Invalid session token')
                if u.path=='/': return self.send(html.encode(),kind='text/html; charset=utf-8')
                if u.path=='/api/catalog': return self.send({'maps':project.catalog(),'assemblyDiagnostics':project.errors})
                m=re.fullmatch(r'/api/(map|image|cell)/(\d+)',u.path)
                if not m: return self.send({'error':'Unknown route'},404)
                i=int(m[2]); d=project.load(i); li=int(q.get('layer',['0'])[0]);
                camera_mode=q.get('camera',['0'])[0];require(camera_mode in ('0','1'),'Invalid camera mode')
                terrain_mode=q.get('terrain',[''])[0]
                scenario=q.get('scenario',[''])[0]
                if scenario:
                    require(camera_mode=='0' and q.get('blend',['0'])[0]=='0' and q.get('windowReference',['0'])[0]=='0' and 'tick' not in q,'Scene preview cannot combine with graphical task modes')
                    require(terrain_mode in ('','height','collision'),'Invalid scene terrain mode')
                    ds,report=scene_preview.apply(project,d,scenario,int(q.get('sceneFrame',['0'])[0]))
                    ground=int(q.get('ground',['0'])[0]);require(-1024<=ground<=2040,'Actor ground height out of range')
                    if m[1]=='cell':
                        x,y=int(q['x'][0]),int(q['y'][0])
                        if terrain_mode:
                            x0,y0,x1,y1=terrain.bounds(ds);require(0<=x<x1-x0 and 0<=y<y1-y0,'Pixel outside terrain display bounds')
                            point=terrain.point(ds,project.terrain_tables(),li,x+x0,y+y0,ground*terrain.Q)
                            return self.send(dict(point,scenePreview=report))
                        point=project.inspect(i,li,x,y,pixel=q.get('pixel',['0'])[0]=='1',scene_data=ds)
                        gx,gy=point['grid'];point['initialResolvedCell']=d['cells'][gy*128+gx];point['scenarioResolvedCell']=ds['cells'][gy*128+gx]
                        return self.send(dict(point,scenePreview=report))
                    if terrain_mode:
                        img,tr=terrain.render(ds,project.terrain_tables(),li,ground*terrain.Q,terrain_mode);missing={};findings=[]
                    else:
                        require(li==-1 or li in range(3),'Invalid layer');img,missing,findings=project.render_detailed(i,None if li==-1 else li,scene_data=ds);tr=None
                    if m[1]=='image':
                        buf=io.BytesIO();img.save(buf,format='PNG');return self.send(buf.getvalue(),kind='image/png')
                    return self.send({k:d[k] for k in ('label','scenes','header','layers','placeholders','markers','issues','dependencies','assembly','packingPatch')}|{'width':img.width,'height':img.height,'missing':missing,'terrainPreview':tr,'graphicsDiagnostics':findings,'scenePreview':report,'warnings':[report['assumption'],*d['warnings']]})
                if terrain_mode:
                    require(terrain_mode in ('height','collision') and camera_mode=='0' and q.get('blend',['0'])[0]=='0' and q.get('windowReference',['0'])[0]=='0' and 'tick' not in q,'Terrain mode cannot combine with graphical modes')
                    ground=int(q.get('ground',['0'])[0])
                    if m[1]=='cell':return self.send(project.inspect_terrain(i,li,int(q['x'][0]),int(q['y'][0]),ground))
                    img,report=project.terrain_preview(i,li,ground,terrain_mode)
                    if m[1]=='image':
                        buf=io.BytesIO();img.save(buf,format='PNG');return self.send(buf.getvalue(),kind='image/png')
                    return self.send({k:d[k] for k in ('label','scenes','header','layers','placeholders','markers','issues','dependencies','assembly','packingPatch')}|{'width':img.width,'height':img.height,'missing':{},'terrainPreview':report,'warnings':['Terrain only, not a gameplay walkability map. '+report['assumption'],'Color legend: collision green=step allowed, amber=too high, blue=too low, red=wall, gray=outside known grid; height grayscale dark=low, light=high.']})

                if camera_mode=='1':
                    require(q.get('blend',['0'])[0]=='0' and q.get('windowReference',['0'])[0]=='0','Camera mode has its own synchronized composite')
                    cx=int(q.get('focusX',[str(d['header'][0]*8+120)])[0]);cy=int(q.get('focusY',[str(d['header'][1]*8+96)])[0]);ch=int(q.get('height',['0'])[0]);ct=int(q.get('cameraTick',['0'])[0]);tt=int(q.get('tick',['0'])[0])
                    if m[1]=='cell':return self.send(project.inspect_camera(i,li,int(q['x'][0]),int(q['y'][0]),cx,cy,ch,ct))
                    img,missing,report=project.camera_preview(i,cx,cy,ch,ct,tt)
                    if m[1]=='image':
                        buf=io.BytesIO();img.save(buf,format='PNG');return self.send(buf.getvalue(),kind='image/png')
                    return self.send({k:d[k] for k in ('label','scenes','header','layers','placeholders','markers','warnings','issues','dependencies','assembly','packingPatch')}|{'width':img.width,'height':img.height,'missing':missing,'cameraPreview':report,'animationInventory':d['animationInventory'],'blendInventory':d['blendInventory'],'warnings':[w for w in d['warnings'] if not w.startswith(('Source map preview;','Nonstandard scroll/drift:'))]+['Fixed-focus camera experiment; no scene overrides, sprites, shake, or prior VRAM history.']})
                if m[1]=='cell': return self.send(project.inspect(i,li,int(q['x'][0]),int(q['y'][0]),pixel=q.get('pixel',['0'])[0]=='1'))
                selected=None if li==-1 else li; require(selected is None or selected in range(3),'Invalid layer')
                mode=q.get('blend',['0'])[0]; require(mode in ('0','1','2'),'Invalid blend mode'); blend_report={} if mode!='0' else None
                tick=q.get('tick',[None])[0]; tick=int(tick) if tick is not None else (0 if mode=='2' else None); animation_report={} if tick is not None else None
                ref=q.get('windowReference',['0'])[0];require(ref in ('0','1'),'Invalid window reference mode');reference_report={} if ref=='1' else None
                img,missing,findings=project.render_detailed(i,selected,blend_report,tick,animation_report,dynamic_blend=mode=='2',reference_report=reference_report)
                if m[1]=='image':
                    buf=io.BytesIO(); img.save(buf,format='PNG'); return self.send(buf.getvalue(),kind='image/png')
                return self.send({k:d[k] for k in ('label','scenes','header','layers','placeholders','markers','warnings','issues','dependencies','assembly','packingPatch')}|{'width':img.width,'height':img.height,'missing':missing,'graphicsDiagnostics':findings,'animationInventory':d['animationInventory'],'blendInventory':d['blendInventory'],'initialBlendPreview':blend_report if mode=='1' else None,'dynamicBlendPreview':blend_report if mode=='2' else None,'animationPreview':animation_report,'windowReferencePreview':reference_report})
            except (ValueError,OSError,KeyError,IndexError) as e: self.send({'error':str(e)},409)
    with ThreadingHTTPServer(('127.0.0.1',port),Handler) as server:
        print(f'Open http://127.0.0.1:{server.server_port}/?token={token}\nRead-only. Ctrl+C stops the viewer.',flush=True)
        try: server.serve_forever()
        except KeyboardInterrupt: pass

def source_hashes(project):
    # Include every file under games/tbs, without following directory symlinks.
    base=project.path('games/tbs'); out={}
    for p in sorted(base.rglob('*')):
        if p.is_symlink():
            require(p.resolve().is_relative_to(project.root),'Source symlink escapes checkout: '+str(p))
        if p.is_file():
            with p.open('rb') as f: out[p.relative_to(project.root).as_posix()]=hashlib.file_digest(f,'sha256').hexdigest() if hasattr(hashlib,'file_digest') else hashlib.sha256(f.read()).hexdigest()
    return out

def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('root',help='Local Ashfall checkout (not modified)'); ap.add_argument('--port',type=int,default=8766); ap.add_argument('--initial-blend',action='store_true',help='Audit optional initial blend preview'); ap.add_argument('--audit',action='store_true',help='Render each registry row and report errors, without opening server'); ap.add_argument('--verify-readonly',action='store_true',help='Hash games/tbs before and after audit (may be slow)'); ap.add_argument('--report',type=Path,help='Save audit JSON to a NEW file outside the checkout'); ap.add_argument('--expect-rows',type=int,help='Fail audit if registry row count differs from expected'); ap.add_argument('--expect-rift',action='store_true',help='Require all eight known Umbral Rift scenes in the audit'); a=ap.parse_args()
    try:
        require(not Path(__file__).resolve().is_relative_to(Path(a.root).resolve()),'Keep the viewer outside the source checkout')
        require(not a.initial_blend or a.audit,'--initial-blend requires --audit')
        require(not a.verify_readonly or a.audit,'--verify-readonly requires --audit')
        require(a.report is None or a.audit,'--report requires --audit')
        require((a.expect_rows is None and not a.expect_rift) or a.audit,'Coverage expectations require --audit')
        if a.report is not None:
            a.report=a.report.resolve(); require(not a.report.is_relative_to(Path(a.root).resolve()),'Report must be outside the checkout')
            require(not a.report.exists(),'Report already exists; choose a new filename')
        # Hash before project parsing as well as rendering.
        if a.verify_readonly:
            class SourceRoot:
                root=Path(a.root).resolve(strict=True)
                path=Project.path
            before=source_hashes(SourceRoot())
        p=Project(a.root)
        if a.audit:
            results=[]
            coverage=[]
            if a.expect_rows is not None and len(p.rows)!=a.expect_rows:
                coverage.append(f'Expected {a.expect_rows} resource rows, found {len(p.rows)}')
            if a.expect_rift:
                wanted={'Umbral'+name for name in ('Throne','Fountain','Maze','Memory','Causeway','Beacon','Crossbone','Ritual')}
                found={name for row in p.catalog() for name in row['scenes']}
                if wanted-found: coverage.append('Missing Rift scenes: '+', '.join(sorted(wanted-found)))
            for row in p.catalog():
                i=row['row']
                if row['world']:
                    results.append({'row':i,'label':row['label'],'status':'excluded','reason':'World map not implemented'}); continue
                try:
                    blend_report={} if a.initial_blend else None; im,missing,findings=p.render_detailed(i,blend_report=blend_report); data=p.load(i); results.append({'row':i,'label':row['label'],'scenes':row['scenes'],'status':'partial' if missing or data['issues'] else 'static-rendered','size':im.size,'unresolved':missing,'graphicsDiagnostics':findings,'animationInventory':data['animationInventory'],'blendInventory':data['blendInventory'],'initialBlendPreview':blend_report,'packingPatchBytes':len(data['packingPatch']),'warnings':data['warnings'],'issues':data['issues']})
                except (ValueError,OSError,IndexError,KeyError) as e: results.append({'row':i,'label':row['label'],'status':'error','scenes':row['scenes'],'error':str(e)})
            report={'coverage':{'resourceRows':len(p.rows),'uniqueMapLabels':len({r[0] for r in p.rows}),'sceneDeclarations':sum(map(len,p.scenes.values())),'expectationFailures':coverage},'registrySHA256':{rel:hashlib.sha256(p.path(rel).read_bytes()).hexdigest() for rel in (SRC+'/field/maps.c',SRC+'/field/scenes.s',SRC+'/system/resource/directory.s')},'assemblyDiagnostics':p.errors,'results':results,'counts':{status:sum(r['status']==status for r in results) for status in ('excluded','static-rendered','partial','error')}}
            changed=[]
            if a.verify_readonly:
                after=source_hashes(p); changed=sorted(k for k in before.keys()|after.keys() if before.get(k)!=after.get(k))
                report['sourceHashCheck']={'scope':'games/tbs','filesBefore':len(before),'filesAfter':len(after),'changed':changed}
            payload=json.dumps(report,indent=2)
            if a.report is not None:
                with a.report.open('x',encoding='utf-8') as f: f.write(payload+'\n')
                print('Audit report: '+str(a.report),file=sys.stderr)
            print(payload); return int(bool(coverage or p.errors or changed or any(x['status'] in ('error','partial') for x in results)))
        serve(p,a.port); return 0
    except (ValueError,OSError) as e: print('Unable to open project: '+str(e),file=sys.stderr); return 1

if __name__=='__main__': raise SystemExit(main())
