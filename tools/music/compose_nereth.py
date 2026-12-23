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
CH = {'Dm': 'D F A', 'Dm9': 'D F E', 'C': 'C E G', 'Bb': 'Bb D F', 'Gm': 'G Bb D', 'F': 'F A C', 'Eb': 'Eb G Bb', 'A': 'A C# E', 'As': 'A D E', 'Fm': 'F Ab C', 'Db': 'Db F Ab', 'Ab': 'Ab C Eb', 'Gb': 'Gb Bb Db', 'Am': 'A C E', 'G': 'G B D', 'E': 'E G# B', 'Em': 'E G B', 'B': 'B D# F#', 'D': 'D F# A', 'C#m': 'C# E G#', 'Cm': 'C Eb G', 'Bbm': 'Bb Db F', 'Ebm': 'Eb Gb Bb', 'F#m': 'F# A C#', 'Bm': 'B D F#', 'C#': 'C# F G#', 'Bo': 'B D F', 'Go': 'G Bb Db', 'Do': 'D F Ab', 'F#o': 'F# A C'}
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
def veyra_battle(slot=49):
    """You Will Have to Go Through Me: Veyra fights, G minor, the fastest of them. Her trumpet leads; Nereth's own tune is under it in the middle."""
    return duel('You Will Have to Go Through Me', 146, slot, 'Gm Gm Eb D  Gm Eb F Gm Gm Cm Ab D  Bb F Gm D Eb F Ab D  Gm Eb Cm D Gm Bb Ab D  Gm Ab Gm D', VEYRA_A, VEYRA_B,
        'D5:2 G5:3 A5:3 | Bb5:6 A5:2 | A5:4 Eb5:4 | D5:8 | G5:2 Bb5:3 D6:3 | D6:5 Bb5:3 | C6:4 Ab5:4 | A5:4 F#5:4', 'r:8 | r:4 Ab5:1 G5:1 Eb5:2 | r:8 | D5:1 F#5:1 A5:1 C6:1 D6:4', lead=HORN)
# THE VILLAINS (the author, 23 December: "Vaelen, Maelis and the other one are evil but their themes and fight themes don't reflect that"). What makes the original villains' music dangerous,
# measured: one low figure that never lets go, drums locked to it, hardly any change of chord, and tunes that creep by half steps. So do these.
def stalk(title, bpm, slot, H, riff, hits, lines, tolls, bell=None):
    """A villain walks in: `riff` (a gallop pattern) on bass, low strings and pluck together with `hits` on the drums; `lines` are (program, volume, pan, notes); tolls: bars where the bell sounds root and tritone."""
    H = H.split(); s = Song(title, bpm, len(H), slot); s.chords = H; bass, low, pluck, choir, bells, drums = [], [], [], [], list(bell or []), []
    for b, c in enumerate(H):
        T = b*BAR; r, t, f = tones(c); R = near(r, 27); g = gallop(b, R, riff[b % len(riff)], 116)
        bass += g; low += [(a, near(k % 12, 45), 9, v-22) for a, k, l, v in g]; pluck += [(a, near(k % 12, 39), 7, v-30) for a, k, l, v in g]
        if b >= 2: choir += [(T, near(t, 53), BAR-3, 66+2*(b % 4)), (T, near(f, 57), BAR-3, 60+2*(b % 4))]
        if b in tolls: bells += [(T, near(r, 77), 12, 92), (T+48, near(r+6, 77), 12, 78)]
    drums = beat([hits[b % len(hits)] for b in range(len(H))])
    for q in lines: s.part(*q)
    for q in ((BASS, 108, 64, bass), (STRINGS, 74, 52, low), (PLUCK, 40, 80, pluck), (CHOIR, 84, 64, choir), (BELL, 62, 88, bells), (DRUMS, 86, 64, drums)): s.part(*q)
    s.tune = [n for q in lines for n in q[3]]; return s
