#!/usr/bin/env python3
"""Battle themes the author asked for on 29 December 2026: the four of Namaris, Menardi Atropos, the Vengeful Wraith (a new one), Achlys, Lethe. Second try. The first five were turned down: "There not evil sounding enough and lacks
what you did with the nereth battle and nereth boss themes". What those two do (compose_nereth.battle, boss) and the first five did not: the drums run in sixteenths from the first bar of the tune to the last; the bass is locked to them in
threes and leans on the flat second; tunes are made of short, pushed cells (1 1 1 3, 3 3 2), never of even halves; horns and strings have the tune together with an edge of pulse on top; the choir answers a tritone off; and something
hits before anything sings. All five are built on that here, each with its own key, bass, drums, tune and opening. Original music; the game's own instruments. Not in the game until the author has heard them."""
from compose_nereth import (BAR, BASS, BELL, BRASS, CHOIR, DRUMS, FLUTE, HARP, OBOE, PIZZ, PLUCK, PULSE, STRINGS, TIMPANI, Song, beat, gallop, line, near, pitch)
from compose_dark import triad, up, check


def dread(title, bpm, slot, H, horns, strings, choir, lead, bass, runs, fill, dark, stab=(0, 6, 12), arp=(64, 67, 76, 67), choir_lead=CHOIR, stops=(), pump=None):
    """36 bars: four of the figure alone, the horns, the strings over them, the choir in the dark, everything. bass: a pattern for each of the five."""
    H = H.split(); assert len(H) == 36, len(H); s = Song(title, bpm, 36, slot); s.chords = H
    A, B, C, D = line(horns, 4, 118, .92), line(strings, 12, 114, .95), line(choir, 20, 112, .98), line(lead, 28, 112, .93)
    viol = B+up(A, 12, -14)+up(D, -12, -10); edge = D+up(B, 0, -16); brass = A+up(D, -24, -4)+[(b*BAR+6*k, near(triad(H[b])[0], 46), 14, 100) for b in range(12, 20) for k in stab]
    sub, chop, low, spark, bell, sung, timp = [], [], [], [], [], [], []
    for b, c in enumerate(H):
        T = b*BAR; r, t, f = triad(c); sec = 0 if b < 4 else (b-4)//8+1
        sub += gallop(b, near(r, 28), bass[sec], 122)
        chop += [(T+6*k, near(n, w), 11, 88) for k in stab for n, w in (((t, 53), (f, 57)) if sec != 3 else ((r, 41),))]
        low += gallop(b, near(r, 41), (pump or bass)[sec], 84) if sec in (0, 1, 3) else []
        if sec in (0, 3): spark += [(T+6*k, near((r, f, r+1 if k > 11 else r, t)[k % 4], arp[k % 4]), 5, 78 if k % 4 == 0 else 58) for k in range(16)]
        if sec in (1, 2, 4) and b % 2 == 0: sung += [(T, near(r+6, 57), 20, 96), (T, near(r, 52), 20, 96)]                           # a shout, root and tritone
        if sec == 4: sung += [(T, near(f, 57), BAR-3, 88)]
        if sec in (0, 3) and b % 2 == 0: bell += [(T, near(r, 77), 14, 100), (T+48, near(r+6, 77), 14, 88)]
        timp += [(T, near(r, 36), 16, 112), (T+72, near(r+1, 36), 10, 84)] if sec in (3, 4) else []
    drums = beat(['K..K..K.K..K..K.', 'K..K..K.K..K.KK.', 'K..K..K.S..K..S.', 'K.K.S.S.LLMMTTSS'])+[(0, 49, 48, 122)]
    for a, n in ((4, 8), (12, 8), (28, 8)): drums += beat([runs[k % len(runs)] if k != n-1 else fill for k in range(n)], a)+[(a*BAR, 49, 48, 122), ((a+4)*BAR, 49, 48, 104)]
    drums += beat([dark[k % len(dark)] for k in range(7)]+['KKSSLLLLMMMMTTSS'], 20)+[(20*BAR, 49, 48, 118)]
    ps = [[BRASS, 126, 66, brass], [STRINGS, 116, 52, viol], [PULSE, 66, 70, edge], [CHOIR, 112, 60, sung+(C if choir_lead == CHOIR else [])], [BASS, 108, 64, sub], [STRINGS, 74, 80, chop+low], [BELL, 78, 90, bell+(C if choir_lead == BELL else [])], [PLUCK, 44, 40, spark], [TIMPANI, 92, 56, timp], [DRUMS, 94, 64, drums]]
    for q in ps:
        if q[0] != DRUMS and stops: q[3] = [(a, k, min(l, (a//BAR)*BAR+48-a) if a//BAR in stops else l, v) for a, k, l, v in q[3] if not (a//BAR in stops and a % BAR >= 48)]
        if q[0] == DRUMS: q[3] = [n for n in q[3] if not (n[0]//BAR in stops and n[0] % BAR >= 48)]
        s.part(*q)
    s.tune = A+B+C+D; return s


def one_more(slot=70):
    """There's Always One More: the four of Namaris, C sharp minor. Makaria counts first: one stroke, two, three, four, each lower and harder."""
    s = dread("There's Always One More", 148, slot, 'C#m C#m D G#  C#m C#m D C#m C#m A D G#  F#m C#m D C#m F#m C#m D G#  C#m C#m G G C#m C#m D G#  A B C#m C#m A D G# G#',
        'C#4:1 C#4:1 r:1 C#4:1 D4:1 C#4:3 | G#4:3 G4:3 E4:2 | F#4:1 F#4:1 r:1 F#4:1 A4:1 F#4:3 | E4:3 D4:3 C#4:2 | C#4:1 C#4:1 r:1 E4:1 G#4:1 E4:3 | A4:3 G#4:3 E4:2 | D4:1 F#4:1 A4:1 D5:3 A4:2 | C5:3 G#4:3 D#4:2',
        'C#5:3 C5:1 C#5:1 F#5:3 | E5:3 D#5:3 C#5:2 | D5:3 C#5:1 D5:1 A5:3 | G#5:3 E5:3 C#5:2 | A5:3 G#5:1 F#5:1 C#5:3 | E5:3 G#5:3 E5:2 | F#5:2 G#5:1 A5:3 F#5:2 | G#5:3 F#5:1 D#5:1 C5:3',
        'C#4:8 | E4:4 G#4:4 | G4:8 | B4:4 D5:4 | C#5:8 | G#4:4 E4:4 | F#4:4 A4:4 | G#4:4 C5:4',
        'C#6:1 A5:1 E5:1 A5:3 C#6:2 | B5:3 A5:1 F#5:1 D#5:3 | G#5:1 C#6:1 D#6:1 E6:3 D#6:1 C#6:1 | G#5:6 r:2 | A5:1 C#6:1 E6:1 C#6:3 A5:2 | D6:3 C#6:1 A5:1 F#5:3 | C6:3 G#5:1 D#6:4 | C6:2 D#6:2 G#6:2 D#6:2',
        ('rr.rr.rnrr.rr.nx', 'r.rrnrr.r.rrnrr.', 'rorrnorrrorrnorr', 'r..r..n.r..r..x.', 'rorrorrnrorrorxn'), ('KhKSKhKSKKKSKhSs', 'KhKSKhKSKhKSKKSS'), 'KKSSLLLLMMMMTTSS', ('K..K..L.K..K..L.', 'K..K..L.K..L.LL.'), stab=(0, 3, 6, 11))
    n = [(b*BAR+(24 if b < 3 else 18)*k, near(1 if (b+k) % 2 == 0 else 7, 72-3*b), 16, 112) for b in range(4) for k in range(b+1)]; hit = lambda p, w: [(a, near(1 if k % 2 == 0 else 2, w), 20, 116) for k, (a, q, l, v) in enumerate(n)]
    return s.reopen(4, 'C#m C#m C#m G#', [(BELL, n), (BRASS, hit(n, 45)), (CHOIR, [(a, 56, 18, 108) for a, q, l, v in n]), (BASS, [(a, 25, 18, 120) for a, q, l, v in n]), (DRUMS, beat(['X...............', 'L.......L.......', 'L...L...L.......', 'LLLLMMMMSSSSSSSS']))], [(4, 12), (12, 20), (20, 28), (28, 36)])


def cut_short(slot=71):
    """Cut Short: Menardi Atropos, F sharp minor. The bass slinks and the tune smiles; and at the end of every eight bars it is cut off in the middle, drums and all, with two snips of the shears."""
    s = dread('Cut Short', 144, slot, 'F#m F#m G C#  F#m F#m G C# F#m D G C#  Bm F#m G F#m Bm F#o G C#  F#m F#m C C F#m F#m G C#  D E F#m F#m D G C# C#',
        'F#3:1 r:1 F#3:1 G3:1 F#3:1 A3:3 | C4:3 A3:3 F#3:2 | G3:1 r:1 G3:1 A3:1 B3:1 D4:3 | C#4:3 B3:1 G#3:1 F3:3 | F#3:1 r:1 F#3:1 A3:1 C#4:1 F#4:3 | F#4:3 D4:3 A3:2 | G4:3 F#4:1 D4:1 B3:3 | C#4:1 G#3:1 C#4:2 r:4',
        'D5:3 C#5:1 B4:1 D5:3 | C#5:3 C5:3 A4:2 | B4:1 D5:1 G5:1 F#5:3 D5:2 | C#5:3 A4:3 F#4:2 | F#5:3 E5:1 D5:1 B4:3 | C5:3 F#5:3 A5:2 | G5:2 B5:1 A5:3 G5:2 | G#5:1 F5:1 C#5:2 r:4',
        'F#4:8 | A4:4 C#5:4 | C5:8 | G4:4 E4:4 | F#4:4 A4:4 | C#5:8 | D5:4 B4:4 | C#5:4 r:4',
        'F#5:1 A5:1 D6:1 C#6:3 A5:2 | B5:3 G#5:3 E5:2 | A5:1 C#6:1 F#6:1 F6:3 C#6:2 | A5:6 r:2 | D6:1 A5:1 F#5:1 A5:3 D6:2 | B5:3 D6:3 G5:2 | G#5:3 F5:1 C#6:4 | F5:1 G#5:1 C#6:2 r:4',
        ('r.rnr.r.r.rnx.n.', 'r.rnr.r.r.rnx.n.', 'rrrnrrr.rrrnxrn.', 'r...r.n...r.x...', 'rrrnrrornrrnxrnr'), ('K.hKS.hKKhKKS.hK', 'K.hKS.hKKhKKSKSS'), 'KKSS............', ('K...h.k.L...h.k.', 'K...h.k.L.L.h.k.'), stab=(2, 6, 10, 13), stops=(11, 19, 27, 35))
    snip = lambda b: [(b*BAR+x+d, 42, 3, 127) for x in (60, 78) for d in (0, 4)]; s.parts[-1][3] += [n for b in (11, 19, 27, 35) for n in snip(b)]
    return s.reopen(3, 'F#m F#m C#', [(BASS, gallop(0, 30, 'r.rnr...........', 124)+gallop(1, 30, 'r.rnr.r.r.rnr...', 124)+gallop(2, 25, 'r.rnr.r.rrrrrrrr', 124)), (BRASS, [(0, 42, 26, 122), (0, 43, 26, 118), (BAR, 45, 40, 122), (BAR, 46, 40, 118), (2*BAR, 49, 60, 122), (2*BAR, 53, 60, 118)]), (CHOIR, [(2*BAR, 53, BAR-3, 112), (2*BAR, 59, BAR-3, 112)]), (DRUMS, [(0, 49, 40, 122)]+snip(0)+snip(1)+beat(['K.KKS...........', 'K.KKS.K.K.KKS...', 'K.KKS.K.SSSSSSSS']))])


def you_let_go(slot=33):
    """You Let Go: the Vengeful Wraith, B flat minor, the fastest of them. One flute wails over nothing, a tritone up and down; then the whole of it falls on the party at once and does not draw breath."""
    s = dread('You Let Go', 160, slot, 'Bbm Bbm B F  Bbm Bbm Gb F Bbm Ebm Bo F  Ebm Bbm Gb F Ebm Bbm B F  Bbm Bbm E E Bbm Bbm B F  Gb Ab Bbm Bbm Gb B F F',
        'Bb3:1 C4:1 Db4:1 F4:3 E4:2 | F4:3 Db4:3 Bb3:2 | Gb4:1 F4:1 Gb4:1 Bb4:3 Gb4:2 | F4:3 Eb4:1 C4:1 A3:3 | Bb3:1 Db4:1 F4:1 Bb4:3 A4:2 | Bb4:3 Gb4:3 Eb4:2 | F4:1 D4:1 B3:1 D4:3 F4:2 | A4:3 F4:3 C4:2',
        'Gb5:3 F5:1 Eb5:1 Bb5:3 | Bb5:3 F5:3 Db5:2 | Db6:3 Bb5:1 Gb5:1 Bb5:3 | A5:3 C6:3 F5:2 | Bb5:2 Gb5:1 Eb6:3 Db6:2 | Db6:3 Bb5:3 F5:2 | D#6:1 C#6:1 B5:1 F#5:3 B5:2 | C6:3 A5:3 F5:2',
        'Bb4:8 | F4:4 Db5:4 | E4:8 | G#4:4 B4:4 | Bb4:4 Db5:4 | F5:8 | D#5:4 B4:4 | C5:4 A4:4',
        'Db6:3 Bb5:1 Gb5:1 Bb5:3 | C6:3 Ab5:1 Eb6:4 | F6:1 Db6:1 Bb5:1 F5:3 Bb5:2 | Db6:6 r:2 | Bb5:1 Db6:1 Gb6:1 F6:3 Db6:2 | F#6:3 D#6:3 B5:2 | C6:1 F6:1 A5:1 C6:3 F6:2 | A5:2 C6:2 F6:2 Eb6:2',
        ('rrrrrrnnrrrrrrxx', 'rrorrrorrrorrnrn', 'rorrorrorrorrorn', 'r.rr.rr.r.rr.rn.', 'rorrorrnrorrorxn'), ('KhKSKKKSKhKSKKSS', 'KKKSKhKSKKKSKSSS'), 'SSSSKKKKLLMMTTSS', ('K.K.L.K.K.K.L.LL', 'K.K.L.K.K.L.L.LL'), stab=(0, 6, 12, 14), arp=(70, 73, 82, 73))
    s.part(FLUTE, 118, 84, []); s.parts = [q for q in s.parts if q[0] != TIMPANI]
    return s.reopen(3, 'Bbm Bbm F', [(FLUTE, line('Bb5:3 E6:4 Eb6:1 | Bb5:2 Db6:1 E6:5 | r:8', 0, 112, .98)), (STRINGS, [(BAR+6*k, 46+(k % 2), 5, 60+4*k) for k in range(16)]+line('F5:.5 Gb5:.5 A5:.5 Bb5:.5 C6:.5 Bb5:.5 A5:.5 Gb5:.5 F5:.5 Gb5:.5 A5:.5 C6:.5 Eb6:1 F6:1', 2, 122)), (CHOIR, [(BAR, 58, BAR-2, 84), (BAR, 64, BAR-2, 84), (2*BAR, 60, BAR-2, 116), (2*BAR, 66, BAR-2, 116)]), (BASS, [(0, 34, BAR-2, 90), (BAR, 34, BAR-2, 104)]+gallop(2, 29, 'rrrrrrrrrrrrnnnn', 124)), (DRUMS, beat(['................', 'L.......L...L.L.', 'XKKSKKSKKKSSSSSS']))])


def on_the_list(slot=72):
    """On the List: Achlys, E flat minor. A march for an execution: a choir that shouts on the beat, a stiff low brass tune that leans on the half step above, and Vaelen's own tune sung in the middle by people who believe it."""
    s = dread('On the List', 138, slot, 'Ebm Ebm E Bb  Ebm Ebm E Ebm Ebm B E Bb  Abm Ebm E Ebm Abm Abm E Bb  Ebm Ebm A A Ebm Ebm E Bb  B Db Ebm Ebm B E Bb Bb',
        'Eb4:2 Eb4:1 Eb4:1 E4:2 Eb4:2 | Gb4:3 F4:1 Eb4:1 Bb3:3 | E4:2 E4:1 E4:1 G#4:2 E4:2 | Eb4:3 D4:3 Eb4:2 | Bb4:2 Bb4:1 Bb4:1 B4:2 Bb4:2 | B4:3 A#4:1 F#4:1 D#4:3 | G#4:3 E4:3 B3:2 | D4:2 F4:2 Bb4:4',
        'Eb5:3 D5:1 Eb5:1 Ab5:3 | Gb5:3 F5:3 Eb5:2 | E5:3 D#5:1 E5:1 B5:3 | Bb5:3 Gb5:3 Eb5:2 | B5:3 Bb5:1 Ab5:1 Eb5:3 | Ab5:3 B5:3 Ab5:2 | G#5:2 F#5:1 E5:3 B4:2 | D5:3 F5:3 Bb5:2',
        'Bb4:2 Eb5:2 F5:2 Gb5:2 | F5:4 Eb5:4 | C#5:4 E5:4 | A4:8 | Bb4:2 Eb5:2 F5:2 Gb5:2 | Bb5:4 Gb5:4 | E5:4 B4:4 | D5:4 F5:4',
        'D#6:3 C#6:1 B5:1 F#5:3 | F5:3 Ab5:3 Db6:2 | Eb6:1 Bb5:1 Gb5:1 Bb5:3 Eb6:2 | Gb6:6 r:2 | D#6:1 B5:1 F#5:1 B5:3 D#6:2 | E6:3 B5:3 G#5:2 | F5:3 Bb5:1 D6:4 | F6:2 D6:2 Bb5:2 D6:2',
        ('r.rrr.rrr.rrn.r.', 'r.rrr.rrn.rrr.r.', 'r.rrrorrn.rrrorr', 'r...r...r...n.x.', 'rorrrorrnorrrorx'), ('KsssKsssKKssKsSS', 'KsssKsssKKKKSSSS'), 'SSSSSSSSLLMMTTSS', ('K...ssssK...ssss', 'K...ssssK.K.SSSS'), stab=(0, 4, 8, 12))
    chant = lambda b, root: [(b*BAR+24*k, p, 16, 116) for k in range(4) for p in (root, root+6 if k == 3 else root+7)]
    return s.reopen(4, 'Ebm Ebm E Bb', [(CHOIR, chant(0, 51)+chant(1, 51)+chant(2, 52)+chant(3, 50)), (BRASS, line('r:8 | Eb3:2 Eb3:1 Eb3:1 E3:2 Eb3:2 | E3:2 E3:1 E3:1 G#3:4 | Bb3:4 D4:4', 0, 122)), (BASS, [(b*BAR+24*k, p, 18, 122) for b, p in enumerate((27, 27, 28, 34)) for k in range(4)]), (BELL, [(b*BAR, near(p, 76), 20, 112) for b, p in enumerate((3, 9, 4, 10))]), (DRUMS, [(0, 49, 48, 122)]+beat(['K...K...K...K...', 'K...K...K...KsKs', 'KsssKsssKsssKsss', 'KSSSKSSSSSSSSSSS']))])


def count_to_twenty(slot=73):
    """Count to Twenty: Lethe, B minor. She hums on a music box, and the hum is wrong by one note. Something counts, quicker and quicker; there are exactly twenty of them; then she is there. She counts again in the middle."""
    s = dread('Count to Twenty', 156, slot, 'Bm Bm C F#  Bm Bm C F# Bm G C F#  Em Bm C Bm Em Em C F#  Bm Bm F F Bm Bm C F#  G A Bm Bm G C F# F#',
        'F#4:1 B4:.5 F#4:.5 D4:1 F#4:1 B4:3 A#4:1 | B4:1 F#4:1 D4:1 F#4:3 B3:2 | G4:1 C5:.5 G4:.5 E4:1 G4:1 C5:3 B4:1 | A#4:3 F#4:3 C#4:2 | F#4:1 B4:.5 F#4:.5 D5:1 B4:1 F#5:3 F5:1 | D5:3 B4:3 G4:2 | E5:1 C5:1 G4:1 C5:3 E5:2 | C#5:3 A#4:3 F#4:2',
        'G5:3 F#5:1 E5:1 B4:3 | F#5:3 D5:3 B4:2 | G5:1 E5:1 C5:1 E5:3 G5:2 | F#5:6 r:2 | B5:3 A#5:1 B5:1 G5:3 | E5:3 G5:3 B5:2 | C6:3 B5:1 G5:1 E5:3 | A#5:3 C#6:3 F#5:2',
        'B5:2 D6:1 F#6:1 F6:4 | B5:2 D6:1 F#6:1 B6:4 | C6:2 F6:1 A6:1 G#6:4 | C6:2 F6:1 A6:1 C7:4 | B5:2 D6:1 F#6:1 F6:4 | F#6:2 D6:2 B5:4 | C6:2 E6:1 G6:1 F#6:4 | F#6:3 r:5',
        'B5:1 D6:1 G6:1 F#6:3 D6:2 | E6:3 C#6:3 A5:2 | B5:1 F#5:1 B5:1 D6:3 F#6:2 | D6:6 r:2 | D6:1 B5:1 G5:1 B5:3 D6:2 | E6:3 C6:3 G5:2 | C#6:3 A#5:1 F#6:4 | E6:2 C#6:2 A#5:2 F#5:2',
        ('r.rr.rn.r.rr.rx.', 'rrnrrxrrnrrxrrnn', 'rorrnrorrnrorrnn', 'r.....n.r.....x.', 'rorrnrorrnrorxxn'), ('KhKSKhSKKhKSKSKS', 'KhKSKhSKKKKSKSSS'), 'KSKSKSKSLLMMTTSS', ('K.....h.L.....h.', 'K.....h.L...h.h.'), stab=(0, 3, 6, 9, 12), choir_lead=BELL)
    at = [0, 9, 18, 26, 34, 41, 48, 54, 60, 65, 70, 74, 78, 81, 84, 86, 88, 90, 92, 94]; twenty = lambda b: [(b*BAR+x, 78+k//2+12*o, 4, 100+k) for k, x in enumerate(at) for o in (0, 1)]
    s.parts = [q for q in s.parts if q[0] != TIMPANI]; s.part(PIZZ, 122, 64, twenty(27))
    for q in s.parts:
        if q[0] in (DRUMS, BASS, PLUCK, STRINGS): q[3] = [n for n in q[3] if n[0]//BAR != 27 or (q[0] == DRUMS and n[0] % BAR >= 72)]       # the bar she counts in has nothing else
    return s.reopen(4, 'Bm Bm C F#', [(BELL, line('B5:2 D6:1 F#6:1 F6:4 | B5:2 D6:1 F#6:1 B6:4 | C6:2 E6:1 G6:1 F#6:4 | r:8', 0, 112, .96)), (BASS, [(b*BAR, p, BAR-3, 96) for b, p in enumerate((35, 34, 36))]), (CHOIR, [(BAR, 54, BAR-2, 76), (BAR, 59, BAR-2, 76), (2*BAR, 54, BAR-2, 92), (2*BAR, 60, BAR-2, 92)]), (PIZZ, twenty(3)), (DRUMS, beat(['................']*3+['............SSSS']))])


WAITING = {'namaris_four_battle': one_more, 'atropos_battle': cut_short, 'wraith_battle_2': you_let_go, 'achlys_battle': on_the_list, 'lethe_battle': count_to_twenty}       # not heard by the author yet
if __name__ == '__main__':
    for n, f in WAITING.items(): s = f(); print(n, s.title, len(s.bytes()), len(s.tracks), check(s))
