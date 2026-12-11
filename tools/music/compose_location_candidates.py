#!/usr/bin/env python3
"""Original, uninstalled Ashfall location auditions. Native 96-tick bar format.

Each theme is a 24-bar loop, with individually written melody and harmony.
No song table or map routing is modified. Use ags-music to verify the engine
format before routing an author-approved composition in a future pass.
"""
from pathlib import Path
import argparse
from compose_umbral_rift import Track, BAR, LENGTHS

# (bass, inner voice, arpeggio notes) in MIDI pitch numbers.
BLACKMERE = [
 (43,58,(55,58,62)),(39,58,(51,55,58)),(46,57,(58,62,65)),(38,57,(50,54,57)),
 (43,58,(55,58,62)),(41,57,(53,57,60)),(39,55,(51,55,58)),(38,54,(50,54,57)),
 (36,55,(48,51,55)),(43,58,(55,58,62)),(39,55,(51,55,58)),(41,57,(53,57,60)),
 (36,55,(48,51,55)),(39,58,(51,55,58)),(45,60,(57,60,63)),(38,54,(50,54,57)),
 (43,58,(55,58,62)),(39,55,(51,55,58)),(46,57,(58,62,65)),(41,57,(53,57,60)),
 (36,55,(48,51,55)),(39,58,(51,55,58)),(38,54,(50,54,57)),(38,57,(50,54,57)),
]
VEILREST = [
 (50,66,(62,66,69)),(45,64,(57,61,64)),(47,66,(59,62,66)),(43,62,(55,59,62)),
 (50,66,(62,66,69)),(42,64,(54,57,62)),(40,64,(52,55,59)),(45,64,(57,61,64)),
 (47,66,(59,62,66)),(42,61,(54,57,61)),(43,62,(55,59,62)),(50,66,(62,66,69)),
 (40,64,(52,55,59)),(47,62,(59,62,66)),(43,67,(55,59,62)),(45,64,(57,61,64)),
 (50,66,(62,66,69)),(45,64,(57,61,64)),(47,66,(59,62,66)),(43,62,(55,59,62)),
 (40,64,(52,55,59)),(43,62,(55,59,62)),(45,64,(57,61,64)),(45,61,(57,61,64)),
]
# Melody entries: (offset within bar, pitch, gate ticks). Empty bars let the
# other instruments speak; repeated phrases acquire different answers.
BLACK_LINE = [
 [(12,74,18),(36,72,18),(60,70,30)],[(0,67,42),(54,70,18)],[(0,69,28),(36,65,18),(60,69,24)],[(12,66,60)],
 [(12,74,18),(36,72,18),(60,70,30)],[(0,69,36),(48,65,24)],[(12,67,18),(36,70,18),(60,67,24)],[(0,66,60)],
 [(0,67,24),(36,72,42)],[(12,74,24),(48,70,36)],[(0,67,36),(48,65,24)],[(0,69,60)],
 [(12,72,36),(60,67,24)],[(0,70,18),(24,75,18),(48,74,36)],[(12,72,24),(48,69,36)],[(0,66,48),(60,69,24)],
 [(12,74,18),(36,72,18),(60,70,30)],[(0,67,42),(54,70,18)],[(0,77,24),(36,74,18),(60,69,24)],[(0,72,48)],
 [(12,67,24),(48,72,36)],[(0,70,24),(36,67,36)],[(12,66,36),(60,69,24)],[(0,62,60)],
]
VEIL_LINE = [
 [(0,69,18),(24,71,12),(36,73,28),(72,69,18)],[(0,76,42),(48,73,24)],[(0,74,18),(24,73,18),(48,71,36)],[(0,67,60)],
 [(12,69,12),(24,74,18),(48,76,36)],[(0,78,24),(36,76,18),(60,74,24)],[(0,71,36),(48,67,24)],[(12,69,60)],
 [(0,74,28),(36,78,18),(60,76,24)],[(0,73,48)],[(12,71,18),(36,74,18),(60,79,24)],[(0,78,42),(48,76,24)],
 [(0,76,18),(24,74,18),(48,71,36)],[(12,74,18),(36,78,42)],[(0,79,36),(48,78,18),(72,74,18)],[(0,73,60)],
 [(0,69,18),(24,71,12),(36,73,28),(72,69,18)],[(0,76,42),(48,73,24)],[(0,74,18),(24,78,18),(48,76,36)],[(0,74,60)],
 [(12,71,24),(48,67,36)],[(0,74,36),(48,71,24)],[(0,73,28),(36,71,18),(60,69,24)],[(0,64,48),(72,66,18)],
]
THEMES = {
 'blackmere': ('The Weight of Bread', 72, BLACKMERE, BLACK_LINE),
 'veilrest': ('Where the Hearth Endures', 88, VEILREST, VEIL_LINE),
}
BARS=24
LOOP=BARS*BAR


