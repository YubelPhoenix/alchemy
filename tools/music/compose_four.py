#!/usr/bin/env python3
"""Battle themes the author asked for on 29 December 2026: the four of Namaris, Menardi Atropos, the Vengeful Wraith (a new one), Achlys, Lethe. Third try. The first five were turned down: "There not evil sounding enough and lacks
what you did with the nereth battle and nereth boss themes". What those two do (compose_nereth.battle, boss) and the first five did not: the drums run in sixteenths from the first bar of the tune to the last; the bass is locked to them in
threes and leans on the flat second; tunes are made of short, pushed cells (1 1 1 3, 3 3 2), never of even halves; horns and strings have the tune together with an edge of pulse on top; the choir answers a tritone off; and something
hits before anything sings. All five are built on that here, each with its own key, bass, drums, tune and opening. Original music; the game's own instruments. Approved by the author, 29 December 2026, once the drop was in; slots 34 (the four), 73, 33 (in place of Nobody Left to Hear It), 77 and 78."""
from compose_nereth import (BAR, BASS, BELL, BRASS, CHOIR, DRUMS, FLUTE, HARP, OBOE, PIZZ, PLUCK, PULSE, STRINGS, TIMPANI, Song, beat, gallop, line, near, pitch)
from compose_dark import triad, up, check


