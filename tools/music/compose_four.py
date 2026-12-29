#!/usr/bin/env python3
"""Two battle pieces the author asked for on 29 December 2026: one for Makaria, Keres, Melinoe and Alecto, one for Menardi Atropos. Original music; the game's own instruments. Not in the game until the author has heard them."""
from compose_nereth import (BAR, BASS, BELL, BRASS, CHOIR, DRUMS, FLUTE, HARP, OBOE, PIZZ, PULSE, STRINGS, TIMPANI, Song, line, near, pitch)
from compose_dark import triad, fig, kit, up, check


def one_more(slot=70):
    """There's Always One More: the four of Namaris. C sharp minor. It opens with Makaria counting: one stroke of the bell, then two, three, four. Each of them then has eight bars to herself over the same eight
    chords: Keres (flute, running), Alecto (horns, hitting), Melinoe (oboe, sweet and not to be believed), Makaria (strings, slow). The four tunes were written to fit, and at the end all four are played at once."""
    R8 = 'C#m A F#m G# C#m A D G#'.split(); H = ['C#m', 'C#m', 'D', 'G#']+R8*5+['C#m', 'A', 'D', 'G#']; s = Song("There's Always One More", 160, len(H), slot); s.chords, s.loop = H, 4
    keres = 'G#5:1 C#6:1 E6:1 C#6:1 G#5:1 C#6:1 D#6:1 E6:1 | E6:1.5 C#6:1.5 A5:1 C#6:2 E6:2 | F#6:1 E6:1 C#6:1 A5:1 F#5:1 A5:1 C#6:1 F#6:1 | D#6:1.5 C6:1.5 G#5:1 D#6:3 r:1 | E6:1 D#6:1 C#6:1 G#5:1 E6:1 D#6:1 C#6:1 B5:1 | A5:1 B5:1 C#6:1 E6:1 A6:2 E6:2 | F#6:1.5 D6:1.5 A5:1 D6:1 E6:1 F#6:1 A6:1 | G#6:2 F#6:1 D#6:1 C6:2 G#5:2'
    alecto = 'C#4:1 r:.5 C#4:.5 C#4:1 D4:2 C#4:1 G#3:2 | A3:1.5 A3:1.5 C#4:1 E4:3 C#4:1 | F#3:1 r:.5 F#3:.5 F#3:1 G#3:2 A3:1 C#4:2 | G#3:1.5 G#3:1.5 C4:1 D#4:4 | E4:1 r:.5 E4:.5 E4:1 F#4:2 E4:1 C#4:2 | A3:1.5 C#4:1.5 E4:1 A4:4 | D4:1 r:.5 D4:.5 D4:1 E4:2 F#4:1 A4:2 | G#4:2 F#4:1 D#4:1 C4:4'
    melinoe = 'G#4:3 A4:1 G#4:2 E4:2 | E4:3 F#4:1 A4:4 | A4:3 B4:1 A4:2 F#4:2 | G#4:6 r:2 | G#4:3 A4:1 B4:2 C#5:2 | C#5:3 B4:1 A4:2 E4:2 | F#4:3 E4:1 D4:2 F#4:2 | D#4:4 G#4:4'
    makaria = 'C#5:6 D#5:2 | E5:4 C#5:4 | A4:4 C#5:4 | D#5:8 | G#5:6 F#5:2 | E5:4 C#5:4 | D5:4 F#5:4 | G#5:4 C5:4'
    K, A, L, M = (lambda b, v=112: line(keres, b, v, .88)), (lambda b, v=120: line(alecto, b, v, .9)), (lambda b, v=106: line(melinoe, b, v, .97)), (lambda b, v=116: line(makaria, b, v, .98))
    count = [(b*BAR+18*k, pitch('C#6'), 14, 104-6*k) for b in range(4) for k in range(b+1)]; count += [(a+44*BAR, k, l, v-8) for a, k, l, v in count]     # one, two, three, four; and again before it goes round
    flute = K(4)+up(L(20, 72), 12)+K(36, 104)
    strings = line('G#4:8 | G#4:8 | A4:8 | C5:4 D#5:4', 0, 78, .98)+up(K(4, 92), -12)+M(28, 118)+M(36, 118)+line('E5:4 G#5:4 | A5:4 E5:4 | F#5:4 A5:4 | G#5:2 D#5:2 C5:2 G#4:2', 44, 116, .96)
    horns = A(12)+line('C#4:4 G#3:4 | A3:8 | F#3:4 A3:4 | G#3:8 | C#4:4 E4:4 | C#4:8 | D4:4 A3:4 | G#3:4 C4:4', 28, 92, .97)+A(36, 116)+line('C#4:1.5 C#4:1.5 G#3:1 C#4:4 | A3:1.5 A3:1.5 E4:1 C#4:4 | D4:1.5 D4:1.5 A3:1 F#4:4 | G#3:1 G#3:1 C4:1 C4:1 D#4:1 D#4:1 G#4:2', 44, 118)
    oboe = L(20)+L(36, 100)
    bass, low, choir, harp, timp = [], [], [], [], []
    for b, c in enumerate(H):
        r, th, f = triad(c); R = near(r, 27); sec = 0 if b < 4 else min((b-4)//8+1, 6)
        bass += {0: [(b*BAR, R, BAR-4, 84+8*b)], 3: [(b*BAR, R, 44, 96), (b*BAR+60, near(f, 27), 30, 78)]}.get(sec) or fig(b, R, {1: 'r.rrr.rrr.rrr.of', 2: 'r.rr.nr.r.rr.rnn', 4: 'r..r..r.r..r..f.', 5: 'r.rrr.rrr.rrr.of', 6: 'rrr.rrr.rrr.rfof'}[sec], 116, .8)
        if sec == 1: low += [(b*BAR+6*k, near(n, w), 8, 84) for k in (4, 12) for n, w in ((th, 52), (f, 56))]
        elif sec == 2: low += fig(b, near(r, 41), 'rrrrrnrrrrrrrrnn', 88)
        elif sec in (4, 5): low += fig(b, near(r, 41), 'r.rrf.rrr.rrf.rr', 78)
        if sec == 3: harp += [(b*BAR+12*k, near((r, f, th, f)[k % 4], (56, 63, 68, 63)[k % 4]), 11, 72 if k % 4 == 0 else 56) for k in range(8)]
        if sec in (0, 2, 4, 5, 6): choir += [(b*BAR, near(th, 53), BAR-3, {0: 62+8*b, 2: 84, 4: 92, 5: 78, 6: 92}[sec])]+([(b*BAR, near(f, 58), BAR-3, {0: 58+8*b, 2: 80, 4: 88, 6: 88}[sec])] if sec != 5 else [])
        if sec in (2, 4, 6): timp += [(b*BAR, near(r, 36), 18, 110), (b*BAR+36, near(r, 36), 10, 84), (b*BAR+72, near(f, 36), 14, 96)]
    drums = kit(['L.......L.......', 'L...L...L...L...', 'L.L.L.L.L.L.L.L.', 'LLLLMMMMTTTTSSSS'], 0); turn = 'KKSSLLLLMMMMTTSS'
    for a, n, p in ((4, 8, ('K.hhS.hhK.KhS.hs', 'K.hhS.hhKhKhS.SS')), (12, 8, ('K..KS..KK.K.S..K', 'K..KS..KK.K.S.SS')), (28, 8, ('K..h..S.K..h..S.', 'K..h..S.K..hK.SS')), (36, 12, ('K.hKS.hKK.hKS.hs', 'K.hKS.hKKKhKS.SS'))): drums += [(a*BAR, 49, 48, 122)]+kit([p[k % 2] if k % 8 != 7 and k != n-1 else turn for k in range(n)], a)
    drums += kit(['K.......h...h...']*7+['K...K...SSSSLMTT'], 20)
    for q in ((BELL, 100, 64, count+up(M(28, 74), 12)), (FLUTE, 118, 84, flute), (STRINGS, 116, 50, strings), (BRASS, 122, 72, horns), (OBOE, 116, 40, oboe), (BASS, 110, 64, bass), (STRINGS, 72, 84, low+harp), (CHOIR, 96, 60, choir), (TIMPANI, 92, 56, timp), (DRUMS, 90, 64, drums)): s.part(*q)
    s.tune = K(4)+A(12)+L(20)+M(28); return s


def cut_short(slot=71):
    """Cut Short: Menardi Atropos. F sharp minor. She is amused and in no hurry. Her tune leans on each long note from a half step under it, like somebody smiling; and every fourth bar all of it is cut off in the middle,
    drums and all, with two snips of the shears in the silence. Nobody else's theme stops."""
    H = 'F#m F#m G C#  F#m F#m D C# F#m Bm G C#  F#m G F#m C# Bm F#o D C#  F#m F#m Bm F#m D G C# C#  F#m F#m D C# F#m Bm G C#  D G C# C#'.split(); s = Song('Cut Short', 150, len(H), slot); s.chords, s.loop = H, 4
    A = ('C#5:1.5 C5:.5 C#5:1 A4:1 F#4:2 r:1 F#4:1 | A4:1.5 G#4:.5 A4:1 C#5:1 F#5:3 r:1 | F#5:1.5 F5:.5 F#5:1 D5:1 A4:2 D5:1 F#5:1 | F5:1 G#5:1 C#5:2 r:4 '
         '| C#5:1.5 C5:.5 C#5:1 F#5:1 A5:2 r:1 A5:1 | B5:1.5 A#5:.5 B5:1 F#5:1 D5:3 r:1 | G5:1.5 F#5:.5 G5:1 B5:1 D6:2 B5:1 G5:1 | G#5:1 F5:1 C#5:2 r:4')
    a1, a2 = line(A, 4, 118, .9), line(A, 28, 122, .9)
    B = line('F#3:1 F#3:.5 F#3:.5 A3:1 F#3:1 C#4:4 | D4:1.5 B3:1.5 G3:1 B3:4 | F#3:1 F#3:.5 F#3:.5 A3:1 C#4:1 F#4:4 | F4:2 C#4:2 r:4 | D4:1 D4:.5 D4:.5 F#4:1 D4:1 B4:4 | C5:1.5 A4:1.5 F#4:1 C4:4 | D4:1 F#4:1 A4:1 D5:1 F#5:2 D5:2 | C#5:2 G#4:2 r:4', 12, 122, .94)
    smile = line('C#5:4 A4:3 G#4:1 | F#4:6 r:2 | D5:4 B4:3 A#4:1 | A4:6 r:2 | F#5:4 D5:4 | B4:3 A4:1 G4:4 | G#4:4 F4:4 | C#5:2 r:6', 20, 108, .98)
    laugh = line('r:4 C#6:.5 C6:.5 B5:.5 A5:.5 F#5:1 r:1 | r:8 | r:4 D6:.5 C#6:.5 C6:.5 A5:.5 F#5:1 r:1', 21, 92, .7)
    end = line('F#5:1 D5:1 A5:1 F#5:1 D6:2 A5:2 | G5:1 B5:1 D6:1 B5:1 G6:2 D6:2 | F6:1.5 C#6:1.5 G#5:1 F5:1.5 G#5:1.5 C#6:1 | F6:1 G#6:1 C#6:2 r:4', 36, 120, .9)
    horns = line('F#3:4 A3:4 | F#3:4 C#4:4 | D4:4 A3:4 | C#4:4 r:4 | F#3:4 C#4:4 | B3:4 F#4:4 | G4:4 D4:4 | C#4:4 r:4 | D4:4 F#4:4 | G4:4 B4:4 | G#4:4 F4:4 | C#4:4 r:4', 28, 112, .96)
    stops = {3, 7, 11, 15, 19, 27, 31, 35, 39}; bass, low, choir, stab, harp = [], [], [], [], []
    for b, c in enumerate(H):
        r, th, f = triad(c); R = near(r, 29); sec = 0 if b < 4 else 1 if b < 12 else 2 if b < 20 else 3 if b < 28 else 4
        if b in stops: bass += fig(b, R, 'r.rnr...........', 120, .8); low += fig(b, near(r, 41), 'r.rnr...........', 88); stab += [(b*BAR, near(n, w), 40, 94) for n, w in ((th, 53), (f, 57))]; continue
        if b == 0: bass += [(0, R, 20, 122)]; stab += [(0, near(n, w), 18, 104) for n, w in ((r, 54), (r+1, 55))]; continue
        bass += fig(b, R, {0: 'r.rnr.b.r.rxf.n.', 1: 'r.rnr.b.r.rxf.n.', 2: 'r.rr.rnnr.rr.rxx', 3: 'r.....r.f.....n.', 4: 'r.rnr.brr.rxf.nn'}[sec], 118, .8)
        if sec in (1, 4): low += fig(b, near(r, 41), 'r.rnr.b.r.rxf.n.', 84); stab += [(b*BAR+6*k, near(n, w), 8, 86) for k in (6, 14) for n, w in ((th, 53), (f, 57))]
        elif sec == 2: low += fig(b, near(r, 41), 'rrrrrrnnrrrrrrxx', 84)
        elif sec == 3: harp += [(b*BAR+12*k, near((r, f, th, f)[k % 4], (54, 61, 66, 61)[k % 4]), 10, 70 if k % 4 == 0 else 54) for k in (0, 1, 2, 3, 4, 5, 6)]
        if sec: choir += [(b*BAR, near(th, 53), BAR-3, (88, 94, 66, 96)[sec-1]), (b*BAR, near(f, 57), BAR-3, (84, 90, 62, 92)[sec-1])] if sec != 1 else []
    snip = [(a, k, 5, v) for b in stops | {0} for at in (60, 78) for a, k, v in ((b*BAR+at, pitch('C#7')-12, 112), (b*BAR+at+4, pitch('G6')-12, 104))]
    drums = [(0, 49, 48, 122)]+kit(['K...............', 'k.h.k.h.k.h.k.hh', 'K.h.S.h.K.h.S.SS', 'K.KKS.....hh.hh.'], 0); p = ('K.hhS.h.K.KhS.hh', 'K.hhS.h.K.KhS.SS'); q2 = ('K.KhS.KhK.KhS.Kh', 'K.KhS.KhKKKhS.SS')
    for a, n, g in ((4, 8, p), (12, 8, q2), (28, 12, q2)): drums += [(a*BAR, 49, 48, 122)]+kit([g[k % 2] if k % 4 != 3 else 'K.KKS.....hh.hh.' for k in range(n)], a)
    drums += kit(['k.....h.k.....h.']*7+['K.........hh.hh.'], 20)
    for q in ((STRINGS, 120, 56, a1+a2+end), (BRASS, 124, 72, B+horns), (OBOE, 114, 60, up(a1, -12, -12)+smile+up(a2, -12, -10)), (BELL, 84, 88, laugh+up(smile, 12, -34)), (PIZZ, 110, 96, snip), (BASS, 114, 64, bass), (STRINGS, 76, 44, low+stab), (CHOIR, 98, 60, choir), (HARP, 76, 92, harp), (DRUMS, 92, 64, drums)): s.part(*q)
    s.tune = a1+B+smile; return s


def _body(s, H, secs, bass, low, bars_run, turn, crash=122, pad=(76, 72)):
    """what the three below share: a bass figure, an inner figure, held choir and drums by section. secs: (first bar, bars, bass figure, inner figure, drums or None, choir)"""
    B, L, C, T, D = [], [], [], [], []
    for a, n, bf, lf, dr, ch in secs:
        for b in range(a, a+n):
            r, th, f = triad(H[b]); R = near(r, 27)
            if bf: B += fig(b, R, bf, bass, .8)
            if lf: L += fig(b, near(r, 41 if lf[0] != '^' else 58), lf.lstrip('^'), low)
            if ch: C += [(b*BAR, near(th, 53), BAR-3, ch), (b*BAR, near(f, 58), BAR-3, ch-4)]
            if dr and bf: T += [(b*BAR, near(r, 36), 18, 106), (b*BAR+48, near(f, 36), 14, 82)]
        if dr: D += [(a*BAR, 49, 48, crash)]+kit([dr[k % len(dr)] if k % 8 != 7 and k != n-1 else turn for k in range(n)], a)
    return B, L, C, T, D


def you_let_go(slot=33):
    """You Let Go: the Vengeful Wraith, again (the author, 29 December 2026: "Wraith needs a new theme"). B flat minor. It begins with one flute, alone, like wind over a place where everybody is gone; then the strings run and never stop
    running, over a bass that walks down, and down, and down. The tune is not angry; it is somebody calling a name. In the middle the flute comes back with an oboe beside it, and for eight bars she has him again."""
    H = 'Bbm Bbm Gb F  Bbm Ab Gb F Bbm Ebm Gb F  Gb Ab Fm Bbm Ebm Gb F F  Bbm Fm Gb Db Ebm Bbm Gb F  Bbm Ab Gb F Bbm Ebm Gb F  Gb Ab F F'.split(); s = Song('You Let Go', 160, len(H), slot); s.chords, s.loop = H, 4
    A = 'Bb5:3 C6:1 Db6:4 | C6:3 Bb5:1 Ab5:4 | Bb5:3 Ab5:1 Gb5:2 Db5:2 | F5:4 A5:4 | Db6:3 C6:1 Db6:2 F6:2 | Gb6:3 F6:1 Eb6:4 | Db6:3 Eb6:1 Db6:2 Bb5:2 | C6:4 A5:4'
    a1, a2 = line(A, 4, 114, .97), line(A, 28, 122, .97); wind = line('Bb5:5 C6:1 Db6:2 | C6:3 Bb5:1 F5:4 | Gb5:6 Ab5:1 Bb5:1 | A5:4 C6:4', 0, 92, .98)
    B = line('Gb4:2 Bb4:2 Db5:4 | C5:3 Bb4:1 Ab4:4 | Ab4:2 C5:2 F5:4 | Db5:3 C5:1 Bb4:4 | Eb5:2 Gb5:2 Bb4:4 | Db5:3 Bb4:1 Gb4:4 | F4:2 A4:2 C5:2 F5:2 | A5:4 F5:4', 12, 122, .95)
    Q = line('F5:4 Db5:4 | C5:6 Ab4:2 | Bb4:4 Db5:4 | F5:6 r:2 | Gb5:4 Eb5:4 | Db5:6 Bb4:2 | Bb4:2 Db5:2 Gb5:4 | F5:4 A5:4', 20, 104, .98); him = line('Db5:4 Bb4:4 | Ab4:6 F4:2 | Gb4:4 Bb4:4 | Ab4:6 r:2 | Bb4:4 Gb4:4 | F4:6 Db4:2 | Gb4:4 Bb4:4 | A4:4 C5:4', 20, 90, .98)
    end = line('Gb5:2 Bb5:2 Db6:4 | Eb6:4 C6:4 | F6:4 C6:4 | A5:2 C6:2 F6:4', 36, 120, .96)
    horns = line('Bb3:4 F4:4 | Ab3:4 Eb4:4 | Gb3:4 Db4:4 | F3:4 C4:4 | Bb3:4 F4:4 | Eb4:4 Bb4:4 | Gb4:4 Db4:4 | F4:4 A4:4 | Gb4:4 Bb4:4 | Ab4:4 C5:4 | A4:4 F4:4 | C5:4 A4:4', 28, 114, .96)
    beat = ('K.hKS.h.K.hKS.hh', 'K.hKS.h.KKhKS.SS')
    bass, low, choir, timp, drums = _body(s, H, ((4, 8, 'r.rrr.rrr.rrr.rf', 'rfoforfofofrfofo', beat, 0), (12, 8, 'rr.rr.rrrr.rr.rr', 'rrfrrofrrrfrrofr', beat, 84), (28, 8, 'r.rrr.rrr.rrr.rf', 'rfoforfofofrfofo', beat, 94), (36, 4, 'rrrrrrrrrrrrrrrr', 'rfoforfofofrfofo', beat, 98)), 116, 88, None, 'KKSSKKSSLLMMTTSS')
    harp = [(b*BAR+12*k, near((r, f, th, f)[k % 4], (58, 65, 70, 65)[k % 4]), 11, 70 if k % 4 == 0 else 54) for b in [*range(2, 4), *range(20, 28)] for r, th, f in (triad(H[b]),) for k in range(8)]; bass += [(b*BAR, near(triad(H[b])[0], 27), BAR-6, 84) for b in range(20, 28)]; choir += [(b*BAR, near(triad(H[b])[2], 58), BAR-3, 58) for b in range(20, 28)]
    drums += kit(['L.L.L.L.LLLLSSSS'], 27)
    for q in ((STRINGS, 122, 54, a1+a2+end), (FLUTE, 112, 80, wind+Q+[(a, k, l, v-26) for a, k, l, v in a2]), (BRASS, 124, 72, B+horns), (OBOE, 104, 44, him), (BASS, 112, 64, bass), (STRINGS, 84, 86, low), (CHOIR, 104, 60, choir), (HARP, 84, 92, harp), (TIMPANI, 90, 56, timp), (DRUMS, 88, 64, drums)): s.part(*q)
    s.tune = a1+B+Q+a2; return s


def on_the_list(slot=72):
    """On the List: Achlys. E flat minor, a march with nothing out of place. She is calm, and she is never in doubt: the horns speak in one stiff rhythm and the snare agrees with them. In the middle a choir sings Vaelen's tune
    the way a believer would, as a hymn; then the drums call her back to work."""
    H = 'Ebm Ebm E Bb  Ebm Abm Bb Ebm Ebm B E Bb  Abm Ebm Gb Bb Abm Ebm E Bb  Ebm Ebm E Bb Ebm Abm Bb Bb  Ebm Abm Bb Ebm Ebm B E Bb  E Ebm Bb Bb'.split(); s = Song('On the List', 140, len(H), slot); s.chords, s.loop = H, 4
    A = 'Eb4:1.5 Eb4:.5 Eb4:2 Gb4:1.5 F4:.5 Eb4:2 | Ab4:3 Gb4:1 Ab4:2 Eb4:2 | D4:1.5 D4:.5 D4:2 F4:1.5 Eb4:.5 D4:2 | Eb4:4 Bb3:4 | Bb4:1.5 Bb4:.5 Bb4:2 Gb4:1.5 Bb4:.5 Eb5:2 | D#5:3 C#5:1 B4:2 F#4:2 | E4:1.5 E4:.5 G#4:2 B4:2 E5:2 | D5:4 Bb4:4'
    a1, a2 = line(A, 4, 122, .9), line(A, 28, 124, .9)
    B = line('Eb5:3 Db5:1 B4:4 | Bb4:3 Ab4:1 Gb4:4 | Db5:3 Eb5:1 Db5:2 Bb4:2 | D5:4 F5:4 | Eb5:3 F5:1 Ab5:4 | Gb5:3 F5:1 Eb5:4 | E5:3 Eb5:1 B4:2 G#4:2 | Bb4:4 D5:4', 12, 118, .97)
    hymn = line('Bb4:2 Eb5:2 F5:2 Gb5:2 | F5:4 Eb5:4 | E5:4 Eb5:2 B4:2 | Bb4:8 | Bb5:4 Ab5:2 Gb5:2 | Ab5:4 Eb5:4 | F5:4 D5:4 | Bb4:4 D5:4', 20, 118, .99); under = line('Gb4:4 Bb4:4 | Bb4:4 Gb4:4 | G#4:4 E4:4 | F4:8 | Gb4:4 Bb4:4 | B4:4 Ab4:4 | Bb4:4 F4:4 | F4:4 Bb4:4', 20, 100, .98)
    end = line('E5:4 B4:4 | Eb5:4 Gb5:4 | F5:2 D5:2 Bb4:2 D5:2 | F5:4 Bb5:4', 36, 118, .96); blade = [(a, k+12, l, v-10) for a, k, l, v in a2]
    chant = [(b*BAR+x, pitch(p), 20, 104) for b in range(2) for x in (0, 24, 48) for p in ('Eb4', 'Bb4')]+[(2*BAR, pitch('E4'), BAR-3, 108), (2*BAR, pitch('B4'), BAR-3, 104), (3*BAR, pitch('D4'), BAR-3, 112), (3*BAR, pitch('Bb4'), BAR-3, 108)]
    beat = ('K.ssS.ssK.ssS.ss', 'K.ssS.ssKKssSSSS'); hard = ('K.KsS.ssK.KsS.Ss', 'K.KsS.ssKKKsSSSS')
    bass, low, choir, timp, drums = _body(s, H, ((4, 8, 'r...r.r.r...r.rr', 'r.rrr.r.r.rrr.r.', beat, 0), (12, 8, 'r.r.r.rrr.r.r.rr', 'rrrrfrrrrrrrfrrr', beat, 84), (28, 8, 'r.rrr.r.r.rrr.rr', 'r.rrr.r.r.rrr.r.', hard, 94), (36, 4, 'r.rrr.rrr.rrr.rr', 'rrrrfrrrrrrrfrrr', hard, 98)), 114, 90, None, 'SSSSSSSSLLMMTTSS')
    bass += [(b*BAR+48*k, near(triad(H[b])[2*k], 27), 42, 88) for b in range(20, 28) for k in (0, 1)]; bells = [(b*BAR, near(triad(H[b])[0], 77), 20, 100) for b in [0, 1, 2, 3, *range(20, 28, 2), 36, 38]]+[(a, k+12, 12, 66) for a, k, l, v in hymn]
    drums += kit(['................', 'K...K...K.......', 'ssssssssssssssss', 'SSSSSSSSSSSSSSSS'], 0)+kit(['K.......s.......']*7+['K...ssssSSSSSSSS'], 20)
    for q in ((BRASS, 126, 66, a1+a2+line('B3:4 G#3:4 | Bb3:4 Gb3:4 | Bb3:4 F4:4 | D4:4 F4:4', 36, 112)), (STRINGS, 118, 52, B+blade+end), (CHOIR, 116, 64, chant+hymn+choir), (OBOE, 92, 44, under), (BELL, 90, 88, bells), (BASS, 110, 64, bass), (STRINGS, 78, 86, low), (TIMPANI, 96, 56, timp), (DRUMS, 92, 64, drums)): s.part(*q)
    s.tune = a1+B+hymn; return s


def count_to_twenty(slot=73):
    """Count to Twenty: Lethe. It starts as the sort of tune a nice girl would hum, in B major, on a flute. Then something counts, quicker and quicker, and there are exactly twenty of them; and the same tune comes round the corner in the
    minor, running. She hums it again in the middle, as if nothing had happened, and counts again."""
    H = 'B E B F#  Bm Bm C F# Bm G C F#  Em Bm C F# Em Bm G F#  B E B F# B E C F#  Bm Bm C F# Bm G C F#  C C F# F#'.split(); s = Song('Count to Twenty', 166, len(H), slot); s.chords, s.loop = H, 4
    hum = 'D#5:2 F#5:1 D#5:1 B4:2 F#5:2 | G#5:2 B5:1 G#5:1 E5:4 | '; h1 = line(hum+'F#5:2 D#5:2 B4:4', 0, 96, .96); h2 = line(hum+'F#5:2 D#5:1 F#5:1 B5:4 | C#5:2 E5:1 C#5:1 A#4:4 | '+hum+'G5:2 E5:1 G5:1 C6:4', 20, 100, .96)
    A = ('D5:1 F#5:.5 D5:.5 B4:1 F#5:1 D5:1 F#5:.5 D5:.5 B4:1 F#5:1 | B5:1.5 A#5:.5 B5:1 F#5:1 D5:2 F#5:2 | G5:1 E5:.5 G5:.5 C6:1 G5:1 E5:1 G5:.5 E5:.5 C5:2 | C#6:1.5 A#5:1.5 F#5:1 A#5:2 C#6:2 '
         '| D6:1 B5:.5 D6:.5 F#6:1 D6:1 B5:2 F#5:2 | G5:1 B5:.5 G5:.5 D6:2 B5:1 G5:1 D5:2 | E5:1 G5:.5 E5:.5 C6:2 G5:2 E5:2 | F#5:1 A#5:1 C#6:1 E6:1 C#6:2 A#5:2')
    a1, a2 = line(A, 4, 118, .86), line(A, 28, 122, .86)
    B = line('E4:1 E4:.5 E4:.5 G4:1 E4:1 B4:4 | D4:1 D4:.5 D4:.5 F#4:1 D4:1 B3:4 | C4:1.5 E4:1.5 G4:1 C5:4 | A#4:2 F#4:2 C#4:4 | G4:1 G4:.5 G4:.5 B4:1 G4:1 E5:4 | D5:1.5 B4:1.5 F#4:1 B4:4 | G4:1 B4:1 D5:1 B4:1 G4:4 | F#4:2 A#4:2 C#5:4', 12, 122, .92)
    end = line('C6:1 G5:1 E5:1 G5:1 C6:2 G5:2 | E6:2 C6:2 G5:4 | C#6:1 A#5:1 F#5:1 A#5:1 C#6:2 E6:2 | F#6:2 C#6:2 A#5:2 F#5:2', 36, 120, .9)
    at = [0, 9, 18, 26, 34, 41, 48, 54, 60, 65, 70, 74, 78, 81, 84, 86, 88, 90, 92, 94]; twenty = [(b*BAR+x, pitch('F#5')+(k % 2)+12*o, 4, 92+k+(18 if k == 19 else 0)) for b in (3, 27) for k, x in enumerate(at) for o in (0, 1)]
    beat = ('K.hKS.hhK.KhS.hK', 'K.hKS.hhKKKhS.SS')
    bass, low, choir, timp, drums = _body(s, H, ((4, 8, 'r.rr.rr.r.rr.rnr', 'r.rrn.rrr.rrx.rr', beat, 0), (12, 8, 'rr.rr.rrrr.rr.nn', 'rrrrrrrrrrrrnnnn', beat, 86), (28, 8, 'r.rr.rr.r.rr.rnr', 'r.rrn.rrr.rrx.rr', beat, 92), (36, 4, 'rrnrrnrrrrnrrnrr', 'rrnrrnrrrrnrrnrr', beat, 98)), 118, 86, None, 'KKSSLLLLMMMMTTSS')
    harp = [(b*BAR+12*k, near((r, th, f, th)[k % 4], (59, 63, 66, 63)[k % 4]), 10, 66 if k % 4 == 0 else 52) for b in [0, 1, 2, *range(20, 27)] for r, th, f in (triad(H[b]),) for k in range(8)]; bass += [(b*BAR+48*k, near(triad(H[b])[2*k], 35), 30, 72) for b in [0, 1, 2, *range(20, 27)] for k in (0, 1)]
    horns = line('B3:4 F#4:4 | D4:4 B3:4 | C4:4 G4:4 | A#3:4 C#4:4 | B3:4 F#4:4 | G4:4 D4:4 | E4:4 C4:4 | F#4:4 A#4:4 | G4:4 C4:4 | E4:4 G4:4 | F#4:4 C#4:4 | A#4:4 F#4:4', 28, 110, .95)
    for q in ((FLUTE, 114, 72, h1+h2), (STRINGS, 126, 54, a1+a2+end), (PIZZ, 112, 64, twenty), (BRASS, 124, 72, B+horns), (PULSE, 58, 72, a1+a2+end), (BASS, 104, 64, bass), (STRINGS, 60, 86, low), (CHOIR, 98, 60, choir), (HARP, 84, 44, harp), (DRUMS, 92, 64, drums)): s.part(*q)
    s.tune = a1+B+h2; return s


WAITING = {'namaris_four_battle': one_more, 'atropos_battle': cut_short, 'wraith_battle_2': you_let_go, 'achlys_battle': on_the_list, 'lethe_battle': count_to_twenty}       # not heard by the author yet
if __name__ == '__main__':
    for n, f in WAITING.items(): s = f(); print(n, s.title, len(s.bytes()), len(s.tracks), check(s))
