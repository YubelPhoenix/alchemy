#!/usr/bin/env python3
"""Four pieces the author asked for on 24 December 2026: "give ??? an evil sounding theme. give the vengeful wraith a theme, and ash jenna needs a new one. nereth overworld needs a better one."
The earlier villains' battles were all poured into one mould (compose_nereth.onslaught); each of these has a pulse, a key and a shape of its own. Original music; the game's own instruments."""
import compose_nereth as C
from compose_nereth import (BAR, BASS, BELL, BRASS, CHOIR, DRUMS, FLUTE, HARP, KIT, OBOE, PIZZ, PLUCK, PULSE, STRINGS, TIMPANI, Song, line, near, pitch)
W = {'r': 0, 'f': 7, 'o': 12, 'v': 10, 'q': 5, 'n': 1, 'x': 6, 't': 3, 'm': 11, 'b': -1}


def triad(c):
    r = pitch(c.rstrip('mo')+'0') % 12; return r, (r+(3 if c[-1] in 'mo' else 4)) % 12, (r+(6 if c[-1] == 'o' else 7)) % 12


def fig(bar, root, steps, vel=112, gate=.7):
    """a figure in as many even steps as `steps` has letters"""
    u = BAR/len(steps); return [(round(bar*BAR+k*u), root+W[c], max(3, round(u*gate)), vel if k % (len(steps)//4 or 1) == 0 else vel-16) for k, c in enumerate(steps) if c != '.']


def kit(pats, first):
    out = []
    for b, p in enumerate(pats):
        for lane in p.split('+'):
            u = BAR/len(lane); out += [(round((first+b)*BAR+k*u), KIT[c][0], 6 if c != 'X' else 48, KIT[c][1]) for k, c in enumerate(lane) if c != '.']
    return out


def held(H, first, prog_low=52, voices=(1, 2), vel=80):
    return [(b*BAR, near(triad(c)[v], prog_low+4*i), BAR-2, vel-4*i) for b, c in enumerate(H) if b >= first for i, v in enumerate(voices)]


def up(notes, n, vel=0): return [(a, k+n, l, v+vel) for a, k, l, v in notes]


def every_road(slot=69):
    """Every Road Ends Here: ???. C minor, a driving twelve-eight (the author of the first try, at 104: "too slow"). Minor chords that have nothing to do with each other (C, A flat, F sharp) follow one another like doors shutting; a choir, low horns
    on one hammered note, and a figure that keeps falling back onto the half step above. It never once goes to the major."""
    H = ('Cm Abm F#m G  Cm F#m Abm Abm Cm F#m Abm G  Cm Cm Abm Abm F#m F#m Dbm G  Cm Cm F#m F#m Abm Abm Bo G  Ebm Am Bm Bm Ebm Am Abm G').split()
    s = Song('Every Road Ends Here', 156, len(H), slot); s.chords, s.loop = H, 4; t = lambda x, b, v, g=.94: line(x, b, v, g, unit=8)
    horns = t('C3:12 | Ab2:12 | F#3:12 | G3:6 Ab3:3 B3:3', 0, 100, .98)
    A = t('C4:3 C4:1 C4:1 C4:1 Db4:3 C4:3 | F#4:6 F4:3 Db4:3 | Eb4:3 Eb4:1 Eb4:1 Eb4:1 D4:3 Eb4:3 | B4:6 Ab4:3 G4:3 | C5:3 B4:1 C5:1 Db5:1 C5:3 G4:3 | C#5:5 A4:1 F#4:6 | Eb5:3 D5:3 B4:3 Ab4:3 | G4:3 Ab4:3 B4:6', 4, 118)
    horns += A+t('C3:3 C3:1 C3:1 C3:1 C3:6 | r:6 Db3:3 C3:3 | Ab2:3 Ab2:1 Ab2:1 Ab2:1 Ab2:6 | r:6 A2:3 Ab2:3 | F#3:3 F#3:1 F#3:1 F#3:1 F#3:6 | r:6 G3:3 F#3:3 | Db3:3 Db3:3 E3:3 E3:3 | G3:3 G3:3 Ab3:3 B3:3', 12, 108)
    D = t('Eb4:3 Eb4:1 Eb4:1 Eb4:1 E4:3 Eb4:3 | A4:6 Ab4:3 E4:3 | F#4:3 F#4:1 F#4:1 F#4:1 F4:3 F#4:3 | D5:6 B4:3 Bb4:3 | Eb5:3 D5:1 Eb5:1 E5:1 Eb5:3 Bb4:3 | E5:5 C5:1 A4:6 | Eb5:3 D5:3 B4:3 Ab4:3 | G4:3 Ab4:3 B4:6', 28, 122)
    horns += D
    high = t('G5:9 Ab5:3 | F#5:6 G5:6 | B5:9 Bb5:3 | Ab5:6 Eb5:6 | A5:9 G#5:3 | F#5:6 C#5:6 | E5:6 Ab5:6 | G5:6 B5:6', 12, 112, .98)
    strings = up(A, 12, -14)+high+up(D, 12, -10)+t('r:12 | r:12 | r:6 C#5:3 C5:3 | A4:12 | r:12 | r:6 Eb5:3 D5:3 | F5:6 D5:3 B4:3 | Ab4:6 G4:6', 20, 96, .98)
    bells = t('C6:12 | B5:12 | A5:12 | G5:6 Ab5:6', 0, 104, .5)+t('C6:3 C6:1 C6:1 C6:1 Db6:3 C6:3 | F#6:6 F6:3 Db6:3 | C#6:3 C#6:1 C#6:1 C#6:1 D6:3 C#6:3 | A6:6 G#6:3 F#6:3 | Eb6:3 Eb6:1 Eb6:1 Eb6:1 E6:3 Eb6:3 | B6:6 Ab6:3 Eb6:3 | D6:6 F6:6 | r:12', 20, 92, .5)
    bass, low, choir, timp = [], [], held(H, 0, 50, (0, 1), 84), []
    choir = [n for n in choir if not 4*BAR <= n[0] < 12*BAR]+[(b*BAR, near(triad(H[b])[2], 55), BAR-2, 76) for b in range(4, 12)]
    for b, c in enumerate(H):
        R = near(triad(c)[0], 27); sec = 0 if b < 4 else (b-4)//8+1
        bass += [(b*BAR, R, BAR-6, 112)] if b == 0 else fig(b, R, {0: 'r.rr.rr.rn.r', 1: 'rorrorrornrr', 2: 'rorrorrorxrn', 3: 'r.rr.rr.rn.n', 4: 'rorrorrornrx'}[sec], 116)
        if sec in (1, 4): low += fig(b, near(triad(c)[0], 41), 'r.rr.rr.rn.r', 92)
        elif sec == 2: low += fig(b, near(triad(c)[0], 41), 'rnrrnrrnrxnr', 78)
        elif sec == 3: low += fig(b, near(triad(c)[0], 41), 'rnrrxrrnrrxr', 78)
        if sec in (0, 3): timp += [(b*BAR, near(triad(c)[0], 36), 30, 108), (b*BAR+72, near(triad(c)[0], 36), 8, 70), (b*BAR+80, near(triad(c)[0], 36), 8, 84), (b*BAR+88, near(triad(c)[0], 36), 8, 98)]
        else: timp += [(b*BAR, near(triad(c)[0], 36), 20, 110), (b*BAR+48, near(triad(c)[2], 36), 16, 88)]
    march, turn = ['K.hS.KK.hS.s', 'K.hS.KK.sS.S'], 'K.KS.SLLLMTT'; drums = [(0, 49, 48, 124)]+kit(['K.....K..K..', 'K..K..K..K..', 'K.KK.KK.KK.K', 'KKKSSSLLLMMT'], 0)
    for a in (4, 12, 28): drums += [(a*BAR, 49, 48, 124)]+kit([march[k % 2] if k != 7 else turn for k in range(8)], a)
    drums += [(20*BAR, 49, 48, 112)]+kit(['K..h..S..h..', 'K..h..S..h.K']*3+['K..K..K..K..', 'KKKSSSSSSLMT'], 20)
    for q in ((BRASS, 124, 60, horns), (STRINGS, 104, 72, strings), (BASS, 112, 64, bass), (STRINGS, 78, 46, low), (CHOIR, 108, 64, choir), (BELL, 84, 92, bells), (TIMPANI, 96, 56, timp), (DRUMS, 92, 64, drums)): s.part(*q)
    s.tune = A+high+D; return s


def nobody_left(slot=33):
    """Nobody Left to Hear It: the Vengeful Wraith. B minor, a very fast three. Four bars of a child's lullaby on a music box, torn off by the scream; from there it is rage: hammered notes, brass a half
    step apart, no bar without a blow in it. The lullaby comes back near the end, shouted by the whole choir over the storm. (The author of the first try: "could use more anger".)"""
    u = 16; t = lambda x, b, v, g=.94: line(x, b, v, g, unit=u)
    H = ('Bm Bm C F#  Bm C Bm C  Bm Bm C C G Em F# F# Bm Bm C C G Em F# F#  Bm C Bm C Em F Em F# Bm C G F Em C F# F#  Bm Bm G Bm C Bm C F# Bm Bm G Em C C F# F#').split()
    s = Song('Nobody Left to Hear It', 190*4/3, len(H), slot); s.chords, s.loop = H, 4
    lull = 'F#5:2 D5:2 B4:2 | C#5:4 B4:2 | G5:2 D5:2 B4:2 | F#5:6 | G5:2 E5:2 C5:2 | D5:4 B4:2 | C5:2 B4:2 G4:2 | A#4:6'
    box = up(t('F#5:2 D5:2 B4:2 | C#5:4 B4:2 | G5:2 E5:2 C5:2 | A#4:3 r:3', 0, 92, .6), 12); harp = [(b*BAR+k*2*u, near(triad(H[b])[k], 59+3*k), 20, 62) for b in range(4) for k in range(3)]
    scream = t('B5:1 B5:1 C6:1 B5:1 r:2 | C6:1 C6:1 B5:1 C6:1 r:2 | B5:1 B5:1 C6:1 B5:1 D6:1 B5:1 | C6:1 B5:1 A5:1 G5:1 F#5:1 F5:1', 4, 122, .8)
    A = t('F#5:1 F#5:1 F#5:1 G5:1 F#5:2 | D6:2 C#6:1 B5:1 F#5:2 | G5:1 G5:1 G5:1 A5:1 G5:2 | E6:2 D6:1 C6:1 G5:2 | B5:1 B5:1 B5:1 D6:1 B5:2 | G5:2 B5:2 E6:2 | F#6:3 E6:1 C#6:2 | A#5:2 C#6:2 F#5:2 '
          '| F#5:1 F#5:1 F#5:1 G5:1 F#5:2 | F#6:2 D6:1 B5:1 F#5:2 | G5:1 G5:1 G5:1 A5:1 G5:2 | G6:2 E6:1 C6:1 G5:2 | D6:1 D6:1 D6:1 E6:1 D6:2 | E6:2 B5:2 G5:2 | A#5:1 A#5:1 C#6:1 C#6:1 E6:1 E6:1 | F#6:4 C#6:2', 8, 120, .86)
    B = t('B3:1 B3:1 B3:1 C4:1 B3:2 | E4:2 C4:2 G3:2 | B3:1 B3:1 B3:1 D4:1 F#4:2 | G4:3 E4:1 C4:2 | E4:1 E4:1 E4:1 F4:1 E4:2 | A4:2 F4:2 C4:2 | B4:3 A4:1 G4:2 | F#4:4 A#4:2 | D5:1 D5:1 D5:1 C#5:1 B4:2 | E5:2 C5:2 G4:2 | B4:2 D5:2 G5:2 | F5:4 C5:2 | G4:2 B4:2 E5:2 | E5:3 D5:1 C5:2 | C#5:1 C#5:1 A#4:1 A#4:1 F#4:2 | F#4:2 A#4:2 C#5:2', 24, 124, .88)
    C1 = t(lull, 40, 122, .98); C2 = t('F#5:2 D5:2 B4:2 | C#5:4 D5:2 | G5:2 B5:2 D6:2 | B5:6 | C6:2 G5:2 E5:2 | E5:4 C5:2 | A#4:2 C#5:2 F#5:2 | E5:6', 48, 124, .98)
    over = t('B5:1 F#5:1 B5:1 F#5:1 B5:1 D6:1 | C#6:1 F#5:1 C#6:1 F#5:1 D6:1 B5:1 | D6:1 G5:1 D6:1 G5:1 D6:1 B5:1 | F#6:1 B5:1 F#6:1 B5:1 D6:1 B5:1 | E6:1 C6:1 E6:1 C6:1 G5:1 C6:1 | D6:1 B5:1 D6:1 B5:1 F#5:1 B5:1 | E6:1 C6:1 G5:1 C6:1 E6:1 G6:1 | F#6:2 E6:2 C#6:2 '
             '| B5:1 F#5:1 B5:1 F#5:1 B5:1 D6:1 | F#6:1 D6:1 F#6:1 D6:1 B5:1 D6:1 | G6:1 D6:1 G6:1 D6:1 B5:1 D6:1 | G6:1 E6:1 G6:1 E6:1 B5:1 E6:1 | E6:1 C6:1 E6:1 C6:1 G5:1 C6:1 | G6:1 E6:1 G6:1 E6:1 C6:1 E6:1 | F#6:1 C#6:1 F#6:1 C#6:1 A#5:1 C#6:1 | F#6:2 E6:2 C#6:2', 40, 104, .85)
    bass, low, choir, timp, blow = [], [], [], [], []
    for b, c in enumerate(H):
        r, th, f = triad(c); R = near(r, 27)
        if b < 4: low += [(b*BAR, near(r, 43), BAR-3, 56+10*b)]*(b > 1); continue
        sec = 0 if b < 8 else 1 if b < 24 else 2 if b < 40 else 3
        bass += fig(b, R, {0: 'rrrrrr', 1: 'rorror', 2: 'rrnrrx', 3: 'rorfof'}[sec] if b % 4 != 3 else 'rrnnxx', 120)
        low += fig(b, near(r, 41), {0: 'rrrrrrnnnnnn', 1: 'rrnrrxrrnrrx', 2: 'rrnrrx', 3: 'rrnrrx'}[sec], 94 if sec != 2 else 98)
        # the blows: two horns a half step apart, on the one and then off it
        if sec in (0, 1, 3): blow += [(b*BAR+k*u, near(q, 50), 12, 120 if k == 0 else 108) for k in ((0, 3) if b % 2 else (0,)) for q in ((f, f+1) if sec == 0 or b % 4 == 3 else (r, f))]
        if sec == 0: choir += [(b*BAR, near(f, 65), 40, 118), (b*BAR, near(f+1, 66), 40, 112)] if b % 2 == 0 else []
        elif sec == 1: choir += [(b*BAR, near(th, 59), 36, 104)]
        elif sec == 2: choir += [(b*BAR, near(f, 59), BAR-2, 100), (b*BAR, near(th, 54), BAR-2, 90)] if b % 2 == 0 else [(b*BAR, near(f, 59), 40, 100)]
        timp += [(b*BAR, near(r, 36), 24, 114), (b*BAR+48, near(r, 36), 12, 88)]+([(b*BAR+64, near(r, 36), 12, 94), (b*BAR+80, near(f, 36), 12, 104)] if b % 2 else [])
    choir += C1+C2; storm = ['K.KS.KK.KS.S', 'KKKS.KK.SSKS']; drums = kit(['K.....SSSSSS'], 3)
    for a, n in ((4, 4), (8, 16), (24, 16), (40, 16)): drums += [(a*BAR, 49, 48, 126)]+([((a+8)*BAR, 49, 48, 120)] if n > 8 else [])+kit([storm[k % 2] if k % 8 != 7 and k != n-1 else 'KKSSLLMMTTSS' for k in range(n)], a)
    strings = scream+A+[(a, k, l, v-6) for a, k, l, v in up(B, 12)]+over
    for q in ((BELL, 88, 72, box+up(C1, 12, -30)), (HARP, 72, 88, harp), (STRINGS, 122, 56, strings), (BRASS, 124, 72, B+blow+up(A, -12, -10)), (BASS, 114, 64, bass), (STRINGS, 80, 44, low), (CHOIR, 114, 60, choir), (TIMPANI, 98, 56, timp), (DRUMS, 98, 64, drums)): s.part(*q)
    s.tune = A+B+C1+C2; return s


def watch_it_burn(slot=57):
    """Watch It Burn: Ash Jenna. G minor, fast, in threes and twos. (The author: "Regular Jenna's theme is in the source for tla. we need hints of the theme".) The Lost Age gives Jenna's own battles a
    bouncing figure; it is only hinted at here, never played through. Two quiet bars of its shape, as she was; then a laugh, and the same bounce with its second step pressed flat until it leers. The middle nearly remembers
    it, slowly, and cannot finish: every time, the laugh cuts in."""
    H = ('Gm Gm Gm D  Gm Gm Ab Gm Cm Eb Ab D  Gm Ab Gm Ab Cm Db D D  Gm F Eb D Gm F Ab D  Gm Gm Ab Gm Cm Eb Ab D  Cm Db D D').split()
    s = Song('Watch It Burn', 172, len(H), slot); s.chords, s.loop = H, 4
    was = line('Bb4:1.5 G4:1.5 Bb4:1 A4:1.5 F4:1.5 A4:1 | G4:5 r:3', 0, 96, .96)
    laugh = 'G5:.5 F#5:.5 F5:.5 E5:.5 Eb5:1 r:1 G5:.5 F#5:.5 F5:.5 E5:.5 Eb5:.5 D5:.5 C#5:1'; jeer = 'r:4 D6:.5 C#6:.5 C6:.5 B5:.5 Bb5:.5 A5:.5 Ab5:1'
    lead = line(laugh+' | D5:1 D5:1 Eb5:1 D5:1 F#5:2 A5:2', 2, 120, .8)
    A = ('Bb5:1.5 G5:1.5 Bb5:1 Ab5:1.5 F#5:1.5 Ab5:1 | G5:3.5 r:.5 D5:1 Eb5:1 F#5:1 G5:1 | C6:1.5 Ab5:1.5 C6:1 Bb5:1.5 G5:1.5 Bb5:1 | Bb5:1 A5:.5 Ab5:.5 G5:2 D5:3 r:1 '
         '| Eb6:1.5 C6:1.5 Eb6:1 D6:1.5 B5:1.5 D6:1 | C6:1 Bb5:1 Ab5:1 G5:1 Bb5:2 Eb5:2 | C6:1.5 Ab5:1.5 C6:1 Eb6:2 C6:2 | D6:2 C6:2 A5:2 F#5:2')
    a1, a2 = line(A, 4, 116, .86), line(A, 28, 120, .86)
    B = line('G3:1 G3:.5 G3:.5 Bb3:1 G3:1 Bb3:2 D4:2 | Ab3:1 Ab3:.5 Ab3:.5 C4:1 Ab3:1 Eb4:4 | D4:1 D4:.5 D4:.5 F4:1 D4:1 G4:4 | Ab4:3 G4:1 Eb4:2 C4:2 | C4:1 C4:.5 C4:.5 Eb4:1 G4:1 C5:4 | Db5:3 C5:1 Ab4:2 F4:2 | F#4:3 A4:1 D5:4 | C5:2 A4:2 F#4:4', 12, 122)
    bite = line('r:4 Bb5:1.5 G5:1.5 Bb5:1 | r:8 | r:4 Bb5:1.5 G5:1.5 Bb5:1 | r:8 | r:4 G5:1.5 Eb5:1.5 G5:1 | r:4 Ab5:1.5 F5:1.5 Ab5:1 | A5:1.5 F#5:1.5 A5:1 C6:1.5 A5:1.5 C6:1 | D6:4 r:4', 12, 104, .8)
    nearly = line('Bb4:3 G4:3 Bb4:2 | A4:3 F4:3 A4:2 | G4:7 r:1 | F#4:3 r:5 | Bb4:3 G4:3 Bb4:2 | A4:3 F4:3 C5:2 | C5:3 Ab4:3 C5:2 | A4:3 r:5', 20, 104, .98)
    cut = line(jeer, 23, 112, .8)+line(jeer, 27, 120, .8)
    end = line('C5:1.5 Eb5:1.5 G5:1 Eb5:1.5 C5:2.5 | Db5:1.5 F5:1.5 Ab5:1 F5:1.5 Db5:2.5 | F#5:1.5 D5:1.5 F#5:1 A5:1.5 F#5:1.5 A5:1', 36, 120, .86)+line(laugh, 39, 120, .8)
    horns = line('G4:4 F#4:4 | G4:4 D4:4 | Ab4:4 G4:4 | G4:4 Bb4:4 | G4:4 F4:4 | Eb4:4 G4:4 | Ab4:4 C5:4 | A4:4 F#4:4', 28, 116, .95)
    bass, stab, low, choir, harp = [], [], [], [], []
    for b, c in enumerate(H):
        r, th, f = triad(c); R = near(r, 27); sec = 0 if b < 4 else 1 if b < 12 else 2 if b < 20 else 3 if b < 28 else 4
        if b < 2: harp += [(b*BAR+12*k, near((r, f, th, f)[k % 4], (55, 62, 67, 62)[k % 4]), 11, 58) for k in range(8)]; continue
        if sec == 0: bass += fig(b, R, 'r.....r.r.r.r.rr' if b == 2 else 'r.r.r.r.rrrrnnxx', 118); continue
        bass += fig(b, R, {1: 'r.rr.rrrr.rr.rno', 2: 'r.rrr.rrr.rrr.nn', 3: 'r.....r.....r...', 4: 'rorr.rrorrrr.rxo'}[sec] if (sec, b) not in ((3, 23), (3, 27)) else 'r.......rrrrnnxx', 118)
        if sec in (1, 4): stab += [(b*BAR+6*k, near(n, lo), 9, 94) for k in (0, 3, 6, 8, 11, 14)[:6 if sec == 4 else 3] for n, lo in ((th, 53), (f, 57))]; low += fig(b, near(r, 41), 'r..r..r.r..r..r.', 86)
        elif sec == 2: low += fig(b, near(r, 41), 'rrrrrrrrrrrrrrnn', 80); choir += [(b*BAR, near(f, 57), BAR-2, 92), (b*BAR, near(th, 53), BAR-2, 86)]
        else: choir += [(b*BAR, near(th, 53), BAR-2, 74), (b*BAR, near(f, 57), BAR-2, 70)]; harp += [(b*BAR+12*k, near((r, f, th, f)[k % 4], (55, 62, 67, 62)[k % 4]), 11, 70 if k % 4 == 0 else 56) for k in range(8 if b not in (23, 27) else 4)]
    run = ['K.hKS.hKK.hKS.hs', 'K.hKS.hKKKhKS.SS']; drums = [(2*BAR, 49, 48, 124)]+kit(['K.....K.S...S.S.', 'K.S.K.S.KKSSLMTT'], 2)
    for a, n in ((4, 8), (12, 8), (28, 12)): drums += [(a*BAR, 49, 48, 124)]+kit([run[k % 2] if k % 8 != 7 and k != n-1 else 'KKSSLLLLMMMMTTSS' for k in range(n)], a)
    drums += kit(['K.....h.....K...', 'K.....h...h.K...', 'K.....h.....K...', 'K.......KKSSLMTT', 'K.....h.....K...', 'K.....h...h.K...', 'K...K...K...K...', 'K.......SSSSLMTT'], 20)
    voice = lead+a1+bite+cut+a2+end
    for q in ((PULSE, 80, 60, voice), (STRINGS, 112, 50, up(lead+a1+cut+a2+end, -12, -4)), (BRASS, 124, 70, B+horns), (OBOE, 112, 72, was+nearly), (BELL, 70, 84, up(was+nearly, 12, -22)), (BASS, 112, 64, bass), (STRINGS, 74, 82, stab+low), (CHOIR, 92, 60, choir), (HARP, 74, 92, harp), (DRUMS, 92, 64, drums)): s.part(*q)
    s.tune = a1+B+nearly+a2; return s


def long_dark_road(slot=31):
    """The Long Dark Road: walking Nereth. E minor at a march, with a tune made to be remembered: up a step, up to the fifth, and home the long way. The middle looks at the moon, then the road goes on.
    Replaced Under the Pale Moon, which only drifted."""
    H = ('Em D  Em D C B Em C Am B  Em G D Em C D Am Em  C Cm G Em F Dm Am B  Am Em F C Dm Am B B  Em D C B Em C Am B').split()
    s = Song('The Long Dark Road', 120, len(H), slot); s.chords, s.loop = H, 2
    A = 'E5:3 F#5:1 G5:2 B5:2 | A5:3 G5:1 F#5:2 D5:2 | E5:3 D5:1 C5:2 G5:2 | F#5:6 r:2 | E5:3 F#5:1 G5:2 B5:2 | C6:3 B5:1 A5:2 G5:2 | A5:2 B5:2 C6:3 A5:1 | B5:6 r:2'
    a1 = line(A, 2, 110, .96); a3 = line(A, 34, 116, .96)
    a2 = line('B5:3 A5:1 G5:2 E5:2 | D6:3 C6:1 B5:2 G5:2 | A5:3 B5:1 A5:2 F#5:2 | G5:6 r:2 | E5:2 G5:2 C6:3 B5:1 | A5:3 F#5:1 D5:4 | C6:2 B5:2 A5:2 C5:2 | E5:6 r:2', 10, 112, .96)
    moon = line('G5:4 E5:2 C5:2 | G5:4 Eb5:2 C5:2 | D5:3 E5:1 D5:2 B4:2 | G5:6 r:2 | A5:4 F5:2 C5:2 | F5:3 E5:1 D5:4 | E5:2 C5:2 A4:4 | B4:6 r:2', 18, 102, .97)
    horn = line('A3:3 C4:1 E4:4 | G4:3 F#4:1 E4:4 | F4:3 A4:1 C5:4 | G4:4 E4:2 C4:2 | D4:3 F4:1 A4:4 | C5:3 B4:1 A4:4 | B4:3 C5:1 B4:2 A4:2 | F#4:4 D#4:4', 26, 116)
    sky = line('E5:4 C5:4 | B4:4 G5:4 | A5:4 F5:4 | E5:4 G5:4 | F5:4 A5:4 | E5:4 A5:4 | F#5:4 D#5:4 | B4:2 D#5:2 F#5:4', 26, 92, .98)
    answer = line('r:8 | r:4 F#4:2 A4:2 | r:4 E4:2 C4:2 | B3:4 D#4:4 | r:8 | r:4 E4:2 G4:2 | r:4 E4:2 C4:2 | D#4:4 F#4:4', 2, 84)+line('G4:4 E4:4 | G4:4 B4:4 | F#4:4 D4:4 | E4:4 B4:4 | C5:4 G4:4 | F#4:4 A4:4 | E4:4 E4:4 | G4:4 E4:4', 10, 90)
    answer += line('G4:4 E4:4 | F#4:4 A4:4 | G4:4 E4:4 | D#4:4 F#4:4 | G4:4 B4:4 | G4:4 E4:4 | C5:4 E4:4 | F#4:2 A4:2 D#5:4', 34, 94)
    bass, pad, harp, timp, bell = [], [], [], [], []
    for b, c in enumerate(H):
        r, th, f = triad(c); R = near(r, 38); sec = 0 if b < 2 else 1 if b < 10 else 2 if b < 18 else 3 if b < 26 else 4 if b < 34 else 5
        lo = near(r, 28)
        bass += [(b*BAR, lo, 44, 96), (b*BAR+48, near(f, 28), 40, 84)] if sec == 3 else fig(b, lo, 'r.ro.rfo' if b % 2 else 'r.ro.rof', 108, .8)
        pad += [] if sec in (3, 5) else [(b*BAR, near(th, 53), BAR-3, 66), (b*BAR, near(f, 57), BAR-3, 60)] if sec == 4 else [(b*BAR+12*k, near(n, lw), 9, 70 if k in (0, 6) else 58) for k in (0, 3, 6) for n, lw in ((th, 53), (f, 57))]
        ar = [near(r, 60)]; ar += [near(th, ar[0]+1), near(f, ar[0]+1), ar[0]+12, near(th, ar[0]+13)]
        if sec in (0, 2, 3, 5): harp += [(b*BAR+12*k, ar[o], 11, 72 if k % 4 == 0 else 56) for k, o in enumerate((0, 1, 2, 3, 4, 3, 2, 1))]
        if sec != 3: timp += [(b*BAR, R, 20, 96), (b*BAR+36, R, 8, 62), (b*BAR+48, near(f, 38), 18, 78)]
        if sec == 3 and b % 2 == 0: bell += [(b*BAR, near(r, 84), 12, 74), (b*BAR+24, near(f, 79), 12, 60), (b*BAR+48, near(th, 84), 12, 54)]
    soft = lambda q: [(a, k, l, int(v*(.62 if k != 36 else .8))) for a, k, l, v in q]; m = ['K..sS.s.K.s.S.ss', 'K..sS.s.K.ssS.S.']; drums = soft(kit(['K..sS.s.K.s.S.ss', 'K.S.S.ssSSSSSSSS'], 0))
    for a in (2, 10, 26, 34): drums += [(a*BAR, 49, 48, 74)]+soft(kit([m[k % 2] if k != 7 else 'K.S.S.ssSSSSSSSS' for k in range(8)], a))
    drums += soft(kit(['K.......h.......']*7+['K...S...SSSSSSSS'], 18))
    tune = a1+a2+a3; lead = tune+sky
    # the last time round the tune is not alone: horns under it in thirds and sixths, the choir behind, and a run of the flute into each long note
    under = line('G4:3 A4:1 B4:2 G4:2 | F#4:3 E4:1 D4:2 A4:2 | G4:3 G4:1 E4:2 E4:2 | D#4:6 r:2 | G4:3 A4:1 B4:2 G4:2 | E4:3 G4:1 E4:2 E4:2 | E4:2 G4:2 A4:3 E4:1 | D#4:6 r:2', 34, 104, .96)
    runs = [(a+72+6*k, pitch(n), 6, 70+3*k) for a, ns in ((5*BAR, 'F#5 G5 A5 B5'), (9*BAR, 'B5 C6 D6 D#6'), (37*BAR, 'F#5 A5 B5 D#6')) for k, n in enumerate(ns.split())]
    choir = [(b*BAR, near(triad(H[b])[v], 55+4*i), BAR-2, 62+(12 if b >= 34 else 0)-4*i) for b in [*range(18, 26), *range(34, 42)] for i, v in enumerate((1, 2))]
    for q in ((STRINGS, 116, 58, lead), (FLUTE, 100, 70, moon+runs+[(a, k, l, v-24) for a, k, l, v in a2+a3]), (BRASS, 104, 74, horn+under), (OBOE, 66, 40, answer), (BASS, 100, 64, bass), (STRINGS, 66, 80, pad), (HARP, 66, 90, harp+[(a, k-12, l, v) for a, k, l, v in bell]), (TIMPANI, 84, 56, timp), (CHOIR, 84, 92, choir), (DRUMS, 74, 64, drums)): s.part(*q)
    s.tune = tune+moon+horn; return s


def heart_of_calamity(slot=13):
    """The Heart of Calamity, made again: Heart. E minor with the half step above it. The first two bars are the ones the older piece opened with, which were good; that piece then never came back to them
    ("build around it", the author, 24 December 2026). The pulse is a heartbeat, two knocks and a wait, in the drums, the timpani and the bass from the first bar to the last; in the middle it is all there is."""
    H = ('Em Em C B  Em Em F B Em Em F B  Am Am Bb E C F Am B  Em F Gm F Em F Am B  Em Em F F Em Em B B  Em Em F B Am Am F B  F F B B').split()
    s = Song('The Heart of Calamity', 138, len(H), slot); s.chords, s.loop = H, 4
    first = 'B4:4.5 G5:1 E5:.5 D5:1.5 G5:.5 | F#5:2 B4:1.5 E4:2 D#4:.5 E4:2'
    A = first+' | C5:4.5 A5:1 F5:.5 E5:1.5 A5:.5 | B5:2 F#5:1.5 D#5:2.5 F#5:2 | B4:4.5 G5:1 E5:.5 D5:1.5 G5:.5 | B5:2 G5:1.5 E5:2 D#5:.5 E5:2 | C6:3 B5:1 A5:2 F5:2 | F#5:5 D#5:1 E5:1 F#5:1'
    A2 = 'E5:4.5 C6:1 A5:.5 G5:1.5 C6:.5 | B5:2 E5:1.5 A4:2 G#4:.5 A4:2 | F5:4.5 D6:1 Bb5:.5 A5:1.5 D6:.5 | E6:2 B5:1.5 G#5:2.5 B5:2 | E6:3 D6:1 C6:2 G5:2 | F6:3 E6:1 C6:2 A5:2 | C6:1.5 B5:1.5 A5:1 E5:4 | D#5:2 F#5:2 A5:2 B5:2'
    A3 = first+' | C5:4.5 A5:1 F5:.5 E5:1.5 A5:.5 | B5:2 F#5:1.5 D#5:2.5 F#5:2 | E5:4.5 C6:1 A5:.5 G5:1.5 C6:.5 | E6:2 C6:1.5 A5:2 G#5:.5 A5:2 | C6:3 B5:1 A5:2 F5:2 | F#5:2 A5:2 B5:2 D#6:2'
    a0, a1, a2, a3 = line(first+' | E4:4 G4:4 | D#4:3 F#4:3 B4:2', 0, 104, .98), line(A, 4, 116, .95), line(A2, 12, 118, .95), line(A3, 36, 122, .95)
    end = line('F5:1.5 A5:1.5 C6:1 A5:1.5 C6:1.5 F6:1 | E6:2 C6:2 A5:2 F5:2 | D#5:1.5 F#5:1.5 B5:1 F#5:1.5 B5:1.5 D#6:1 | F#6:4 D#6:4', 44, 120, .9)
    horns = line('r:8 | B3:1.5 B3:2.5 G3:4 | A3:4 C4:4 | B3:1.5 B3:2.5 D#4:4 | r:8 | E4:1.5 E4:2.5 B3:4 | C4:4 F4:4 | D#4:1.5 D#4:2.5 B3:4 | r:8 | A3:1.5 A3:2.5 E4:4 | F4:4 D4:4 | E4:1.5 E4:2.5 G#4:4 | G4:4 E4:4 | A4:4 F4:4 | E4:1.5 E4:2.5 C4:4 | B3:4 F#4:4', 4, 108, .95)
    B = line('E4:3 B3:1 G4:3 E4:1 | F4:3 C4:1 A4:4 | G4:3 D4:1 Bb4:3 G4:1 | A4:4 F4:4 | E4:3 B3:1 G4:3 B4:1 | C5:3 A4:1 F4:4 | E5:3 C5:1 A4:4 | B4:4 D#5:4', 20, 124, .96)
    alone = line('B4:8 | G5:2 E5:2 D5:4 | C5:8 | A5:2 F5:2 E5:4 | F#5:4 B4:4 | E5:8 | D#5:8 | F#5:4 A5:4', 28, 100, .98)
    bass, low, high, choir, timp, bell = [], [], [], [], [], []
    for b, c in enumerate(H):
        r, th, f = triad(c); R = near(r, 27); sec = 0 if b < 4 else 1 if b < 12 else 2 if b < 20 else 3 if b < 28 else 4 if b < 36 else 5
        knock = [(b*BAR+k, near(q, 36), 14, v) for k, q, v in ((0, r, 108), (18, r, 88), (48, r, 100), (66, r, 80))]
        timp += knock if sec != 4 else knock[:2] if b < 34 else knock
        if sec in (0, 4): bass += [(b*BAR+k, R, 12, v) for k, v in ((0, 118), (18, 100), (48, 110), (66, 92))][:4 if sec == 0 or b >= 34 else 2]
        else: bass += fig(b, R, {1: 'r..r..r.r..r..o.', 2: 'r..r..o.r..r..f.', 3: 'r.rr.rr.r.rr.rnn', 5: 'r..ro.r.r..ro.nr'}[sec], 118, .85)
        if sec in (1, 2, 5): low += fig(b, near(r, 41), 'r.rrf.r.r.rrn.r.' if b % 2 else 'r.rrf.r.r.rrf.r.', 90)
        elif sec == 3: high += fig(b, near(r, 64), 'rfoforfnrfofvfnf', 84); low += [(b*BAR, near(r, 41), BAR-3, 80)]
        elif sec == 4 and b >= 32: low += fig(b, near(r, 41), 'r...r...r.r.r.r.' if b < 34 else 'rrrrrrrrrrrrrrrr', 60+8*(b-32))
        if sec in (0, 4): choir += [(b*BAR, near(th, 53), BAR-2, 80), (b*BAR, near(f, 57), BAR-2, 76)]
        elif sec in (2, 5): choir += [(b*BAR, near(th, 59), BAR-2, 94), (b*BAR, near(f, 62), BAR-2, 88)]
        elif sec == 3: choir += [(b*BAR, near(f, 57), BAR-2, 84)]
        if sec in (0, 1, 5) and b % 4 == 0: bell += [(b*BAR, near(r, 76), 20, 92), (b*BAR+18, near(r, 76), 20, 70)]
    beat = ['K..K..S.K..K..S.', 'K..K..S.K..KS.SS']; soft = lambda q: [(a, k, l, int(v*.8)) for a, k, l, v in q]
    drums = [(0, 49, 48, 108)]+kit(['K..K....K..K....']*3+['K..K..S.KKSSLMTT'], 0)
    for a, n in ((4, 8), (12, 8), (20, 8), (36, 12)): drums += [(a*BAR, 49, 48, 124)]+kit([beat[k % 2] if k % 8 != 7 and k != n-1 else 'KKSSLLLLMMMMTTSS' for k in range(n)], a)
    drums += soft(kit(['K..K............']*6, 28))+kit(['K..K....K..K..S.', 'K..KS.S.KKSSLMTT'], 34)
    lead = a0+a1+a2+alone+a3+end
    # how loud each part of it is: hardly more than the heart to begin with, quieter still in the middle, and everything at the end
    size = lambda b: (.5, .5, .56, .66)[b] if b < 4 else .82 if b < 12 else .9 if b < 20 else .97 if b < 28 else (.42, .42, .44, .46, .5, .54, .64, .8)[b-28] if b < 36 else 1
    shape = lambda q, floor=0: [(a, k, l, max(24, round(v*max(floor, size(a//BAR))))) for a, k, l, v in q]
    lead, high, horns, B, a3h, bass, low, choir, bell = map(shape, (lead, high, horns, B, up(a3, -12, -12), bass, low, choir, bell+up(alone, 12, -26))); timp, drums = shape(timp, .6), shape(drums, .6); reed = shape(up(a0+a1, -12, -14)+alone)
    for q in ((STRINGS, 120, 56, lead+high), (BRASS, 122, 72, horns+B+a3h), (OBOE, 92, 44, reed), (BASS, 116, 64, bass), (STRINGS, 82, 84, low), (CHOIR, 106, 60, choir), (BELL, 80, 90, bell), (TIMPANI, 104, 56, timp), (DRUMS, 94, 64, drums)): s.part(*q)
    s.tune = a1+a2+B+a3; return s


NEW = {'overworld': long_dark_road, 'mystery_battle': every_road, 'wraith_battle': nobody_left, 'ash_jenna_battle': watch_it_burn, 'heart_battle': heart_of_calamity}
NEW.pop('wraith_battle')                            # You Let Go took its place (compose_four.py, 29 December 2026)
C.PIECES.update(NEW)                                # approved by the author on 24 December 2026

WAITING = {}                                       # written, not heard by the author yet


def check(s):
    """how many notes sound at once (the game mixes eight; the pulse is free), and how often the tune's long and leading notes are not in the chord"""
    ev = [(a, 1) for g, v, n, q in s.parts if g != PULSE for a, k, l, w in q]+[(a+l, -1) for g, v, n, q in s.parts if g != PULSE for a, k, l, w in q]; now = 0; hist = []
    for a, d in sorted(ev): now += d; hist.append(now)
    off = [(a//BAR, k) for a, k, l, v in s.tune if (a % 48 == 0 and l >= 20) and k % 12 not in triad(s.chords[a//BAR])]
    return dict(most=max(hist), crowded=round(sum(h > 8 for h in hist)/len(hist), 2), seconds=round(s.bars*s.us/1e6), off=len(off), of=sum(a % 48 == 0 and l >= 20 for a, k, l, v in s.tune), where=off[:10])


if __name__ == '__main__':
    for n, f in {**NEW, **WAITING}.items(): s = f(); print(n, s.title, len(s.bytes()), len(s.tracks), check(s))