def dread(title, bpm, slot, H, horns, strings, choir, drop, lead, bass, runs, fill, dark, stab=(0, 6, 12), arp=(64, 67, 76, 67), choir_lead=CHOIR, stops=(), pump=None):
    """44 bars: four of the figure alone, the horns, the strings over them, then the floor goes (hardly any bass, hardly any drums, one voice), a roll climbs, a beat of nothing, and THE DROP: a minor third higher, a hook of its own,
    everybody on it; and the last eight at home with all of it. The author, 29 December 2026: "they lack the middle section when the beat drops in the nereth battle and boss battle. That gets pumped up". Measured there: bass down by
    four tenths and a third of the hits before it, a new key and every instrument after it. bass: a pattern for each of the five (the drop has its own)."""
    H = H.split(); assert len(H) == 44, len(H); s = Song(title, bpm, 44, slot); s.chords = H; soft = lambda q, k: [(a, p, l, int(v*k)) for a, p, l, v in q]
    A, B, C, E, D = line(horns, 4, 112, .92), line(strings, 12, 110, .95), line(choir, 20, 104, .98), line(drop, 28, 122, .9), line(lead, 36, 118, .93)
    viol = B+up(A, 12, -14)+E+up(D, -12, -6); edge = E+D+up(B, 0, -18); brass = A+up(E, -12, 0)+up(D, -24, -2)+[(b*BAR+6*k, near(triad(H[b])[0], 46), 14, 94) for b in range(12, 20) for k in stab]
    sub, chop, low, spark, bell, sung, timp = [], [], [], [], [], [], []
    for b, c in enumerate(H):
        T = b*BAR; r, t, f = triad(c); sec = 0 if b < 4 else (b-4)//8+1; R = near(r, 28)
        if sec == 3:
            sub += [(T, R, 60, 74)] if b < 26 else [(T+12*k, R, 9, 84+4*k) for k in range(8)] if b == 26 else [(T+6*k, R, 5, 92+2*k) for k in range(14)]
            spark += [(T+6*k, near((r, f, r+1 if k > 11 else r, t)[k % 4], arp[k % 4]), 5, 70 if k % 4 == 0 else 50) for k in range(16)]
            if b % 2 == 0: bell += [(T, near(r, 77), 14, 96), (T+48, near(r+6, 77), 14, 84)]
            continue
        sub += gallop(b, R, bass[sec] if sec < 4 else 'rorrorfororrorvf' if sec == 4 else bass[4], 126 if sec >= 4 else 118)
        chop += [(T+6*k, near(n, w), 11, 92 if sec >= 4 else 82) for k in (stab if sec != 4 else (0, 3, 6, 10, 12)) for n, w in ((t, 53), (f, 57))]
        low += gallop(b, near(r, 41), (pump or bass)[sec], 80) if sec in (0, 1) else []
        if sec == 0: spark += [(T+6*k, near((r, f, r+1 if k > 11 else r, t)[k % 4], arp[k % 4]), 5, 78 if k % 4 == 0 else 58) for k in range(16)]
        if sec in (1, 2, 5) and b % 2 == 0: sung += [(T, near(r+6, 57), 20, 92), (T, near(r, 52), 20, 92)]                           # a shout, root and tritone
        if sec == 4: sung += [(T+x, near(n, w), 15, 116) for x in (0, 36) for n, w in ((t, 57), (f, 60))]; timp += [(T+6*k, near(r, 36), 9, 116 if k == 0 else 98) for k in (0, 6, 12)]
        if sec == 5: sung += [(T, near(f, 57), BAR-3, 92)]; timp += [(T, near(r, 36), 16, 112), (T+72, near(r+1, 36), 10, 88)]
    drums = beat(['K..K..K.K..K..K.', 'K..K..K.K..K.KK.', 'K..K..K.S..K..S.', 'K.K.S.S.LLMMTTSS'])+[(0, 49, 48, 122)]
    for a, n in ((4, 8), (12, 8), (28, 8), (36, 8)): drums += beat([runs[k % len(runs)] if k != n-1 else fill for k in range(n)], a)+[((a+x)*BAR, 49, 48, 127 if a == 28 else 112) for x in ((0, 2, 4, 6) if a == 28 else (0, 4))]
    drums += soft(beat([dark[k % len(dark)] for k in range(6)], 20), .8)+[(26*BAR+12*k, 38, 6, 60+5*k) for k in range(8)]+[(27*BAR+6*k, 38 if k < 8 else (41, 41, 45, 45, 48, 48)[k-8], 6, min(127, 88+3*k)) for k in range(14)]
    climb = [(26*BAR+12*k, near(triad(H[27])[k % 3], 60+2*k), 11, 74+3*k) for k in range(8)]+[(27*BAR+6*k, near(triad(H[27])[k % 3], 70+int(1.2*k)), 5, 92+2*k) for k in range(14)]
    ps = [[BRASS, 126, 66, brass], [STRINGS, 118, 52, viol+climb], [PULSE, 72, 70, edge], [CHOIR, 112, 60, sung+(C if choir_lead == CHOIR else [])], [BASS, 110, 64, sub], [STRINGS, 74, 80, chop+low], [BELL, 80, 90, bell+(C if choir_lead == BELL else [])], [PLUCK, 46, 40, spark], [TIMPANI, 94, 56, timp], [DRUMS, 96, 64, drums]]
    for q in ps:
        if q[0] != DRUMS and stops: q[3] = [(a, k, min(l, (a//BAR)*BAR+48-a) if a//BAR in stops else l, v) for a, k, l, v in q[3] if not (a//BAR in stops and a % BAR >= 48)]
        if q[0] == DRUMS: q[3] = [n for n in q[3] if not (n[0]//BAR in stops and n[0] % BAR >= 48)]
        s.part(*q)
    s.tune = A+B+C+E+D; return s


def one_more(slot=34):
    """There's Always One More: the four of Namaris, C sharp minor. Makaria counts first: one stroke, two, three, four, each lower and harder."""
    s = dread("There's Always One More", 148, slot, 'C#m C#m D G#  C#m C#m D C#m  C#m A D G#  F#m C#m D C#m  F#m C#m D G#  C#m C#m G G  C#m C#m D G#  Em C D Em  Em C F B  A B C#m C#m  A D G# G#',
        'C#4:1 C#4:1 r:1 C#4:1 D4:1 C#4:3 | G#4:3 G4:3 E4:2 | F#4:1 F#4:1 r:1 F#4:1 A4:1 F#4:3 | E4:3 D4:3 C#4:2 | C#4:1 C#4:1 r:1 E4:1 G#4:1 E4:3 | A4:3 G#4:3 E4:2 | D4:1 F#4:1 A4:1 D5:3 A4:2 | C5:3 G#4:3 D#4:2',
        'C#5:3 C5:1 C#5:1 F#5:3 | E5:3 D#5:3 C#5:2 | D5:3 C#5:1 D5:1 A5:3 | G#5:3 E5:3 C#5:2 | A5:3 G#5:1 F#5:1 C#5:3 | E5:3 G#5:3 E5:2 | F#5:2 G#5:1 A5:3 F#5:2 | G#5:3 F#5:1 D#5:1 C5:3',
        'C#4:8 | E4:4 G#4:4 | G4:8 | B4:4 D5:4 | C#5:8 | G#4:4 E4:4 | F#4:4 A4:4 | G#4:4 C5:4',
        'B4:1 E5:1 G5:1 B5:3 A5:1 G5:1 | G5:3 E5:3 C5:2 | D5:1 F#5:1 A5:1 D6:3 A5:2 | B5:6 r:1 B5:1 | E6:3 D6:1 B5:1 G5:3 | C6:3 B5:1 G5:1 E5:3 | F5:1 A5:1 C6:1 F6:3 C6:2 | D#6:3 B5:1 F#6:4',
        'C#6:1 A5:1 E5:1 A5:3 C#6:2 | B5:3 A5:1 F#5:1 D#5:3 | G#5:1 C#6:1 D#6:1 E6:3 D#6:1 C#6:1 | G#5:6 r:2 | A5:1 C#6:1 E6:1 C#6:3 A5:2 | D6:3 C#6:1 A5:1 F#5:3 | C6:3 G#5:1 D#6:4 | C6:2 D#6:2 G#6:2 D#6:2',
        ('rr.rr.rnrr.rr.nx', 'r.rrnrr.r.rrnrr.', 'rorrnorrrorrnorr', 'r..r..n.r..r..x.', 'rorrorrnrorrorxn'), ('KhKSKhKSKKKSKhSs', 'KhKSKhKSKhKSKKSS'), 'KKSSLLLLMMMMTTSS', ('K..K..L.K..K..L.', 'K..K..L.K..L.LL.'), stab=(0, 3, 6, 11))
    n = [(b*BAR+(24 if b < 3 else 18)*k, near(1 if (b+k) % 2 == 0 else 7, 72-3*b), 16, 112) for b in range(4) for k in range(b+1)]; hit = lambda p, w: [(a, near(1 if k % 2 == 0 else 2, w), 20, 116) for k, (a, q, l, v) in enumerate(n)]
    return s.reopen(4, 'C#m C#m C#m G#', [(BELL, n), (BRASS, hit(n, 45)), (CHOIR, [(a, 56, 18, 108) for a, q, l, v in n]), (BASS, [(a, 25, 18, 120) for a, q, l, v in n]), (DRUMS, beat(['X...............', 'L.......L.......', 'L...L...L.......', 'LLLLMMMMSSSSSSSS']))])


def cut_short(slot=73):
    """Cut Short: Menardi Atropos, F sharp minor. The bass slinks and the tune smiles; and at the end of every eight bars it is cut off in the middle, drums and all, with two snips of the shears."""
    s = dread('Cut Short', 144, slot, 'F#m F#m G C#  F#m F#m G C#  F#m D G C#  Bm F#m G F#m  Bm F#o G C#  F#m F#m C C  F#m F#m G C#  Am F G Am  Am F Bb E  D E F#m F#m  D G C# C#',
        'F#3:1 r:1 F#3:1 G3:1 F#3:1 A3:3 | C4:3 A3:3 F#3:2 | G3:1 r:1 G3:1 A3:1 B3:1 D4:3 | C#4:3 B3:1 G#3:1 F3:3 | F#3:1 r:1 F#3:1 A3:1 C#4:1 F#4:3 | F#4:3 D4:3 A3:2 | G4:3 F#4:1 D4:1 B3:3 | C#4:1 G#3:1 C#4:2 r:4',
        'D5:3 C#5:1 B4:1 D5:3 | C#5:3 C5:3 A4:2 | B4:1 D5:1 G5:1 F#5:3 D5:2 | C#5:3 A4:3 F#4:2 | F#5:3 E5:1 D5:1 B4:3 | C5:3 F#5:3 A5:2 | G5:2 B5:1 A5:3 G5:2 | G#5:1 F5:1 C#5:2 r:4',
        'F#4:8 | A4:4 C#5:4 | C5:8 | G4:4 E4:4 | F#4:4 A4:4 | C#5:8 | D5:4 B4:4 | C#5:4 r:4',
        'E5:1 r:.5 E5:.5 A5:1 C6:3 B5:1 A5:1 | A5:1 r:.5 A5:.5 C6:1 F6:3 C6:2 | B5:1 D6:1 G5:1 B5:3 D6:2 | C6:6 r:2 | E6:1 r:.5 E6:.5 D6:1 C6:3 A5:2 | F6:3 E6:1 C6:1 A5:3 | D6:1 F6:1 Bb5:1 D6:3 F6:2 | E6:1 G#5:1 B5:2 r:4',
        'F#5:1 A5:1 D6:1 C#6:3 A5:2 | B5:3 G#5:3 E5:2 | A5:1 C#6:1 F#6:1 F6:3 C#6:2 | A5:6 r:2 | D6:1 A5:1 F#5:1 A5:3 D6:2 | B5:3 D6:3 G5:2 | G#5:3 F5:1 C#6:4 | F5:1 G#5:1 C#6:2 r:4',
        ('r.rnr.r.r.rnx.n.', 'r.rnr.r.r.rnx.n.', 'rrrnrrr.rrrnxrn.', 'r...r.n...r.x...', 'rrrnrrornrrnxrnr'), ('K.hKS.hKKhKKS.hK', 'K.hKS.hKKhKKSKSS'), 'KKSS............', ('K...h.k.L...h.k.', 'K...h.k.L.L.h.k.'), stab=(2, 6, 10, 13), stops=(11, 19, 27, 35, 43))
    snip = lambda b: [(b*BAR+x+d, 42, 3, 127) for x in (60, 78) for d in (0, 4)]; s.parts[-1][3] += [n for b in (11, 19, 27, 35, 43) for n in snip(b)]
    return s.reopen(3, 'F#m F#m C#', [(BASS, gallop(0, 30, 'r.rnr...........', 124)+gallop(1, 30, 'r.rnr.r.r.rnr...', 124)+gallop(2, 25, 'r.rnr.r.rrrrrrrr', 124)), (BRASS, [(0, 42, 26, 122), (0, 43, 26, 118), (BAR, 45, 40, 122), (BAR, 46, 40, 118), (2*BAR, 49, 60, 122), (2*BAR, 53, 60, 118)]), (CHOIR, [(2*BAR, 53, BAR-3, 112), (2*BAR, 59, BAR-3, 112)]), (DRUMS, [(0, 49, 40, 122)]+snip(0)+snip(1)+beat(['K.KKS...........', 'K.KKS.K.K.KKS...', 'K.KKS.K.SSSSSSSS']))])


def you_let_go(slot=33):
    """You Let Go: the Vengeful Wraith, B flat minor, the fastest of them. One flute wails over nothing, a tritone up and down; then the whole of it falls on the party at once and does not draw breath."""
    s = dread('You Let Go', 160, slot, 'Bbm Bbm B F  Bbm Bbm Gb F  Bbm Ebm Bo F  Ebm Bbm Gb F  Ebm Bbm B F  Bbm Bbm E E  Bbm Bbm B F  C#m A B C#m  C#m A D G#  Gb Ab Bbm Bbm  Gb B F F',
        'Bb3:1 C4:1 Db4:1 F4:3 E4:2 | F4:3 Db4:3 Bb3:2 | Gb4:1 F4:1 Gb4:1 Bb4:3 Gb4:2 | F4:3 Eb4:1 C4:1 A3:3 | Bb3:1 Db4:1 F4:1 Bb4:3 A4:2 | Bb4:3 Gb4:3 Eb4:2 | F4:1 D4:1 B3:1 D4:3 F4:2 | A4:3 F4:3 C4:2',
        'Gb5:3 F5:1 Eb5:1 Bb5:3 | Bb5:3 F5:3 Db5:2 | Db6:3 Bb5:1 Gb5:1 Bb5:3 | A5:3 C6:3 F5:2 | Bb5:2 Gb5:1 Eb6:3 Db6:2 | Db6:3 Bb5:3 F5:2 | D#6:1 C#6:1 B5:1 F#5:3 B5:2 | C6:3 A5:3 F5:2',
        'Bb4:8 | F4:4 Db5:4 | E4:8 | G#4:4 B4:4 | Bb4:4 Db5:4 | F5:8 | D#5:4 B4:4 | C5:4 A4:4',
        'G#5:1 C#6:1 D#6:1 E6:3 D#6:1 C#6:1 | E6:3 C#6:3 A5:2 | F#6:1 D#6:1 B5:1 D#6:3 F#6:2 | G#6:4 E6:4 | C#6:1 E6:1 G#6:1 E6:3 C#6:2 | A5:1 C#6:1 E6:1 A6:3 E6:2 | F#6:3 D6:3 A5:2 | G#6:3 D#6:1 C6:4',
        'Db6:3 Bb5:1 Gb5:1 Bb5:3 | C6:3 Ab5:1 Eb6:4 | F6:1 Db6:1 Bb5:1 F5:3 Bb5:2 | Db6:6 r:2 | Bb5:1 Db6:1 Gb6:1 F6:3 Db6:2 | F#6:3 D#6:3 B5:2 | C6:1 F6:1 A5:1 C6:3 F6:2 | A5:2 C6:2 F6:2 Eb6:2',
        ('rrrrrrnnrrrrrrxx', 'rrorrrorrrorrnrn', 'rorrorrorrorrorn', 'r.rr.rr.r.rr.rn.', 'rorrorrnrorrorxn'), ('KhKSKKKSKhKSKKSS', 'KKKSKhKSKKKSKSSS'), 'SSSSKKKKLLMMTTSS', ('K.K.L.K.K.K.L.LL', 'K.K.L.K.K.L.L.LL'), stab=(0, 6, 12, 14), arp=(70, 73, 82, 73))
    s.part(FLUTE, 118, 84, []); s.parts = [q for q in s.parts if q[0] != TIMPANI]
    return s.reopen(3, 'Bbm Bbm F', [(FLUTE, line('Bb5:3 E6:4 Eb6:1 | Bb5:2 Db6:1 E6:5 | r:8', 0, 112, .98)), (STRINGS, [(BAR+6*k, 46+(k % 2), 5, 60+4*k) for k in range(16)]+line('F5:.5 Gb5:.5 A5:.5 Bb5:.5 C6:.5 Bb5:.5 A5:.5 Gb5:.5 F5:.5 Gb5:.5 A5:.5 C6:.5 Eb6:1 F6:1', 2, 122)), (CHOIR, [(BAR, 58, BAR-2, 84), (BAR, 64, BAR-2, 84), (2*BAR, 60, BAR-2, 116), (2*BAR, 66, BAR-2, 116)]), (BASS, [(0, 34, BAR-2, 90), (BAR, 34, BAR-2, 104)]+gallop(2, 29, 'rrrrrrrrrrrrnnnn', 124)), (DRUMS, beat(['................', 'L.......L...L.L.', 'XKKSKKSKKKSSSSSS']))])


def on_the_list(slot=77):
    """On the List: Achlys, E flat minor. A march for an execution: a choir that shouts on the beat, a stiff low brass tune that leans on the half step above, and Vaelen's own tune sung in the middle by people who believe it."""
    s = dread('On the List', 138, slot, 'Ebm Ebm E Bb  Ebm Ebm E Ebm  Ebm B E Bb  Abm Ebm E Ebm  Abm Abm E Bb  Ebm Ebm A A  Ebm Ebm E Bb  F#m D E F#m  F#m D G C#  B Db Ebm Ebm  B E Bb Bb',
        'Eb4:2 Eb4:1 Eb4:1 E4:2 Eb4:2 | Gb4:3 F4:1 Eb4:1 Bb3:3 | E4:2 E4:1 E4:1 G#4:2 E4:2 | Eb4:3 D4:3 Eb4:2 | Bb4:2 Bb4:1 Bb4:1 B4:2 Bb4:2 | B4:3 A#4:1 F#4:1 D#4:3 | G#4:3 E4:3 B3:2 | D4:2 F4:2 Bb4:4',
        'Eb5:3 D5:1 Eb5:1 Ab5:3 | Gb5:3 F5:3 Eb5:2 | E5:3 D#5:1 E5:1 B5:3 | Bb5:3 Gb5:3 Eb5:2 | B5:3 Bb5:1 Ab5:1 Eb5:3 | Ab5:3 B5:3 Ab5:2 | G#5:2 F#5:1 E5:3 B4:2 | D5:3 F5:3 Bb5:2',
        'Bb4:2 Eb5:2 F5:2 Gb5:2 | F5:4 Eb5:4 | C#5:4 E5:4 | A4:8 | Bb4:2 Eb5:2 F5:2 Gb5:2 | Bb5:4 Gb5:4 | E5:4 B4:4 | D5:4 F5:4',
        'C#5:2 F#5:1 F#5:1 A5:3 G#5:1 | F#5:3 A5:3 D6:2 | E5:2 G#5:1 B5:1 E6:3 B5:1 | C#6:6 r:2 | F#5:2 A5:1 C#6:1 F#6:3 E6:1 | D6:3 C#6:1 A5:4 | B5:2 D6:1 G6:3 D6:2 | F6:3 C#6:1 G#5:4',
        'D#6:3 C#6:1 B5:1 F#5:3 | F5:3 Ab5:3 Db6:2 | Eb6:1 Bb5:1 Gb5:1 Bb5:3 Eb6:2 | Gb6:6 r:2 | D#6:1 B5:1 F#5:1 B5:3 D#6:2 | E6:3 B5:3 G#5:2 | F5:3 Bb5:1 D6:4 | F6:2 D6:2 Bb5:2 D6:2',
        ('r.rrr.rrr.rrn.r.', 'r.rrr.rrn.rrr.r.', 'r.rrrorrn.rrrorr', 'r...r...r...n.x.', 'rorrrorrnorrrorx'), ('KsssKsssKKssKsSS', 'KsssKsssKKKKSSSS'), 'SSSSSSSSLLMMTTSS', ('K...ssssK...ssss', 'K...ssssK.K.SSSS'), stab=(0, 4, 8, 12))
    chant = lambda b, root: [(b*BAR+24*k, p, 16, 116) for k in range(4) for p in (root, root+6 if k == 3 else root+7)]
    return s.reopen(4, 'Ebm Ebm E Bb', [(CHOIR, chant(0, 51)+chant(1, 51)+chant(2, 52)+chant(3, 50)), (BRASS, line('r:8 | Eb3:2 Eb3:1 Eb3:1 E3:2 Eb3:2 | E3:2 E3:1 E3:1 G#3:4 | Bb3:4 D4:4', 0, 122)), (BASS, [(b*BAR+24*k, p, 18, 122) for b, p in enumerate((27, 27, 28, 34)) for k in range(4)]), (BELL, [(b*BAR, near(p, 76), 20, 112) for b, p in enumerate((3, 9, 4, 10))]), (DRUMS, [(0, 49, 48, 122)]+beat(['K...K...K...K...', 'K...K...K...KsKs', 'KsssKsssKsssKsss', 'KSSSKSSSSSSSSSSS']))])


def count_to_twenty(slot=78):
    """Count to Twenty: Lethe, B minor. She hums on a music box, and the hum is wrong by one note. Something counts, quicker and quicker; there are exactly twenty of them; then she is there. She counts again in the middle."""
    s = dread('Count to Twenty', 156, slot, 'Bm Bm C F#  Bm Bm C F#  Bm G C F#  Em Bm C Bm  Em Em C F#  Bm Bm F F  Bm Bm C F#  Dm Bb C Dm  Dm Bb Eb A  G A Bm Bm  G C F# F#',
        'F#4:1 B4:.5 F#4:.5 D4:1 F#4:1 B4:3 A#4:1 | B4:1 F#4:1 D4:1 F#4:3 B3:2 | G4:1 C5:.5 G4:.5 E4:1 G4:1 C5:3 B4:1 | A#4:3 F#4:3 C#4:2 | F#4:1 B4:.5 F#4:.5 D5:1 B4:1 F#5:3 F5:1 | D5:3 B4:3 G4:2 | E5:1 C5:1 G4:1 C5:3 E5:2 | C#5:3 A#4:3 F#4:2',
        'G5:3 F#5:1 E5:1 B4:3 | F#5:3 D5:3 B4:2 | G5:1 E5:1 C5:1 E5:3 G5:2 | F#5:6 r:2 | B5:3 A#5:1 B5:1 G5:3 | E5:3 G5:3 B5:2 | C6:3 B5:1 G5:1 E5:3 | A#5:3 C#6:3 F#5:2',
        'B5:2 D6:1 F#6:1 F6:4 | B5:2 D6:1 F#6:1 B6:4 | C6:2 F6:1 A6:1 G#6:4 | C6:2 F6:1 A6:1 C7:4 | B5:2 D6:1 F#6:1 F6:4 | F#6:2 D6:2 B5:4 | C6:2 E6:1 G6:1 F#6:4 | F#6:3 r:5',
        'A5:.5 D6:.5 F6:1 D6:1 A5:3 F5:1 D5:1 | F5:.5 Bb5:.5 D6:1 Bb5:1 F5:3 D6:2 | G5:.5 C6:.5 E6:1 C6:1 G5:3 E6:2 | F6:3 E6:1 D6:4 | D6:.5 F6:.5 A6:1 F6:1 D6:3 A5:2 | Bb5:1 D6:1 F6:1 D6:3 Bb5:2 | G6:3 Eb6:3 Bb5:2 | A5:1 C#6:1 E6:1 G6:1 E6:2 C#6:2',
        'B5:1 D6:1 G6:1 F#6:3 D6:2 | E6:3 C#6:3 A5:2 | B5:1 F#5:1 B5:1 D6:3 F#6:2 | D6:6 r:2 | D6:1 B5:1 G5:1 B5:3 D6:2 | E6:3 C6:3 G5:2 | C#6:3 A#5:1 F#6:4 | E6:2 C#6:2 A#5:2 F#5:2',
        ('r.rr.rn.r.rr.rx.', 'rrnrrxrrnrrxrrnn', 'rorrnrorrnrorrnn', 'r.....n.r.....x.', 'rorrnrorrnrorxxn'), ('KhKSKhSKKhKSKSKS', 'KhKSKhSKKKKSKSSS'), 'KSKSKSKSLLMMTTSS', ('K.....h.L.....h.', 'K.....h.L...h.h.'), stab=(0, 3, 6, 9, 12), choir_lead=BELL)
    at = [0, 9, 18, 26, 34, 41, 48, 54, 60, 65, 70, 74, 78, 81, 84, 86, 88, 90, 92, 94]; twenty = lambda b: [(b*BAR+x, 78+k//2+12*o, 4, 100+k) for k, x in enumerate(at) for o in (0, 1)]
    s.parts = [q for q in s.parts if q[0] != TIMPANI]; s.part(PIZZ, 122, 64, twenty(27))
    for q in s.parts:
        if q[0] in (DRUMS, BASS, PLUCK, STRINGS): q[3] = [n for n in q[3] if n[0]//BAR != 27 or False]       # the bar she counts in has nothing else
    return s.reopen(4, 'Bm Bm C F#', [(BELL, line('B5:2 D6:1 F#6:1 F6:4 | B5:2 D6:1 F#6:1 B6:4 | C6:2 E6:1 G6:1 F#6:4 | r:8', 0, 112, .96)), (BASS, [(b*BAR, p, BAR-3, 96) for b, p in enumerate((35, 34, 36))]), (CHOIR, [(BAR, 54, BAR-2, 76), (BAR, 59, BAR-2, 76), (2*BAR, 54, BAR-2, 92), (2*BAR, 60, BAR-2, 92)]), (PIZZ, twenty(3)), (DRUMS, beat(['................']*3+['............SSSS']))])


def no_room(slot=47):
    """No Room for You: Vaelen at the last door, F minor. The tune she had since 23 December ("Chosen", and the first No Room for You, compose_nereth.vaelen_battle), made over the way the author wants a battle theme since 29 December: she is
    crowned first (choir and horns, a drum roll), the drums never stop, and after the floor goes the drop has her own scene's tune in it, a minor third up."""
    s = dread('No Room for You', 150, slot, 'Fm Fm Gb C  Fm Db Gb Fm  Fm Bo Gb C  Fm Fm Db Bo  Bbm Fm Gb C  Fm Gb Fm Bo  Bbm Fm Db C  Abm E Abm A  Abm E Db Eb  Fm Db Gb C  Fm Bo Gb C',
        'C4:1 C4:1 r:1 C4:1 Db4:1 C4:3 | F4:3 G4:1 Ab4:4 | Gb4:1 Gb4:1 r:1 F4:1 Gb4:1 Db4:3 | F4:3 E4:3 C4:2 | C4:1 C4:1 r:1 F4:1 Ab4:1 G4:3 | B4:3 Ab4:3 F4:2 | Bb4:3 Ab4:1 Gb4:1 F4:3 | E4:3 G4:3 C5:2',
        'C5:1 F5:1 G5:1 Ab5:3 G5:1 Gb5:1 | F5:3 C5:3 Ab4:2 | Db5:1 F5:1 Ab5:1 Db6:3 C6:2 | B5:3 Ab5:3 F5:2 | Bb5:1 Db6:1 C6:1 Bb5:3 Ab5:2 | Ab5:3 G5:1 Gb5:1 F5:3 | Gb5:2 Bb5:1 Db6:3 Bb5:2 | C6:3 G5:3 E5:2',
        'F4:4 Ab4:4 | Gb4:6 F4:2 | C5:4 Ab4:4 | B4:8 | Db5:4 Bb4:4 | C5:6 Ab4:2 | F4:4 Ab4:4 | G4:4 C5:4',
        'Eb5:1 Ab5:1 Bb5:1 B5:3 Bb5:1 A5:1 | Ab5:3 E5:3 B5:2 | Eb6:1 D6:1 Eb6:1 B5:3 Ab5:2 | C#6:3 B5:1 A5:1 E5:3 | Ab5:1 B5:1 Eb6:1 Ab6:3 Gb6:1 F6:1 | E6:3 B5:3 Ab5:2 | F5:1 Ab5:1 Db6:1 F6:3 Eb6:2 | G5:3 Bb5:1 Eb6:4',
        'C6:1 F5:1 G5:1 Ab5:3 C6:2 | Db6:3 C6:1 Ab5:1 F5:3 | Bb5:1 Db6:1 Gb6:1 F6:3 Db6:2 | E6:3 C6:3 G5:2 | F6:1 C6:1 F6:1 Ab6:3 G6:2 | F6:3 D6:1 B5:1 Ab5:3 | Gb6:3 F6:1 Db6:1 Bb5:3 | C6:2 E6:2 G6:2 C6:2',
        ('rr.rr.nnrr.rr.xn', 'r.ror.nor.ror.xn', 'rr.rnr.rrr.rnrx.', 'r..r..n.r..r.x.n', 'rrorrnorrrorrxon'), ('KhSKKhSKKhSKKhSS', 'KKShKKShKKShKSKS'), 'KKSSLLLLMMMMTTSS', ('K..K..K.L..K....', 'K..K..K.L..K.LK.'), stab=(0, 3, 6, 10, 13))
    ch = [(b*BAR, pitch(k), BAR-4, v) for b, v in ((0, 96), (1, 112), (2, 120)) for k in (('F4', 'Ab4', 'C5') if b != 1 else ('Gb4', 'Bb4', 'Db5'))]
    return s.reopen(4, 'Fm Gb Fm C', [(CHOIR, ch), (BRASS, line('C4:4 F4:4 | Gb4:3 Gb4:1 E4:4 | F4:2 G4:2 Ab4:4 | G4:3 G4:1 C5:4', 0, 122)), (TIMPANI, [(b*BAR+x, near(5 if b != 1 else 6, 36), 20, 118) for b in range(4) for x in (0, 48)]), (BASS, [(b*BAR, p, BAR-3, 108) for b, p in enumerate((29, 30, 29, 36))]), (DRUMS, [(0, 49, 48, 124), (2*BAR, 49, 48, 124)]+beat(['L...L...L.L.LLLL', 'M...M...M.M.MMMM', 'L.L.L.L.LLLLLLLL', 'KKKKMMMMTTTTSSSS']))])


PIECES = {'four_battle': one_more, 'atropos_battle': cut_short, 'wraith_battle': you_let_go, 'achlys_battle': on_the_list, 'lethe_battle': count_to_twenty, 'vaelen_battle': no_room}
def install():
    from compose_umbral_rift import ROOT
    for n, f in PIECES.items(): (ROOT/f'games/tbs/sound/songs/mus_nereth_{n}.mid').write_bytes(f().bytes())
if __name__ == '__main__':
    install()
    for n, f in PIECES.items(): s = f(); print(n, s.title, len(s.bytes()), len(s.tracks), check(s))
