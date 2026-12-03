"""Bounded 4bpp tileset-task simulator for map source previews.
Based on Ashfall tile_animation.c and tools/ags-graphics/tables.c.
No scene overrides, task scheduling relative to gameplay, or writes to source.
"""
MAX_TICKS = 600

def program(text):
    words=[]; commands={}
    for line in text.splitlines():
        op,*fields=line.split('\t'); vals=[int(v,0) for v in fields]
        widths={'channel':1,'frame':4,'jump':1,'stop':0,'end':0}
        if op not in widths or len(vals)!=widths[op]: raise ValueError('Invalid animation command: '+line)
        if any(not 0<=v<=65535 for v in vals): raise ValueError('Animation operand out of range')
        if op in ('channel','jump') and vals[0]>255: raise ValueError('Animation opcode operand out of range')
        if op=='frame':
            a,n,b,w=vals
            if not (n>0 and a+n<=2048 and b+n<=1536 and not a<1536<a+n): raise ValueError('Animation tile range out of bounds')
            encoded=vals
        else: encoded=[{'channel':0xfd00,'jump':0xfe00,'stop':0xfeff,'end':0xffff}[op]|(vals[0] if vals else 0)]
        commands[len(words)]=(op,vals); words.extend(encoded)
    if not words or words[-1]!=0xffff: raise ValueError('Missing terminal animation marker')
    channels={}; scan_end=None
    # Engine scans each halfword until the first end marker, even operands.
    for pc,w in enumerate(words):
        if w==0xffff:
            scan_end=pc
            break
        if w&0xff00==0xfd00:
            if commands.get(pc,('',[]))[0]!='channel': raise ValueError('Channel marker inside operand')
            channels[w&15]=(pc+1,bool(w&0x80))
    return commands,channels,scan_end, len(words)

def sheet_tiles(sheet):
    width,indices=sheet; cols=width//8
    return [bytes(indices[(t//cols*8+y)*width+t%cols*8+x] for y in range(8) for x in range(8)) for t in range(512)]

def simulate(text, art, ram_sheet, ticks):
    if type(ticks) is not int or not 0<=ticks<=MAX_TICKS: raise ValueError(f'Animation ticks must be 0–{MAX_TICKS}')
    commands,channels,scan_end,word_count=program(text)
    # Mutable VRAM, immutable RAM sheet. Each copy reads the current VRAM,
    # not the original PNG. Tiles are aligned, so ascending tile copies
    # also preserve forward DMA semantics when ranges overlap.
    original=[t for sheet in art for t in sheet_tiles(sheet)]
    vram=original.copy(); ram=sheet_tiles(ram_sheet) if ram_sheet is not None else None
    state={i:[start,start,0,paused] for i,(start,paused) in channels.items()}
    copies=0; written=set()
    for _ in range(ticks):
        for i in sorted(state):
            c=state[i]; start,pc,timer,paused=c
            if paused: continue
            seen=set()
            while timer==0:
                if pc in seen: raise ValueError(f'Animation channel {i}: zero-wait loop at halfword {pc}')
                seen.add(pc)
                if pc not in commands: raise ValueError(f'Animation channel {i}: cursor not on command boundary: {pc}')
                op,v=commands[pc]
                if op=='end': pc=start; continue
                if op=='stop' or (op=='jump' and v[0]==255): break
                if op=='jump': pc=start+v[0]*2; continue
                if op!='frame': raise ValueError(f'Animation channel {i}: reached channel marker')
                a,n,b,timer=v
                if a>=1536 and ram is None: raise ValueError('Animation RAM sheet missing')
                for k in range(n): vram[b+k]=ram[a+k-1536] if a>=1536 else vram[a+k]
                written.update(range(b,b+n)); copies+=1; pc+=4
            # On a copy with nonzero wait, the same task invocation decrements it.
            if timer: timer-=1
            c[:]=[start,pc,timer,paused]
    changed={j:t for j,t in enumerate(vram) if t!=original[j]}
    return changed,dict(ticks=ticks,channelScanEnd=scan_end,earlyScanEnd=scan_end!=word_count-1,channels=len(state),pausedChannels=[i for i,c in sorted(state.items()) if c[3]],frameCopies=copies,writtenTiles=len(written),changedTiles=len(changed),channelState=[dict(channel=i,start=c[0],cursor=c[1],timer=c[2],paused=c[3]) for i,c in sorted(state.items())])