def compose(name):
    title,bpm,chords,line=THEMES[name]
    tracks=[]
    # Native program IDs are borrowed from the existing original Rift score,
    # not its melody. Each stream has at most one concurrent note.
    configs = [(48,70,64),(48,47,45),(46,60,82),(73,66,64),
               (52 if name=='blackmere' else 8,40,58)]
    for i,(program,vol,pan) in enumerate(configs):
        t=Track(); ch=i
        for cc,val in ((0,0),(91,50),(101,0),(100,0),(6,2),(38,0)):
            t.add(0,bytes([0xB0|ch,cc,val]))
        t.text(0,6,'key_shift 0')
        t.add(0,bytes([0xC0|ch,program]));t.add(0,bytes([0xB0|ch,7,vol]));t.add(0,bytes([0xB0|ch,10,pan]));t.add(0,bytes([0xE0|ch,0,64]))
        if i==0: t.meta(0,0x51,round(240_000_000/bpm).to_bytes(3,'big'))
        t.text(0,6,f'label loop_{i+1}');t.text(0,7,'loopStart')
        for b,(root,inner,arp) in enumerate(chords):
            at=b*BAR
            if i==0:
                if name=='blackmere':
                    t.note(ch,at,root,42,82);t.note(ch,at+54,root,36,64)
                else:
                    t.note(ch,at,root,88,74)
            elif i==1:
                t.note(ch,at,inner,88,67 if b in range(8,16) else 58)
            elif i==2:
                r,third,fifth=arp
                if name=='blackmere':
                    for pos,key,gate,vel in ((0,r,18,73),(30,fifth,12,59),(48,third,18,66),(78,fifth,12,55)):
                        t.note(ch,at+pos,key,gate,vel)
                else:
                    pattern=(r,fifth,third+12,fifth,r+12,fifth,third,fifth) if b%2==0 else (r,third,fifth,third+12,fifth,third,r+12,fifth)
                    for j,key in enumerate(pattern):t.note(ch,at+j*12,key,10,72 if j in (0,4) else 58)
            elif i==3:
                for pos,key,gate in line[b]:t.note(ch,at+pos,key,gate,82 if b in range(8,16) else 76)
            elif name=='blackmere':
                if b in (3,7,8,9,10,11,12,13,14,15,20,21,22):t.note(ch,at+12,arp[2]+12,72,60)
            elif b in (0,4,8,10,12,14,16,20,22):
                t.note(ch,at+48,arp[1]+24,24,64)
        t.text(LOOP,7,'loopEnd');t.text(LOOP,6,f'goto loop_{i+1}');t.text(LOOP,6,'fine');t.meta(LOOP,0x2F,b'')
        tracks.append(t)
    conductor=Track(); names=','.join(f'track_{i}' for i in range(1,len(tracks)+1))
    conductor.text(0,1,'smsh-sequence 1\n'+''.join(f'stream track_{i}\n' for i in range(1,len(tracks)+1))+'align 4 0\n'+f'header ashfall_candidate_{name} block_count=0 priority=0 reverb=178 tone_bank=Sound_BgmVoices tracks={names}\n')
    conductor.meta(0,0x58,bytes([1,2,24,8]));conductor.meta(0,0x2F,b'')
    header=b'MThd'+(6).to_bytes(4,'big')+bytes([0,1])+(len(tracks)+1).to_bytes(2,'big')+BAR.to_bytes(2,'big')
    return header+conductor.chunk()+b''.join(t.chunk() for t in tracks),tracks


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('output',type=Path);args=p.parse_args();args.output.mkdir(parents=True,exist_ok=True)
    for name in THEMES:
        midi,_=compose(name);path=args.output/f'{name}-candidate.mid';path.write_bytes(midi);print(path)
if __name__=='__main__':main()