def vaelen(slot=37):
    """Chosen: Archon Vaelen. F minor, ninety: a procession. Nereth's own tune, frozen, on high strings over the riff; a music box plays it first, a little too sweetly."""
    H = 'Fm Fm Fm Fm  Fm Fm Gb C  Fm Fm Fm Fm Bbm Fm Gb C  Db Bbm Bo C Fm Bo C Fm'
    box = line('C6:2 F6:2 G6:2 Ab6:2 | G6:4 Db6:4 | C6:2 F6:2 G6:2 Ab6:2 | B6:4 C7:4', 0, 74, .5)
    hi = line('C5:2 F5:2 G5:2 Ab5:2 | G5:6 Db5:2 | Db5:4 C5:2 B4:2 | C5:8', 4, 104, .98)+line('Ab5:4 G5:2 Gb5:2 | F5:4 Db5:4 | D5:4 Eb5:2 D5:2 | C5:8 | C5:2 F5:2 G5:2 Ab5:2 | B5:6 Bb5:2 | Ab5:2 G5:2 Gb5:2 E5:2 | F5:8', 16, 112, .98)
    lo = line('F4:3 Gb4:3 F4:2 | E4:4 F4:4 | Ab4:3 G4:3 Gb4:2 | F4:8 | Bb4:3 B4:3 Bb4:2 | Ab4:4 F4:4 | Gb4:3 F4:1 E4:4 | C4:8', 8, 112)
    return stalk('Chosen', 92, slot, H, ('r..r..n.r..r....', 'r..r..n.r..r.xn.'), ('K..K..K.S..K....', 'K..K..K.S..K.LK.'), [(STRINGS, 114, 56, hi), (BRASS, 118, 72, lo)], (0, 4, 8, 12, 16, 20), box)
def maelis(slot=38):
    """What I Signed: Maelis. C minor: a clock, somebody creeping, and Vaelen's tune coming up behind her in bars 9 to 12."""
    H = 'Cm Fm Cm G Cm G Cm G  Cm Cm Db G Cm Cm Fm G'
    ob = line('G4:3 Ab4:1 G4:2 Gb4:2 | F4:4 Eb4:2 D4:2 | Eb4:3 F4:1 Gb4:2 F4:2 | D4:8 | G4:2 C5:2 Db5:2 C5:2 | B4:4 Ab4:4 | G4:2 Gb4:2 F4:2 Eb4:2 | D4:4 B3:4', 0, 106)+line('Eb5:3 D5:1 Db5:4 | C5:3 B4:1 Bb4:4 | Ab4:2 G4:2 F#4:2 F4:2 | G4:4 B4:4', 12, 106)
    st = line('G4:2 C5:2 D5:2 Eb5:2 | D5:6 Ab4:2 | Ab4:4 G4:2 F#4:2 | G4:8', 8, 112, .98)
    tick = [(b*BAR+k*E8, pitch('G5')+(1 if k in (3, 7) else 0), 5, 62 if k % 2 else 78) for b in range(16) for k in range(8)]
    return stalk('What I Signed', 84, slot, H, ('r.....r.n...r...', 'r.....r.....n.x.'), ('K.....k.S...k.h.', 'K.....k.S.....LM'), [(OBOE, 104, 58, ob), (STRINGS, 114, 70, st), (PIZZ, 62, 36, tick)], (3, 8, 11))
