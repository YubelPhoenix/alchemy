#!/usr/bin/env python3
"""Nereth's own music, written for the instruments already in the game (docs/nereth-places-and-story.md, "Nereth's music").

Original pieces: nothing here is transcribed. Notes are written at the pitch they SOUND; OFFSET turns them into the sample's own numbers
(measured from the samples: most of the bank sounds an octave above what is written, the basses two octaves below).

THE TUNE that runs through all of it: A D E F, E, and then down a tritone to B flat. It should land on A and doesn't. Weyard's tunes come home; this one stops short.
"""
import re, sys
from compose_umbral_rift import Track, BAR
E8 = 12                                              # an eighth note; BAR is 96 ticks
BELL, GUITAR, BASS, PIZZ, HARP, TIMPANI, STRINGS, CHOIR, HORN, BRASS, OBOE, PICCOLO, FLUTE, PAN = 8, 24, 33, 45, 46, 47, 48, 52, 56, 61, 68, 72, 73, 75
PULSE, PULSE2, PLUCK, DRUMS = 80, 81, 90, 127
OFFSET = {PULSE: 0, PULSE2: 0, PLUCK: 0, DRUMS: 0, BELL: 24, HARP: 24, BASS: -24, TIMPANI: -24, CHOIR: 0}
STEP = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
def pitch(s): m = re.fullmatch(r'([A-G])([b#]?)(\d)', s); return STEP[m[1]]+{'b': -1, '#': 1, '': 0}[m[2]]+12*(int(m[3])+1)
class Song:
    def __init__(s, title, bpm, bars, slot): s.title, s.us, s.bars, s.slot, s.tracks = title, round(240_000_000/bpm), bars, slot, []
    def part(s, program, volume, pan, notes, vibrato=0):
        """notes: (tick, sounding pitch, ticks, velocity)"""
        t = Track(); n = len(s.tracks)+1; assert n <= 10, 'the player has ten tracks'; ch = n-1 if n < 10 else n; end = s.bars*BAR
        for cc, v in ((0, 0), (91, 50), (101, 0), (100, 0), (6, 2), (38, 0)): t.add(0, bytes([0xB0 | ch, cc, v]))
        t.text(0, 6, 'key_shift 0'); t.add(0, bytes([0xC0 | ch, program]))
        for cc, v in ((7, volume), (10, pan)): t.add(0, bytes([0xB0 | ch, cc, v]))
        t.add(0, bytes([0xE0 | ch, 0, 64]))
        if n == 1: t.meta(0, 0x51, s.us.to_bytes(3, 'big'))
        t.text(0, 6, f'label loop_{n}'); t.text(0, 7, 'loopStart')
        for at, p, ln, v in sorted(notes):
            k = p-OFFSET.get(program, 12); assert 20 <= k <= 100 and 0 <= at < end, (program, at/BAR, p)
            t.note(ch, at, k, min(ln, BAR, end-at), max(1, min(127, v)))
        t.text(end, 7, 'loopEnd'); t.text(end, 6, f'goto loop_{n}'); t.text(end, 6, 'fine'); t.meta(end, 0x2F, b''); s.tracks.append(t)
    def bytes(s):
        n = range(1, len(s.tracks)+1); c = Track()
        c.text(0, 1, 'smsh-sequence 1\n'+''.join(f'stream track_{i}\n' for i in n)+f'align 4 0\nheader sound_{s.slot:03d} block_count=0 priority=0 reverb=178 tone_bank=Sound_BgmVoices tracks={",".join(f"track_{i}" for i in n)}\n')
        c.meta(0, 0x58, bytes([1, 2, 24, 8])); c.meta(0, 0x2F, b'')
        return b'MThd'+(6).to_bytes(4, 'big')+bytes([0, 1])+(len(s.tracks)+1).to_bytes(2, 'big')+BAR.to_bytes(2, 'big')+c.chunk()+b''.join(t.chunk() for t in s.tracks)
def line(text, first, vel, gate=.92, up=0, unit=E8):
    """bars split by |, notes as PITCH:eighths, r is a rest; the first note of a bar and long notes lean a little"""
    out = []
    for b, bar in enumerate(text.split('|')):
        at = 0
        for w in bar.split():
            p, d = w.split(':'); d = float(d)
            if p != 'r': out.append((int((first+b)*BAR+at*unit), pitch(p)+up, max(2, int(d*unit*gate)), vel+(5 if at == 0 else 0)+(3 if d >= 4 else 0)))
            at += d
        assert at in (0, BAR/unit), (first+b, bar, at)
    return out
CH = {'Dm': 'D F A', 'Dm9': 'D F E', 'C': 'C E G', 'Bb': 'Bb D F', 'Gm': 'G Bb D', 'F': 'F A C', 'Eb': 'Eb G Bb', 'A': 'A C# E', 'As': 'A D E', 'Fm': 'F Ab C', 'Db': 'Db F Ab', 'Ab': 'Ab C Eb', 'Gb': 'Gb Bb Db', 'Am': 'A C E', 'G': 'G B D', 'E': 'E G# B', 'Em': 'E G B', 'B': 'B D# F#', 'D': 'D F# A', 'C#m': 'C# E G#', 'Cm': 'C Eb G', 'Bbm': 'Bb Db F', 'Ebm': 'Eb Gb Bb', 'F#m': 'F# A C#', 'Bm': 'B D F#', 'C#': 'C# F G#'}
def tones(c): return [pitch(x+'0') % 12 for x in CH[c].split()]
def near(pc, low): return low+(pc-low) % 12

