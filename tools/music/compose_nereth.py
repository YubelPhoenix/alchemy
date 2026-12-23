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
OFFSET = {BELL: 24, HARP: 24, BASS: -24, TIMPANI: -24, CHOIR: 0}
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
CH = {'Dm': 'D F A', 'Dm9': 'D F E', 'C': 'C E G', 'Bb': 'Bb D F', 'Gm': 'G Bb D', 'F': 'F A C', 'Eb': 'Eb G Bb', 'A': 'A C# E', 'As': 'A D E', 'Fm': 'F Ab C', 'Db': 'Db F Ab', 'Ab': 'Ab C Eb', 'Gb': 'Gb Bb Db', 'Am': 'A C E', 'G': 'G B D', 'E': 'E G# B', 'Em': 'E G B', 'B': 'B D# F#', 'D': 'D F# A', 'C#m': 'C# E G#', 'Cm': 'C Eb G'}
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
PIECES = {'overworld': overworld, 'port_veylan': port_veylan, 'eldermere': eldermere, 'eldermere_helped': eldermere_helped, 'caer_vareth': caer_vareth}
def install():
    from compose_umbral_rift import ROOT
    for n in ('overworld',):                         # only what the author has approved; each has its slot in song_table.s and songs.h
        (ROOT/f'games/tbs/sound/songs/mus_nereth_{n}.mid').write_bytes(PIECES[n]().bytes())
if __name__ == '__main__': install()