def veyra_dark(slot=39):
    """The Crown's Own Sword: Veyra. G minor, heavy boots: horns in half steps over a stamp."""
    H = 'Gm Gm Gm Cm Gm Go Ab Gm  Gm Db Cm Gm Eb Cm Ab D'
    h = line('G3:3 G3:1 Ab3:2 G3:2 | Bb3:3 A3:1 Ab3:4 | G3:3 G3:1 Ab3:2 B3:2 | C4:3 B3:1 G3:4 | D4:3 D4:1 Eb4:2 D4:2 | Db4:4 C4:2 B3:2 | C4:2 Ab3:2 G3:2 F#3:2 | G3:8', 0, 120)
    h = h+[(a, k+12, l, v-10) for a, k, l, v in h if a >= 4*BAR]
    st = line('D5:4 Eb5:3 D5:1 | Db5:4 Ab4:4 | C5:3 Db5:1 C5:2 B4:2 | G4:8 | G5:4 Ab5:3 G5:1 | F#5:4 Eb5:4 | D5:2 Eb5:2 C5:2 C#5:2 | D5:8', 8, 112, .98)
    return stalk("The Crown's Own Sword", 88, slot, H, ('r...r...r.rrn...', 'r...r...r.r.n.x.'), ('K...S...K.KKS...', 'K...S...K.KKS.LL'), [(BRASS, 124, 60, h), (STRINGS, 114, 56, st)], (0, 7, 8, 15))
def onslaught(title, bpm, slot, H, a, b_, c_, tail, lead=PULSE, second=BRASS, third=STRINGS, steps=None, down=True):
    """A villain's battle: the figure and the drums by themselves (4 bars), the tune, a heavier answer in the horns, dread at half speed, and out."""
    H = H.split(); assert len(H) == 32, len(H); s = Song(title, bpm, 32, slot); s.chords = H
    A, Bn, C, Z = line(a, 4, 108), line(b_, 12, 120), line(c_, 20, 110, .98), line(tail, 28, 108)
    leads = A+Z; under = [(x, k-12, l, v-6) for x, k, l, v in A] if down else [(x, k, l, v-10) for x, k, l, v in A]; bass, stab, harp, bell, choir = [], [], [], [], []
    G = steps or ('rr.rr.nnrr.rr.xn', 'r.ror.nor.ror.xn', 'rr.rnr.rrr.rnrx.', 'r..r..n.r..r.x.n', 'rrorrnorrrorrxon')
    for b, c in enumerate(H):
        T = b*BAR; r, t, f = tones(c); sec = 0 if b < 4 else (b-4)//8+1
        bass += gallop(b, near(r, 26), G[sec], 122)
        if sec in (1, 4): stab += [(T+6*k, near(t, 55), 9, 88) for k in (0, 3, 6, 10, 13)]
        elif sec == 2: stab += [(T+6*k, near(r+(1 if k == 12 else 0), 50), 7, 84) for k in range(0, 16, 2)]
        else: stab.append((T, near(t, 53), BAR-3, 74))
        if sec in (0, 3): choir += [(T, near(f, 57), BAR-3, 84), (T, near(t, 52), BAR-3, 78)]
        if sec == 3: harp += [(T+6*k, near((r, t, f, r+6)[k % 4], (62, 65, 68, 71)[k % 4]), 5, 74 if k % 4 == 0 else 54) for k in range(16)]
        if b in (0, 2, 20, 22, 24, 26, 28): bell += [(T, near(r, 80), 12, 92), (T+48, near(r+6, 80), 12, 78)]
    drums = beat(['KK.KK.K.KK.KK.K.']*3+['K.K.S.S.LLMMTTSS'])
    run, fill = ['KhSKKhSKKhSKKhSS', 'KKShKKShKKShKSKS'], 'KKSSLLLLMMMMTTSS'
    for x in (4, 12): drums += beat([run[(k+(x == 12)) % 2] if k != 7 else fill for k in range(8)], x)+[(x*BAR, 49, 48, 120)]
    drums += beat(['K..K..K.S..K....', 'K..K..K.S..K.LK.']*3+['K..K..K.S..K....', fill], 20)+[(20*BAR, 49, 48, 118)]+beat([run[0], run[1], run[0], fill], 28)+[(28*BAR, 49, 48, 118)]
    for q in ((lead, 70 if lead == PULSE else 108, 64, leads), (STRINGS, 104, 52, under), (second, 122, 66, Bn), (third, 114, 60, C), (BASS, 106, 64, bass), (STRINGS, 68, 78, stab), (CHOIR, 82, 60, choir), (HARP, 56, 90, harp), (BELL, 62, 40, bell), (DRUMS, 92, 64, drums)): s.part(*q)
    s.tune = leads+Bn+C; return s