def overworld(slot=31):
    """Under the Pale Moon: walking Nereth. Forty bars, about a minute and forty seconds. D minor, away to F minor, home but not at rest."""
    s = Song('Under the Pale Moon', 94, 40, slot)
    H = ('Dm Dm Bb Gm Dm F Eb A  Dm C Bb F Gm Bb Eb A  Fm Db Ab Eb Fm Db Gb C  Bb C Dm Dm Bb C F A  Dm9 Bb Gm Eb Dm Bb Eb As').split(); assert len(H) == 40
    # the tune
    flute = line('r:2 A4:2 D5:2 E5:2 | F5:5 E5:1 D5:2 | E5:4 Bb4:4 | D5:3 C5:1 Bb4:2 G4:2 | A4:6 r:2 | r:2 A4:2 C5:2 F5:2 | G5:5 F5:1 Eb5:2 | E5:4 C#5:3 r:1', 0, 92)
    flute += line('r:2 A4:2 D5:2 E5:2 | F5:3 G5:1 A5:4 | A5:3 G5:1 F5:2 D5:2 | C5:5 r:1 C5:1 D5:1 | Eb5:3 D5:1 Bb4:4 | r:2 D5:2 F5:2 Bb5:2 | A5:4 G5:2 Eb5:2 | E5:6 r:2', 8, 98)
    flute += line('D6:4 r:4 | r:8 | r:4 F5:2 A5:2 | C6:2 A5:2 F5:4 | r:8 | r:8 | r:4 A5:1 G5:1 F5:2 | E5:4 C#5:4', 24, 78)
    flute += line('r:4 A4:2 D5:2 | E5:8 | r:4 D5:2 Bb4:2 | A4:8 | r:8 | r:8 | r:2 G4:2 Bb4:2 Eb5:2 | E5:8', 32, 84)
    lead = line('r:2 C5:2 F5:2 G5:2 | Ab5:5 G5:1 F5:2 | G5:4 Db5:4 | r:2 Eb5:1 F5:1 G5:2 Bb5:2 | Ab5:4 C6:4 | Bb5:3 Ab5:1 F5:4 | Db5:2 F5:2 Bb5:4 | G5:4 E5:4', 16, 100, .97)
    lead += line('D5:3 F5:1 Bb5:4 | A5:2 G5:2 E5:4 | F5:3 A5:1 D6:4 | C6:2 A5:2 F5:4 | D6:3 C6:1 Bb5:2 F5:2 | G5:3 A5:1 Bb5:2 C6:2 | A5:6 F5:2 | E5:4 C#5:4', 24, 106, .97)
    brass = line('Bb3:3 D4:1 F4:4 | E4:2 C4:2 G4:4 | A3:3 D4:1 F4:4 | F4:2 E4:2 D4:4 | F4:3 F4:1 D4:4 | E4:3 F4:1 G4:2 E4:2 | F4:6 C4:2 | A3:4 A3:4', 24, 90, .9)
    # an answer from far off, an octave under the tune and late
    oboe = line('r:8 | r:8 | r:4 F4:2 D4:2 | Bb3:4 D4:4 | r:4 F4:2 E4:2 | F4:4 A4:4 | r:4 Bb4:2 G4:2 | A4:4 G4:4 | r:4 F4:2 A4:2 | G4:4 E4:4 | r:4 D4:2 F4:2 | A4:4 F4:4 | G4:4 D4:4 | F4:8 | G4:4 Bb4:4 | C#5:4 A4:4', 0, 74)
    oboe += line('r:8 | r:8 | r:8 | r:8 | r:2 F4:2 A4:2 D5:2 | F4:4 Bb4:4 | G4:8 | A4:8', 32, 72)
    oboe += [(at, k, ln, v-14) for at, k, ln, v in lead if at < 24*BAR]                    # with the strings while the tune is away from home
    hi, mid, low, harp, bass, choir, timp, bell = [], [], [], [], [], [], [], []
    for b, c in enumerate(H):
        T = b*BAR; r, t, f = tones(c); sec = b//8
        soft = {0: 0, 1: 6, 2: 10, 3: 14, 4: -6}[sec]
        a, d = near(t, 60), near(f, 64)
        mid.append((T, near(f if sec in (0, 4) else t, 57), BAR-3, 66+soft))
        if sec: hi.append((T, near(r if sec == 4 else f, 62), BAR-3, 62+soft))
        # the ground: long and bare at first, then a walking pulse under everything, as the old overworlds have
        R = near(r, 38)
        if sec in (0, 4): bass += [(T, R, BAR-6, 92)]
        elif sec == 1: bass += [(T, R, 30, 96), (T+36, R, 10, 78), (T+48, near(f, 38), 22, 84), (T+72, R, 22, 80)]
        else: bass += [(T, R, 16, 104), (T+24, R, 8, 82), (T+36, R, 8, 88), (T+48, near(f, 38), 16, 96), (T+72, R, 8, 84), (T+84, R+12 if R < 44 else R, 8, 80)]
        if sec in (2, 3): # low strings in eighths
            for k, (n, v) in enumerate(((r, 92), (r, 64), (f, 74), (r, 66), (r, 84), (r, 64), (f, 76), (t, 70))): low.append((T+k*E8, near(n, 45), 7, v))
        elif sec == 1:
            for k in (0, 3, 4, 6): low.append((T+k*E8, near(r if k != 4 else f, 45), 7, 70))
        order = (0, 1, 2, 3, 4, 3, 2, 1) if sec != 4 else (0, None, 2, None, 4, None, 2, None)
        ar = [near(r, 62)]; ar += [near(t, ar[0]+1), near(f, ar[0]+1)]; ar += [ar[0]+12, near(t, ar[0]+13)]
        if b % 8 or sec: harp += [(T+k*E8, ar[o], 10, (74 if k % 4 == 0 else 60)-(6 if sec == 0 else 0)) for k, o in enumerate(order) if o is not None]
        if sec in (1, 3) or b in (6, 7, 22, 23, 38, 39): choir.append((T, near(t, 58), BAR-3, 62+soft//2))
        if b % 8 == 0: timp += [(T, near(r, 38), 40, 88)]
        elif sec == 0 and b % 2 == 0: timp += [(T, near(r, 38), 40, 58)]
        elif sec in (1, 2): timp += [(T, near(r, 38), 30, 72), (T+60, near(r, 38), 20, 52)]
        elif sec == 3: timp += [(T, near(r, 38), 24, 92), (T+36, near(r, 38), 10, 62), (T+48, near(f, 38), 20, 78), (T+84, near(r, 38), 8, 60)]
        if b in (15, 23, 31): timp += [(T+48+6*k, near(r, 38), 6, 50+6*k) for k in range(8)]
        if b % 4 == 0 and sec != 3: bell += [(T, near(f, 81), 10, 66), (T+6, near(r, 88), 10, 50)]
    bell += line('r:8 | r:4 r:4 | r:8 | r:8 | r:2 A5:2 D6:2 E6:2 | F6:4 E6:4 | Bb5:8 | r:8', 32, 60, .5)
    for p in ((FLUTE, 96, 60, flute), (STRINGS, 112, 64, lead), (STRINGS, 62, 76, hi+mid+low), (BASS, 100, 64, bass), (HARP, 66, 84, harp),
              (OBOE, 62, 36, oboe), (BRASS, 84, 78, brass), (CHOIR, 56, 64, choir)): s.part(*p)
    s.part(TIMPANI, 86, 56, timp); s.part(BELL, 40, 92, bell)
    s.tune, s.chords = flute+lead, H
    return s
def port_veylan(slot=32):
    """A Lamp in the Window: Port Veylan, waiting for its boats. Thirty-two bars. The same tune in A minor, slower; here, where people live, it does come home (bar 4, bar 32)."""
    s = Song('A Lamp in the Window', 78, 32, slot)
    H = ('Am F G C Am F Dm E  Am F G C F C Dm Am  F C Dm Am F G Bb E  Am F G C Dm Am E Am').split(); assert len(H) == 32; s.chords = H
    flute = line('r:2 E4:2 A4:2 B4:2 | C5:5 B4:1 A4:2 | B4:4 F4:4 | E4:6 r:2 | r:2 C5:2 E5:2 D5:2 | C5:3 B4:1 A4:4 | F4:2 A4:2 D5:3 C5:1 | B4:6 r:2', 0, 88)
    flute += line('r:2 E4:2 A4:2 B4:2 | C5:3 D5:1 E5:4 | D5:4 B4:4 | C5:3 B4:1 G4:4 | r:2 A4:2 C5:2 F5:2 | E5:5 D5:1 C5:2 | D5:3 C5:1 A4:2 B4:2 | A4:8', 8, 92)
    flute += line('r:2 E5:2 A5:2 B5:2 | C6:5 B5:1 A5:2 | B5:4 F5:4 | E5:8 | r:2 F5:2 A5:2 G5:2 | E5:4 C5:4 | D5:2 C5:2 B4:4 | A4:8', 24, 90)
    oboe = line('C5:3 A4:1 F4:2 A4:2 | G4:6 r:2 | D5:3 C5:1 A4:2 C5:2 | E4:6 r:2 | C5:2 F5:3 E5:1 C5:2 | D5:3 B4:1 G4:4 | D5:4 F5:4 | E5:4 G#4:4', 16, 92)
    oboe += line('r:4 C4:2 E4:2 | F4:4 A4:4 | G4:4 D4:4 | r:4 C4:4 | A3:4 D4:4 | C4:4 A4:4 | G#4:4 E4:4 | E4:8', 24, 66)
    oboe += line('r:4 C4:2 D4:2 | A4:4 F4:4 | G4:4 G4:4 | E4:4 G4:4 | A4:4 F4:4 | G4:4 E4:4 | F4:4 D4:4 | E4:8', 8, 60)
    pad, guitar, bass, harp, choir, bell = [], [], [], [], [], []
    for b, c in enumerate(H):
        T = b*BAR; r, t, f = tones(c); sec = b//8; g = near(r, 52)
        pick = [g, near(f, g+1), near(t, g+12), near(f, g+13)]; pick.append(near(r, pick[3]+1))
        for k, o in enumerate((0, 1, 2, 3, 4, 3, 2, 1) if b % 4 != 3 else (0, 1, 2, 4, 3, None, 2, None)):
            if o is not None: guitar.append((T+k*E8, pick[o], 14, (80 if k == 0 else 70 if k == 4 else 58)-(4 if sec == 0 else 0)))
        bass += [(T, near(r, 38), 40, 86), (T+48, near(f if b % 2 else r, 38), 36, 72)]
        if sec: pad += [(T, near(t, 55), BAR-3, 58), (T, near(f, 58), BAR-3, 54)]
        if sec == 3 or b in (21, 22, 23): choir.append((T, near(t, 60), BAR-3, 60)); 
        if sec == 3: harp += [(T+k*E8, near((r, f, t)[k % 3], 64+4*k), 10, 58) for k in range(6)]
        if b % 8 in (3, 7): bell += [(T+48, near(r, 84), 8, 52), (T+60, near(f, 84), 8, 46), (T+72, near(t, 88), 8, 42)]
    for p in ((FLUTE, 92, 60, flute), (OBOE, 76, 74, oboe), (GUITAR, 78, 48, guitar), (BASS, 78, 64, bass), (STRINGS, 66, 72, pad), (CHOIR, 54, 60, choir), (HARP, 56, 88, harp), (BELL, 40, 92, bell)): s.part(*p)
    s.tune = flute+[n for n in oboe if 16*BAR <= n[0] < 24*BAR]
    return s
def eldermere(slot=44, helped=False):
    """Eldermere, a farm village in three-four time. Before: "The Second Levy", E minor over a drone; the tune's drop is a tritone, F sharp to C. After the party has helped: "Bread Enough", the same
    notes in E major and quicker, and the same drop is a plain fourth."""
    s = Song('Bread Enough' if helped else 'The Second Levy', (108 if helped else 88)*4/3, 32, slot); S = 16
    H = ('Em Em Am B Em D C B  Em G Am Em C Am B Em  G D Em C G D F B  Em C Am G C D B Em').split()
    if helped: H = [{'Em': 'E', 'Am': 'A', 'G': 'E', 'C': 'C#m', 'F': 'A'}.get(c, c) for c in H]
    s.chords = H
    glad = lambda L: [(a, p+(1 if helped and p % 12 in (7, 0) else 0), l, v) for a, p, l, v in L]
    oboe = glad(line('B4:2 E5:2 F#5:2 | G5:4 F#5:2 | F#5:3 C5:3 | B4:6 | E5:2 G5:2 B5:2 | A5:4 F#5:2 | G5:3 E5:3 | F#5:4 D#5:2', 0, 92, unit=S))
    flute = glad(line('B4:2 E5:2 F#5:2 | G5:4 D5:2 | E5:3 C5:3 | B4:6 | r:2 E5:2 G5:2 | F#5:4 E5:2 | D#5:3 B4:3 | E5:6', 8, 94, unit=S))
    oboe += glad(line('G4:3 E4:3 | D4:4 B4:2 | C5:3 A4:3 | G4:6 | C5:4 E5:2 | A4:4 C5:2 | F#4:3 A4:3 | G4:6', 8, 64, unit=S))
    strings = glad(line('D5:4 B4:2 | A4:3 F#4:3 | G4:4 E4:2 | E4:4 G4:2 | B4:4 D5:2 | F#5:4 E5:2 | C5:3 A4:3 | B4:6', 16, 100, .97, unit=S))
    flute += glad(line('r:6 | r:2 D5:2 A5:2 | B5:6 | r:2 E5:2 C5:2 | r:2 G5:2 B5:2 | A5:6 | r:2 A5:2 C6:2 | B5:3 F#5:3', 16, 70, unit=S))
    flute += glad(line('r:2 E5:2 F#5:2 | G5:4 E5:2 | F#5:3 C5:3 | B4:6 | E5:2 G5:2 C6:2 | A5:4 F#5:2 | F#5:3 D#5:3 | E5:6', 24, 92, unit=S))
    pizz, bass, pad, harp, bell, timp = [], [], [], [], [], []
    for b, c in enumerate(H):
        T = b*BAR; r, t, f = tones(c); sec = b//8
        lo, hi1, hi2 = near(r, 45), near(t, 57), near(f, 59)
        for k in ((1, 2) if not helped else (1, 1.5, 2)): pizz += [(T+int(k*32), hi1, 9, 66 if k != 1.5 else 46), (T+int(k*32), hi2, 9, 60 if k != 1.5 else 42)]
        bass += [(T, near(r, 38), 26 if helped else 60, 92)]+([(T+64, near(f, 38), 18, 74)] if helped or sec == 2 else [])
        if not helped and sec != 2: pad.append((T, near(pitch('E3') % 12, 48), BAR-2, 62))                    # the drone that will not leave
        if sec: pad += [(T, near(t, 57), BAR-3, 58), (T, near(f, 60), BAR-3, 54)]
        if helped or sec == 3: harp += [(T+k*S, near((r, t, f, r, f, t)[k], (62, 65, 67, 72, 67, 65)[k]), 9, 58 if k else 70) for k in range(6)]
        if not helped and b % 4 == 0: timp.append((T, near(r, 38), 40, 66))
        if helped and b % 4 == 3: bell += [(T+32*k, near((f, r, t)[k], 83), 8, 56) for k in range(3)]
    for p in ((OBOE, 90, 60, oboe), (FLUTE, 88, 72, flute), (STRINGS, 100, 58, strings), (PIZZ, 78, 44, pizz), (BASS, 88, 64, bass), (STRINGS, 60, 80, pad), (HARP, 62, 88, harp)): s.part(*p)
    s.part(BELL, 44, 92, bell) if helped else s.part(TIMPANI, 74, 56, timp)
    s.tune = [n for n in oboe if n[0] < 8*BAR]+[n for n in flute if 8*BAR <= n[0] < 16*BAR or n[0] >= 24*BAR]+strings
    return s
def eldermere_helped(slot=45): return eldermere(slot, True)
def caer_vareth(slot=46):
    """Two Seals: the capital, with two men claiming one throne. A slow march in C minor. The horns and the strings have the same tune and will not play it together (bars 9 to 16); the middle
    belongs to the families of the missing; it ends on a question."""
    s = Song('Two Seals', 86, 32, slot)
    H = ('Cm Cm Ab G Cm Fm Db G  Cm Cm Ab Eb Fm Db G G  Ab Eb Fm Cm Ab Bb Cm G  Cm Ab Fm G Cm Db G G').split(); s.chords = H
    horns = line('G3:2 C4:2 D4:2 Eb4:2 | D4:5 C4:1 Bb3:2 | D4:4 Ab3:4 | G3:6 r:2 | C4:2 Eb4:2 G4:4 | Ab4:3 G4:1 F4:4 | F4:2 Eb4:2 Db4:4 | D4:4 B3:4', 0, 100)
    horns += line('G3:2 C4:2 D4:2 Eb4:2 | D4:4 r:4 | r:4 C4:2 Ab3:2 | Bb3:4 G3:4 | Ab3:4 C4:4 | F4:4 Db4:4 | B3:4 D4:4 | G3:8', 8, 96)
    horns += line('C4:4 G3:4 | Ab3:4 Eb4:4 | F4:4 C4:4 | G3:4 D4:4 | C4:4 Eb4:4 | Db4:4 F4:4 | G3:4 F4:4 | D4:4 B3:4', 24, 92)
    strings = line('r:4 G4:2 C5:2 | D5:2 Eb5:2 D5:4 | C5:4 Ab4:4 | G4:2 Bb4:2 Eb5:4 | F5:3 Eb5:1 C5:4 | Ab4:2 Db5:2 F5:4 | D5:4 F5:4 | B4:4 G4:4', 8, 104, .97)
    strings += line('G4:2 C5:2 D5:2 Eb5:2 | C5:3 Eb5:1 Ab5:4 | G5:2 F5:2 C5:4 | D5:4 B4:4 | Eb5:4 G5:4 | F5:3 Eb5:1 Db5:4 | D5:4 Ab4:4 | G4:8', 24, 110, .97)
    flute = line('r:2 C5:2 Eb5:2 Ab5:2 | G5:5 F5:1 Eb5:2 | C5:4 Ab4:4 | G4:6 r:2 | r:2 C5:2 Eb5:2 F5:2 | D5:4 F5:4 | Eb5:3 D5:1 C5:4 | B4:6 r:2', 16, 94)
    low, bass, pad, choir, harp, timp, bell = [], [], [], [], [], [], []
    for b, c in enumerate(H):
        T = b*BAR; r, t, f = tones(c); sec = b//8; R = near(r, 38)
        if sec != 2:
            for k, v in ((0, 84), (3, 62), (4, 78), (6, 66), (7, 60)): low.append((T+k*E8, near(f if k == 4 else r, 45), 7, v))
            bass += [(T, R, 20, 98), (T+36, R, 8, 76), (T+48, near(f, 38), 20, 88), (T+72, R, 16, 80)]
            timp += [(T, R, 20, 82), (T+48, near(f, 38), 14, 64)]+([(T+72, R, 6, 54), (T+84, R, 6, 62)] if b % 2 else [])
        else:
            bass.append((T, R, BAR-6, 86)); harp += [(T+k*E8, near((r, f, t, f, r, f, t, f)[k], (56, 60, 63, 66, 68, 66, 63, 60)[k]), 10, 62 if k % 4 else 74) for k in range(8)]
        pad += [(T, near(t, 55), BAR-3, 60), (T, near(f, 58), BAR-3, 56)]
        if sec in (2, 3): choir.append((T, near(t, 60), BAR-3, 66 if sec == 2 else 72))
        if b % 8 == 0: bell += [(T, near(r, 84), 10, 64), (T+48, near(f, 79), 10, 52)]
    for p in ((BRASS, 96, 76, horns), (STRINGS, 108, 52, strings), (FLUTE, 90, 64, flute), (STRINGS, 62, 72, low+pad), (BASS, 94, 64, bass), (CHOIR, 60, 60, choir), (HARP, 64, 88, harp), (TIMPANI, 86, 56, timp), (BELL, 44, 92, bell)): s.part(*p)
    s.tune = [n for n in horns if n[0] < 8*BAR]+strings+flute
    return s
# The kit: 36 kick, 38 snare, 42 hat, 41 45 48 toms low to high, 49 crash. One letter a sixteenth: K, S, h, capital for a hit that carries, . for nothing.
KIT = {'K': (36, 122), 'k': (36, 96), 'S': (38, 118), 's': (38, 70), 'h': (42, 88), 'L': (41, 112), 'M': (45, 112), 'T': (48, 112), 'X': (49, 112)}
def beat(bars, first=0):
    out = []
    for b, pat in enumerate(bars):
        for lane in pat.split('+'):
            assert len(lane) == 16, lane
            out += [((first+b)*BAR+6*k, KIT[c][0], 6 if c != 'X' else 48, KIT[c][1]) for k, c in enumerate(lane) if c != '.']
    return out
def gallop(bar, root, steps, vel=118):
    """a bass bar: root r, fifth f, octave o, flat seventh v, fourth q, flat second n, tritone x; . is a rest"""
    w = {'r': 0, 'f': 7, 'o': 12, 'v': 10, 'q': 5, 'n': 1, 'x': 6, 't': 3, 'O': 24}
    assert len(steps) == 16
    return [(bar*BAR+6*k, root+w[c], 5, vel if k % 4 == 0 else vel-14) for k, c in enumerate(steps) if c != '.']
def battle(slot=35):
    """No Sun Behind Us: battles in Nereth. D minor at 128, forty bars; the tune at a run, with its wrong note on the strong beat."""
    s = Song('No Sun Behind Us', 128, 40, slot)
    H = ('Dm Dm Dm A  Dm Bb C Dm Dm Bb Eb A  Dm Bb C F Gm Dm Eb A  Bb C Dm Dm Bb C Fm C  Fm Db Eb Ab Fm Db Gb C  Dm Eb Dm A').split(); s.chords = H
    A = line('A4:1 D5:1 E5:1 F5:3 E5:1 D5:1 | E5:3 Bb4:3 D5:2 | E5:1 F5:1 G5:3 E5:1 C5:2 | D5:6 r:2 | A4:1 D5:1 E5:1 F5:3 G5:1 A5:1 | Bb5:3 A5:3 F5:2 | G5:3 F5:1 Eb5:2 Bb4:2 | C#5:4 E5:2 A4:2', 4, 100)
    A2 = line('D5:3 F5:1 A5:4 | A5:1 G5:1 F5:2 D5:4 | G5:3 E5:1 C5:4 | A5:3 G5:1 F5:4 | Bb5:3 A5:1 G5:2 D5:2 | F5:3 E5:1 D5:4 | G5:2 Bb5:2 A5:4 | E5:2 G5:2 C#5:4', 12, 108, .97)
    B = line('D5:8 | E5:4 G5:4 | F5:6 E5:2 | A4:8 | D5:4 F5:4 | G5:4 E5:4 | Ab5:6 G5:2 | G5:4 E5:4', 20, 96, .97)
    C = line('C5:1 F5:1 G5:1 Ab5:3 G5:1 F5:1 | G5:3 Db5:3 F5:2 | G5:1 Ab5:1 Bb5:3 G5:1 Eb5:2 | C6:6 r:2 | C6:3 Bb5:1 Ab5:2 F5:2 | Ab5:3 F5:1 Db5:4 | Bb5:3 Ab5:1 Gb5:2 Db5:2 | E5:2 G5:2 C6:4', 28, 104)
    end = line('r:8 | r:4 A5:1 G5:1 Eb5:2 | r:8 | A4:1 C#5:1 E5:1 G5:1 A5:4', 36, 104)
    lead = A+C+end+[(a, p, l, v-26) for a, p, l, v in A2]
    strings = A2+[(a, p-12, l, v-4) for a, p, l, v in C]
    bass, stab, choir, harp, bell, drums = [], [], [], [], [], []
    for b, c in enumerate(H):
        T = b*BAR; r, t, f = tones(c); R = near(r, 26); sec = 0 if b < 4 else 1 if b < 12 else 2 if b < 20 else 3 if b < 28 else 4 if b < 36 else 5
        bass += gallop(b, R, {0: 'r.rrr.rorrr.rrvo', 1: 'r.ro.rforror.for', 2: 'r.rorrfor.rorvfo', 3: 'r...r..or...f...', 4: 'r.rorrforrorvfro', 5: 'r.rorrforrorvfro'}[sec])
        if sec in (0, 1, 4, 5):
            for k in ((0, 6, 12) if sec != 0 else (0, 3, 6)):
                stab += [(T+6*k, near(t, 57), 14, 84), (T+6*k, near(f, 59), 14, 80)]
        else: stab += [(T, near(t, 57), BAR-3, 70), (T, near(f, 59), BAR-3, 66)]
        if sec == 3: harp += [(T+6*k, near((r, t, f, r, f, t)[k % 6], (62, 65, 68, 74, 68, 65)[k % 6]), 6, 80 if k % 4 == 0 else 64) for k in range(16)]
        if sec in (3, 4): choir.append((T, near(t, 60), BAR-3, 78))
        if b in (0, 2, 36, 38): bell += [(T, near(r, 86), 10, 84), (T+18, near(f, 81), 10, 70), (T+36, near((r+8) % 12, 81), 10, 76)]
    drums = beat(['K..kK..k'+'K..kK..k', 'K..kK..kK..kK..k', 'K..kS..kK..kS..k', 'K.S.K.S.L.L.M.TT'])
    run = ['KhShKKShKKSKhKSh', 'KhShKKShKhSKKhSs']; fill = 'KhShKKShLLMMTTSS'
    for a, n in ((4, 8), (12, 8), (28, 8)): drums += beat([run[k % 2] if k != n-1 else fill for k in range(n)], a)+[(a*BAR, 49, 48, 118)]
    drums += beat(['K..h..h.S..h..h.', 'K..h..h.S..h.kh.']*3+['K..h..h.S..h..h.', 'K.K.S.S.LLMMTTSS'], 20)+[(20*BAR, 49, 48, 112)]
    drums += beat(['KhShKKShKKSKhKSh', 'K..KK..KS.S.S.SS', 'KhShKKShKKSKhKSh', 'S.S.S.S.LLMMTTSS'], 36)+[(36*BAR, 49, 48, 116)]
    for p in ((PULSE, 66, 64, lead), (STRINGS, 104, 52, strings), (OBOE, 92, 72, B), (BASS, 104, 64, bass), (STRINGS, 66, 78, stab), (CHOIR, 66, 60, choir), (HARP, 66, 90, harp), (BELL, 56, 40, bell), (DRUMS, 88, 64, drums)): s.part(*p)
    s.tune = [n for n in lead if n[3] > 80]+A2+B; return s
def boss(slot=36):
    """The Sea Goes Up: Nereth's bosses. E minor, 142, thirty-six bars. The bass never leaves its three-three-two and leans on the flat second; the horns have the tune, the choir answers a tritone off."""
    s = Song('The Sea Goes Up', 142, 36, slot)
    H = ('Em Em F Em  Em C D Em Em C F B  Am Em F C Am Em F B  Em Em F F Em Em F B  C D Em Em C D F B').split(); s.chords = H
    horns = line('B3:2 E4:1 F#4:1 G4:4 | F#4:3 C4:3 E4:2 | F#4:2 G4:1 A4:3 F#4:2 | E4:6 r:2 | B3:2 E4:1 F#4:1 G4:2 B4:2 | C5:3 B4:3 G4:2 | A4:3 G4:1 F4:4 | D#4:4 F#4:2 B3:2', 4, 112)
    strings = line('C5:3 E5:1 A5:4 | G5:3 F#5:1 E5:4 | F5:3 A5:1 C6:4 | B5:2 G5:2 E5:4 | A5:3 B5:1 C6:2 A5:2 | B5:3 A5:1 G5:4 | A5:2 F5:2 C5:4 | B4:2 D#5:2 F#5:4', 12, 110, .97)
    strings += [(a, p+12, l, v-10) for a, p, l, v in horns]                     # the horns alone would drown
    choir = line('r:8 | r:8 | r:4 C4:4 | Bb3:8', 0, 90)+line('E4:8 | Bb4:8 | A4:8 | F4:8 | G4:8 | Bb4:8 | A4:4 C5:4 | B4:8', 20, 100, .98)
    lead = line('G5:3 F#5:1 E5:2 C5:2 | A5:3 G5:1 F#5:2 D5:2 | B5:3 A5:1 G5:2 F#5:2 | E5:6 r:2 | G5:1 A5:1 B5:1 C6:3 B5:1 G5:1 | A5:3 F#5:3 D5:2 | C6:3 A5:1 F5:4 | B5:2 A5:2 F#5:2 D#5:2', 28, 104)
    lead += [(a, p, l, v-14) for a, p, l, v in strings if 12*BAR <= a < 20*BAR]    # and the strings need an edge over the drums
    bass, stab, low, bell, arp = [], [], [], [], []
    for b, c in enumerate(H):
        T = b*BAR; r, t, f = tones(c); R = near(r, 28); sec = 0 if b < 4 else 1 if b < 12 else 2 if b < 20 else 3 if b < 28 else 4
        bass += gallop(b, R, {0: 'rr.rr.rrr.rrr.no', 1: 'r.rorrnrr.rorrno', 2: 'r.rorrfor.rorvfo', 3: 'r..r..r.r..r..n.', 4: 'rorrorfororrorno'}[sec], 122)
        for k in (0, 6, 12): stab += [(T+6*k, near(t, 55), 12, 80)]+([(T+6*k, near(f, 58), 12, 76)] if sec in (2, 4) else [])
        if sec in (1, 3): low += [(T+12*k, near(r if k % 3 else f, 40), 7, 88 if k in (0, 3, 6) else 66) for k in range(8)]
        if sec == 3: bell += [(T+36*k, near((r, f, r)[k], (88, 83, 80)[k]), 10, 84-6*k) for k in range(3)]
        if sec in (0, 3): arp += [(T+6*k, near((r, f, r, t)[k % 4], (64, 67, 76, 67)[k % 4]), 5, 74 if k % 4 == 0 else 56) for k in range(16)]
    drums = beat(['K.....K.....K...', 'K.....K.....K.K.', 'K..K..K.K..K..K.', 'K.K.S.S.LLMMTTSS'])
    run = ['KhKSKhKSKhKSKhSs', 'KhKSKhKSKKSSKhSS']; fill = 'KKSSLLLLMMMMTTSS'
    for a, n in ((4, 8), (12, 8), (28, 8)): drums += beat([run[k % 2] if k != n-1 else fill for k in range(n)], a)+[(a*BAR, 49, 48, 120)]+([(a*BAR+4*BAR, 49, 48, 100)])
    drums += beat(['K.....L.....L...', 'K..L..L.K..L..T.']*3+['K.L.K.L.K.L.K.L.', fill], 20)+[(20*BAR, 49, 48, 116)]
    for p in ((BRASS, 122, 64, horns), (STRINGS, 112, 52, strings), (PULSE, 66, 70, lead), (CHOIR, 92, 60, choir), (BASS, 104, 64, bass), (STRINGS, 68, 80, stab+low), (BELL, 58, 90, bell), (PLUCK, 40, 40, arp), (DRUMS, 92, 64, drums)): s.part(*p)
    s.tune = strings+lead+[n for n in choir if n[0] >= 20*BAR]; return s
# Vaelen's tune is Nereth's tune in the major, as a lullaby; its drop (E flat to A) is still the wrong note, and she does not seem to notice.
LULLABY = 'Ab4:2 Db5:3 Eb5:3 | F5:6 Eb5:2 | Eb5:4 A4:4 | Ab4:8'
def vaelen(slot=37):
    """Somebody Has to Choose: Archon Vaelen. D flat major, three-four, very gentle: choir, harp, bells."""
    s = Song('Somebody Has to Choose', 80*4/3, 24, slot); S = 16
    H = 'Db Db A Db Gb Bbm Ebm Ab  Db Gb A Db Gb F Bbm A  Db Db A Db Gb Ebm A Db'.split(); s.chords = H
    a = 'Ab4:2 Db5:2 Eb5:2 | F5:4 Eb5:2 | Eb5:3 A4:3 | Ab4:6'
    flute = line(a+' | Bb4:2 Db5:2 F5:2 | F5:4 Db5:2 | Gb5:3 F5:3 | Eb5:6', 0, 88, unit=S)+line(a+' | Db5:2 Bb4:2 Db5:2 | Gb5:4 Eb5:2 | E5:3 A4:3 | Ab4:6', 16, 88, unit=S)
    strings = line('Ab5:4 F5:2 | Gb5:3 Db5:3 | E5:3 C#5:3 | F5:6 | Bb5:4 Gb5:2 | A5:4 C5:2 | Db5:3 Bb4:3 | E5:6', 8, 96, .97, unit=S)
    bell = [(x, k+12, 10, v-24) for x, k, l, v in flute if x >= 16*BAR]; harp, bass, choir = [], [], []
    for b, c in enumerate(H):
        T = b*BAR; r, t, f = tones(c)
        harp += [(T+k*S, near((r, f, t, f, r, f)[k], (54, 58, 62, 66, 68, 63)[k]), 12, 70 if k == 0 else 56) for k in range(6)]
        bass.append((T, near(r, 38), BAR-6, 72)); choir += [(T, near(t, 58), BAR-3, 68), (T, near(f, 61), BAR-3, 62)]
        if b % 4 == 3: bell.append((T+64, near(r, 85), 10, 54))
    for p in ((FLUTE, 90, 60, flute), (STRINGS, 114, 56, strings), (CHOIR, 80, 68, choir), (HARP, 78, 84, harp), (BASS, 66, 64, bass), (BELL, 58, 44, bell)): s.part(*p)
    s.tune = flute+strings; return s
def maelis(slot=38):
    """Six Years of Lunches: Maelis. C minor, a guitar and an oboe. Bars 9 to 12 are Vaelen's lullaby, far off, on bells: the promise."""
    s = Song('Six Years of Lunches', 70, 16, slot)
    H = 'Cm Ab Fm G Cm Bb Ab G  Db Db A Db Fm Cm G Cm'.split(); s.chords = H
    oboe = line('G4:4 Eb5:3 D5:1 | C5:6 r:2 | Ab4:4 F5:3 Eb5:1 | D5:6 r:2 | G5:3 F5:1 Eb5:2 C5:2 | D5:4 Bb4:4 | C5:3 Bb4:1 Ab4:4 | B4:6 r:2', 0, 92)+line('r:2 Ab4:2 C5:2 F5:2 | Eb5:4 G4:4 | D5:3 C5:1 B4:4 | C5:8', 12, 90)
    far = line(LULLABY, 8, 80); bell = [(a, k+12, 12, v-6) for a, k, l, v in far]; guitar, bass, pad, choir = [], [], [], []
    for b, c in enumerate(H):
        T = b*BAR; r, t, f = tones(c); q = 8 <= b < 12; g = near(r, 50)
        guitar += [(T+k*E8, x, 16, (76 if k == 0 else 58)-(14 if q else 0)) for k, x in enumerate((g, near(f, g+1), near(r, g+8), near(t, g+12), near(f, g+14), near(t, g+12), near(r, g+8), near(f, g+1))) if not (q and k % 2)]
        if not q: bass.append((T, near(r, 38), BAR-8, 74))
        if b >= 4: pad += [(T, near(t, 55), BAR-3, 54), (T, near(f, 58), BAR-3, 50)]
        if q: choir.append((T, near(f, 60), BAR-3, 60))
    for p in ((OBOE, 94, 60, oboe), (FLUTE, 62, 70, far), (GUITAR, 86, 52, guitar), (BASS, 76, 64, bass), (STRINGS, 62, 76, pad), (CHOIR, 62, 60, choir), (BELL, 66, 88, bell)): s.part(*p)
    s.tune = oboe+far; return s
VEYRA_A = 'G4:2 D5:3 C5:1 D5:2 | Eb5:3 D5:1 Bb4:4 | C5:2 F5:3 Eb5:1 C5:2 | D5:6 r:2 | G4:2 D5:3 C5:1 D5:2 | Eb5:3 F5:1 G5:4 | Ab5:3 G5:1 Eb5:2 C5:2 | D5:4 F#5:4'
VEYRA_B = 'F5:3 D5:1 Bb4:4 | C5:3 F5:1 A5:4 | Bb5:3 A5:1 G5:4 | F#5:4 A5:4 | G5:3 Bb5:1 Eb5:4 | A5:3 G5:1 F5:4 | Ab5:2 Eb5:2 D5:4 | D5:4 A5:4'
VEYRA_H = 'Gm Eb F Gm Gm Cm Ab D  Bb F Gm D Eb F Ab D'
def veyra(slot=39):
    """The Crown's Own Sword: Veyra. G minor, a trumpet by itself and a drum; the plainest tune in Nereth, because she says what she means."""
    s = Song("The Crown's Own Sword", 92, 16, slot); H = VEYRA_H.split(); s.chords = H
    horn = line(VEYRA_A, 0, 100); strings = line(VEYRA_B, 8, 102, .97); low, bass, pad, timp, harp = [], [], [], [], []
    for b, c in enumerate(H):
        T = b*BAR; r, t, f = tones(c); R = near(r, 38)
        bass += [(T, R, 40, 88), (T+48, near(f, 38), 36, 78)]
        timp += [(T, R, 24, 84)]+([(T+60, R, 8, 58), (T+72, R, 16, 72)] if b % 2 else [(T+72, R, 14, 60)])
        if b >= 4: pad += [(T, near(t, 55), BAR-3, 60), (T, near(f, 58), BAR-3, 56)]
        if b >= 8: harp += [(T+k*E8, near((r, f, t, f)[k % 4], (60, 64, 67, 70)[k % 4]), 10, 62) for k in range(8)]
    horn += [(a, k-12, l, v-22) for a, k, l, v in strings if a >= 12*BAR]
    for p in ((HORN, 124, 60, horn), (STRINGS, 112, 54, strings), (BASS, 98, 64, bass), (STRINGS, 70, 78, pad), (TIMPANI, 92, 56, timp), (HARP, 62, 86, harp)): s.part(*p)
    s.tune = [n for n in horn if n[0] < 8*BAR]+strings; return s
def duel(title, bpm, slot, H, a, b_, c_, tail, lead=PULSE, mid=(CHOIR, FLUTE), steps=None):
    """A villain's battle: 4 bars in, 8 of their own tune, 8 more on the strings, 8 where something else shows through, 4 out."""
    s = Song(title, bpm, 32, slot); s.chords = H = H.split(); assert len(H) == 32, len(H)
    A, Bn, C, Z = line(a, 4, 102), line(b_, 12, 110, .97), line(c_, 20, 96, .97), line(tail, 28, 106)
    leads = A+Z+[(x, k, l, v-28) for x, k, l, v in Bn]; bass, stab, harp, bell, choir, drums = [], [], [], [], [], []
    G = steps or ('r.rrr.rorrr.rrvo', 'r.rorrfor.rorvfo', 'rorrforrorrorvfo', 'r...r..or...f...', 'r.rorrforrorvfro')
    for b, c in enumerate(H):
        T = b*BAR; r, t, f = tones(c); sec = 0 if b < 4 else (b-4)//8+1; q = sec == 3
        bass += gallop(b, near(r, 26), G[min(sec, 4)], 108 if q else 120)
        for k in ((0,) if sec in (2, 3) else (0, 6, 12)): stab += [(T+6*k, near(t, 57), BAR-3 if sec in (2, 3) else 13, 70 if sec in (2, 3) else 84), (T+6*k, near(f, 59), BAR-3 if sec in (2, 3) else 13, 66 if sec in (2, 3) else 80)]
        if q or sec == 0: harp += [(T+6*k, near((r, t, f, r, f, t)[k % 6], (62, 65, 68, 74, 68, 65)[k % 6]), 6, 78 if k % 4 == 0 else 60) for k in range(16)]
        if q: choir.append((T, near(t, 60), BAR-3, 72))
        if sec == 0 or b % 8 == 4: bell += [(T, near(r, 85), 10, 84), (T+24, near(f, 80), 10, 70)]
    bell += [(x, k+12, 10, v-18) for x, k, l, v in C]
    drums = beat(['K..kK..kK..kK..k', 'K..kK..kK..kK..k', 'K..kS..kK..kS..k', 'K.S.K.S.LLMMTTSS'])
    run, fill = ['KhShKKShKKSKhKSh', 'KhSKhKShKhSKKhSs'], 'KhShKKShLLMMTTSS'
    for x in (4, 12): drums += beat([run[k % 2] if k != 7 else fill for k in range(8)], x)+[(x*BAR, 49, 48, 118)]
    drums += beat(['K..h..h.S..h..h.', 'K..h..h.S..h.kh.']*3+['K..h..h.S..h..h.', 'K.K.S.S.LLMMTTSS'], 20)+[(20*BAR, 49, 48, 110)]+beat([run[0], run[1], run[0], fill], 28)+[(28*BAR, 49, 48, 116)]
    for p in ((lead, 66 if lead == PULSE else 104, 64, leads), (STRINGS, 110, 52, Bn), (mid[1], 92, 68, C), (BASS, 104, 64, bass), (STRINGS, 66, 78, stab), (CHOIR, 66, 60, choir), (HARP, 62, 90, harp), (BELL, 58, 40, bell), (DRUMS, 88, 64, drums)): s.part(*p)
    s.tune = [n for n in leads if n[3] > 85]+Bn+C; return s
def vaelen_battle(slot=47):
    """Everyone I Could Carry: Vaelen fights. F sharp minor, and in the middle the lullaby again, unhurried, while the drums go on."""
    return duel('Everyone I Could Carry', 138, slot, 'F#m F#m D C#  F#m D E F#m F#m D Bm C#  F#m E D A Bm F#m G C#  Db Db A Db Gb Bbm Ebm Ab  F#m G F#m C#',
        'C#5:1 F#5:1 G#5:1 A5:3 G#5:2 | G#5:4 D5:4 | E5:1 G#5:1 B5:3 A5:1 G#5:2 | F#5:6 r:2 | C#5:1 F#5:1 G#5:1 A5:3 B5:2 | C#6:3 B5:1 A5:4 | B5:3 A5:1 F#5:2 D5:2 | F5:4 G#5:4',
        'F#5:3 A5:1 C#6:4 | B5:3 G#5:1 E5:4 | A5:3 F#5:1 D5:4 | C#5:2 E5:2 A5:4 | B5:4 D6:4 | C#6:3 A5:1 F#5:4 | B5:2 G5:2 C#6:4 | G#5:4 F5:4',
        LULLABY+' | Bb4:2 Db5:3 F5:3 | F5:5 Db5:3 | Gb5:4 F5:4 | Eb5:8', 'r:8 | r:4 C#5:1 D5:1 G5:2 | r:8 | C#5:1 F5:1 G#5:1 B5:1 C#6:4')
def maelis_battle(slot=48):
    """I Knew When He Spoke: Maelis fights, in C minor, tired and very quick. Vaelen's promise goes past in the middle."""
    return duel('I Knew When He Spoke', 132, slot, 'Cm Cm Ab G  Cm Ab Fm G Cm Bb Ab G  Fm Cm Db Ab Fm Eb G G  Db Db A Db Gb Db Ab G  Cm Db Cm G',
        'G4:2 Eb5:3 D5:1 C5:2 | C5:3 Eb5:1 Ab5:4 | Ab4:2 F5:3 Eb5:1 C5:2 | D5:6 r:2 | G5:3 F5:1 Eb5:2 C5:2 | D5:3 F5:1 Bb5:4 | C6:3 Bb5:1 Ab5:2 Eb5:2 | B4:2 D5:2 G5:4',
        'C5:3 F5:1 Ab5:4 | G5:3 Eb5:1 C5:4 | F5:3 Ab5:1 Db6:4 | C6:3 Ab5:1 Eb5:4 | F5:2 G5:2 Ab5:4 | Bb5:3 G5:1 Eb5:4 | D5:2 F5:2 Ab5:4 | G5:4 B4:4',
        LULLABY+' | Bb4:4 Db5:4 | F5:6 Db5:2 | C5:4 Eb5:4 | D5:4 B4:4', 'r:8 | r:4 G5:1 F5:1 Db5:2 | r:8 | G4:1 B4:1 D5:1 F5:1 G5:4', lead=OBOE)
def veyra_battle(slot=49):
    """You Will Have to Go Through Me: Veyra fights, G minor, the fastest of them. Her trumpet leads; Nereth's own tune is under it in the middle."""
    return duel('You Will Have to Go Through Me', 146, slot, 'Gm Gm Eb D  Gm Eb F Gm Gm Cm Ab D  Bb F Gm D Eb F Ab D  Gm Eb Cm D Gm Bb Ab D  Gm Ab Gm D', VEYRA_A, VEYRA_B,
        'D5:2 G5:3 A5:3 | Bb5:6 A5:2 | A5:4 Eb5:4 | D5:8 | G5:2 Bb5:3 D6:3 | D6:5 Bb5:3 | C6:4 Ab5:4 | A5:4 F#5:4', 'r:8 | r:4 Ab5:1 G5:1 Eb5:2 | r:8 | D5:1 F#5:1 A5:1 C6:1 D6:4', lead=HORN)
PIECES = {'overworld': overworld, 'port_veylan': port_veylan, 'eldermere': eldermere, 'eldermere_helped': eldermere_helped, 'caer_vareth': caer_vareth,
          'battle': battle, 'boss': boss, 'veyra': veyra, 'veyra_battle': veyra_battle}
READY = {f.__name__: f for f in (vaelen, vaelen_battle, maelis, maelis_battle)}      # approved by the author; each goes in with its first scene
def install():
    from compose_umbral_rift import ROOT
    for n in PIECES:                         # only what the author has approved; each has its slot in song_table.s and songs.h
        (ROOT/f'games/tbs/sound/songs/mus_nereth_{n}.mid').write_bytes(PIECES[n]().bytes())
if __name__ == '__main__': install()