def vaelen_battle(slot=47):
    """No Room for You: Vaelen fights, F minor."""
    return onslaught('No Room for You', 146, slot, 'Fm Fm Gb C  Fm Db Gb Fm Fm Bo Gb C  Fm Fm Fm Bo Fm Fm Gb C  Fm Fm Gb C Fm Bo Bbm C  Fm Gb Fm C',
        'C5:1 F5:1 G5:1 Ab5:2 G5:1 Gb5:1 F5:1 | E5:3 F5:1 Db5:4 | C5:1 Db5:1 C5:1 B4:3 C5:2 | Ab5:2 G5:1 Gb5:1 F5:4 | F5:1 Gb5:1 F5:1 Ab5:3 Bb5:2 | B5:3 Bb5:1 Ab5:2 F5:2 | Gb5:2 F5:2 E5:2 Db5:2 | C5:4 E5:4',
        'F4:2 F4:1 Gb4:3 F4:2 | Ab4:3 G4:3 Gb4:2 | F4:2 F4:1 Gb4:3 Ab4:2 | B4:4 Bb4:4 | C5:2 C5:1 Db5:3 C5:2 | Eb5:3 D5:3 Db5:2 | C5:2 B4:2 Bb4:2 Ab4:2 | G4:4 C5:4',
        'C5:2 F5:2 G5:2 Ab5:2 | G5:6 Db5:2 | Db5:4 C5:2 B4:2 | C5:8 | Ab5:4 G5:2 Gb5:2 | F5:4 D5:4 | Bb5:4 Ab5:2 G5:2 | E5:8', 'r:8 | r:4 B4:1 C5:1 Gb5:2 | r:8 | C5:1 Db5:1 E5:1 F5:1 G5:4')
def maelis_battle(slot=48):
    """Nobody Else Can Know: Maelis fights, C minor, quick and close, like a knife; Vaelen's tune is behind her in the middle."""
    return onslaught('Nobody Else Can Know', 152, slot, 'Cm Cm Db G  Cm Fm Cm G Cm Cm Fm G  Cm Cm G G Db Cm G G  Cm Cm Db G Cm F#o Db G  Cm Db Cm G',
        'C5:1 Db5:1 C5:1 G5:3 F#5:1 G5:1 | Ab5:2 G5:1 F#5:1 F5:2 D5:2 | Eb5:1 F5:1 F#5:3 F5:1 Eb5:2 | D5:4 B4:4 | C5:1 Db5:1 C5:1 G5:3 Ab5:2 | Bb5:2 B5:1 C6:3 B5:2 | Ab5:2 G5:2 F#5:2 F5:2 | D5:4 G5:4',
        'G4:3 Ab4:3 G4:2 | Gb4:3 F4:3 Eb4:2 | D4:3 Eb4:3 F#4:2 | G4:8 | C5:3 Db5:3 C5:2 | B4:3 Bb4:3 Ab4:2 | G4:2 Ab4:2 B4:2 D5:2 | G4:8',
        'G4:2 C5:2 D5:2 Eb5:2 | D5:6 Ab4:2 | Ab4:4 G4:2 F#4:2 | G4:8 | C5:4 Eb5:4 | F#5:6 F5:2 | Eb5:4 Db5:4 | B4:8', 'r:8 | r:4 F#5:1 G5:1 Db5:2 | r:8 | G4:1 Ab4:1 B4:1 D5:1 G5:4', lead=OBOE, steps=('r.rn..r.r.rn..x.', 'r.on.orr.on.orxn', 'rnrrnrrrrnrrnrrx', 'r.....r.n...r.x.', 'r.on.orr.on.orxn'))
def veyra_battle_dark(slot=49):
    """You Will Have to Go Through Me: Veyra fights, G minor, heavy: horns first."""
    return onslaught('You Will Have to Go Through Me', 140, slot, 'Gm Gm Ab D  Gm Go Gm Cm Gm Cm Ab Gm  Gm Ab Eb D Gm Gm Cm D  Gm Db Cm Gm Eb Cm Ab D  Gm Ab Gm D',
        'G4:2 G4:1 Ab4:1 G4:2 D5:2 | Db5:3 C5:1 B4:2 G4:2 | G4:2 G4:1 Ab4:1 B4:2 D5:2 | Eb5:3 D5:1 C5:4 | D5:2 D5:1 Eb5:1 D5:2 G5:2 | F#5:3 F5:1 Eb5:2 Db5:2 | C5:2 B4:2 Ab4:2 F#4:2 | G4:8',
        'D5:3 Eb5:3 D5:2 | Ab5:3 G5:3 F5:2 | Eb5:3 D5:3 Db5:2 | C5:4 F#5:4 | G5:3 Ab5:3 G5:2 | Bb5:3 A5:3 Ab5:2 | G5:2 F#5:2 Eb5:2 C5:2 | D5:8',
        'D5:4 Eb5:3 D5:1 | Db5:4 Ab4:4 | C5:3 Db5:1 C5:2 B4:2 | G4:8 | G5:4 Ab5:3 G5:1 | F#5:4 Eb5:4 | D5:4 C#5:4 | D5:8', 'r:8 | r:4 Ab5:1 G5:1 Db5:2 | r:8 | D5:1 Eb5:1 F#5:1 A5:1 D6:4', lead=BRASS, second=HORN, down=False)
def ash_jenna_battle(slot=50):
    """What the Fire Left: Ash Jenna. E minor. The bars at half speed begin as a hopeful tune in the major and go bad by the fourth. Her own tune, not a copy of Jenna's from the original games."""
    return onslaught('What the Fire Left', 150, slot, 'Em Em F B  Em F Em Em Em F Em B  Em Em F B Em Em F B  E E A Em E Em F B  Em F Em B',
        'E5:1 G5:1 B5:2 A#5:1 B5:1 G5:2 | F5:3 E5:1 C5:4 | E5:1 G5:1 B5:2 C6:1 B5:1 A#5:2 | B5:6 r:2 | D6:2 C6:1 B5:1 A#5:2 G5:2 | F5:2 G5:1 F5:1 E5:4 | G5:2 F#5:2 F5:2 D#5:2 | B4:4 F#5:4',
        'B4:3 C5:3 B4:2 | E5:3 D#5:3 B4:2 | F5:3 E5:3 C5:2 | B4:8 | G5:3 A5:3 A#5:2 | B5:3 A#5:3 G5:2 | F5:2 E5:2 C5:2 A#4:2 | B4:8',
        'B4:2 E5:3 F#5:3 | G#5:4 E5:4 | A5:3 G#5:1 F#5:4 | G5:8 | B4:2 E5:3 F#5:3 | G5:4 D#5:4 | F5:4 E5:4 | D#5:8', 'r:8 | r:4 F5:1 E5:1 C5:2 | r:8 | B4:1 C5:1 D#5:1 F#5:1 B5:4', third=FLUTE)
def kegare_battle(slot=51):
    """Still Water: Kegare. A minor, cold and exact: flute and bells where the others have horns."""
    return onslaught('Still Water', 136, slot, 'Am Am Bb E  Am Am B Am F Am Bb E  Am Am Bb E F E Dm E  Am Am B E Am Bb F E  Am Bb Am E',
        'A4:2 E5:2 F5:1 E5:3 | D#5:2 E5:2 C5:4 | B4:1 C5:1 D#5:3 C5:1 B4:2 | A4:6 r:2 | A5:2 G#5:2 F5:4 | E5:2 D#5:2 C5:4 | Bb4:2 C5:2 D5:2 F5:2 | E5:4 G#5:4',
        'E5:4 F5:4 | D#5:4 E5:4 | C5:3 Bb4:3 A4:2 | G#4:8 | A5:4 Bb5:4 | G#5:4 A5:4 | F5:3 E5:3 D5:2 | E5:8',
        'E5:6 F5:2 | E5:8 | D#5:6 E5:2 | B4:8 | C5:4 E5:4 | F5:4 Bb5:4 | A5:4 G#5:4 | E5:8', 'r:8 | r:4 Bb5:1 A5:1 F5:2 | r:8 | E5:1 F5:1 G#5:1 B5:1 E6:4', lead=FLUTE, second=STRINGS, third=PAN, steps=('r...r.n.r...r.x.', 'r.ro.rnor.ro.rxo', 'r.r.n.r.r.r.n.x.', 'r.....n.r.....x.', 'r.ro.rnor.ro.rxo'), down=False)
def jezera_battle(slot=52):
    """Bow First: Jezera. D minor, a strut: a fanfare for herself, and in the middle she laughs at you."""
    return onslaught('Bow First', 124, slot, 'Dm Dm Eb A  Dm Eb Dm Dm Bb Dm Gm A  Dm Dm Gm A F Bb Eb Dm  Dm Dm Eb A Gm Gm A A  Dm Eb Dm A',
        'D5:3 D5:1 F5:2 E5:2 | Eb5:3 D5:1 C#5:4 | D5:3 D5:1 A5:2 G#5:2 | A5:6 r:2 | Bb5:3 A5:1 G#5:2 A5:2 | F5:3 E5:1 Eb5:2 D5:2 | G5:2 F5:2 E5:2 Eb5:2 | D5:4 C#5:4',
        'A4:1 D5:1 F5:1 A5:3 G#5:2 | A5:3 F5:1 D5:4 | Bb4:1 D5:1 G5:1 Bb5:3 A5:2 | G#5:4 A5:4 | C6:3 Bb5:1 A5:4 | Bb5:3 A5:1 G5:4 | F5:2 E5:2 Eb5:2 C#5:2 | D5:8',
        'A5:2 r:1 G#5:1 A5:2 r:2 | F5:2 r:1 E5:1 F5:2 r:2 | D5:2 Eb5:2 F5:2 G#5:2 | A5:8 | Bb5:2 r:1 A5:1 Bb5:2 r:2 | G5:2 r:1 F#5:1 G5:2 r:2 | E5:2 F5:2 G5:2 C#6:2 | D6:4 C#6:4', 'r:8 | r:4 G#5:1 A5:1 Eb5:2 | r:8 | A4:1 C#5:1 E5:1 G5:1 A5:4',
        lead=HORN, second=PULSE2, third=OBOE, steps=('r..r..o.r..r.no.', 'r..r.oo.r..rnoo.', 'r..ro.o.r.nro.o.', 'r..r..n.r..r..x.', 'r..r.oo.r..rnoo.'))
PIECES = {'overworld': overworld, 'port_veylan': port_veylan, 'eldermere': eldermere, 'eldermere_helped': eldermere_helped, 'caer_vareth': caer_vareth,
          'battle': battle, 'boss': boss, 'veyra': veyra, 'veyra_battle': veyra_battle}
DRAFTS = {f.__name__: f for f in (vaelen, vaelen_battle, maelis, maelis_battle, veyra_dark, veyra_battle_dark, ash_jenna_battle, kegare_battle, jezera_battle)}      # waiting for the author
def install():
    from compose_umbral_rift import ROOT
    for n in PIECES:                         # only what the author has approved; each has its slot in song_table.s and songs.h
        (ROOT/f'games/tbs/sound/songs/mus_nereth_{n}.mid').write_bytes(PIECES[n]().bytes())
if __name__ == '__main__': install()
