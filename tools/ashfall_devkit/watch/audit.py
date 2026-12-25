#!/usr/bin/env python3
"""Looks at every part of a place as a player's screen shows it, and says what the other checks never asked (the author, 25 December 2026, after finding still water, two
figures who looked like one and another town's music by watching a film for a minute): water that does not move, music that is not the place's own, two people who look alike on
one screen, and a picture that changes colour as it opens. Every screen is kept, to be looked at.
    audit.py [SCENE ...] [--out DIR] [--at late|below]"""
import collections, json, re, struct, sys, time
from pathlib import Path
import numpy as np
from PIL import Image
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import play, story, sweep
RETURN_MUSIC = 0x21e                                                # SaveBlock.returnMusic: -1, or a loaded game goes on with the music it was saved in
SONGS = {int(v, 0): k for k, v in re.findall(r'^#define (MUS_\w+) (\d+|0x[0-9a-f]+)', (play.ROOT/'games/tbs/include/songs.h').read_text(), re.M)}


def symbols():
    import os, subprocess
    elf = os.environ.get('ASHFALL_ELF', '/tmp/lb/out/tbs-en/symbols.elf')
    return {x[2]: int(x[0], 16) for l in subprocess.check_output(['arm-none-eabi-nm', elf], text=True).splitlines() if len(x := l.split()) == 3}


def spots(scene):
    """squares he can really stand on, enough of them that every part of the place is on the screen once"""
    import core, sim
    m = core.Map(str(play.ROOT), story.Story.rowof(scene)); door = sweep.doorsteps(scene, most=99); got = set()
    for d in door: got |= set(sim.reach(m, [d], strict=False)[0])
    left = sorted(got, key=lambda c: (c[1], c[0])); out = []
    while left:
        a = left[0]; near = [c for c in left if abs(c[0]-a[0]) <= 7 and abs(c[1]-a[1]) <= 5]; c = near[len(near)//2]; out.append(c)
        left = [q for q in left if abs(q[0]-c[0]) > 7 or abs(q[1]-c[1]) > 5]
    return out


def wet(a):
    """squares of the picture that look like water: blue or violet, and not grey"""
    r, g, b = (a[..., i].astype(int) for i in range(3)); return (b > 40) & (b-g > 12) & (b-r > 14) & (r-g < 45)


def visit(scene, c, out, sym, on, table):
    g = play.Game(scene, 1, (c[0]*16+8, c[1]*16+8), on=on, off=[0x160], edit=lambda b: struct.pack_into('<h', b, play.sp.SAVEBLOCK_OFF+RETURN_MUSIC, -1)); said = []
    try:
        for _ in range(60):
            if not g.busy() and not g.windows(): break
            g.press('A', .4)
        if g.scene() != scene: return dict(spot=c, went=g.scene(), said=['the game went to '+g.scene()])
        me = g.people()[0]
        if abs(me.x-c[0]*16-8) > 24 or abs(me.z-c[1]*16-8) > 24:        # some places put a loaded game back at their door: set him down here all the same
            a = g.word(g.field()+0x14); g._cmd(f'write {a+8:#x} '+struct.pack('<i', c[0]*16+8 << 16).hex()); g._cmd(f'write {a+16:#x} '+struct.pack('<i', c[1]*16+8 << 16).hex()); g.advance(1.5)
        g.advance(.5); F = []
        for _ in range(12): g.run(11); F.append(np.asarray(g.frame().convert('RGB')))
        F = np.stack(F); move = (np.abs(F-F[0].astype(int)).max(0).max(-1) > 6); w = wet(F[0]); w[:, :] &= True
        k = w.reshape(20, 8, 30, 8).mean((1, 3)) > .6; still = k & (move.reshape(20, 8, 30, 8).mean((1, 3)) < .02)
        if k.sum() >= 30 and still.sum() > .7*k.sum(): said.append(f'water stands still ({int(still.sum())} of {int(k.sum())} squares)')
        M = F[0].copy(); M[move] = (255, 0, 0); Image.fromarray(M).save(Path(out)/f'{scene}_{c[0]}_{c[1]}_moves.png')        # red: what moved in two seconds
        song = table.get(g.word(sym['gMPlayInfo_BGM'])); looks = collections.Counter(p.look for p in g.people() if p.seen and getattr(p, 'look', None) not in (None, 0) and p.id > 7)
        Image.fromarray(F[0]).save(Path(out)/f'{scene}_{c[0]}_{c[1]}.png'); return dict(spot=c, song=SONGS.get(song, song), looks={int(a): b for a, b in looks.items()}, said=said)
    finally: g.stop()


BELOW = sweep.STAGES['below'][0]+[0xea0]


def below(scene):
    """does it lie in Nereth?"""
    i = play.SCENES.index; n = i(scene); return n >= i('Bleakwatch') or scene == 'HarbourMercy' or scene.startswith(('NorthroadPort', 'NorthroadVeylan', 'NorthroadElder', 'NorthroadCaer', 'NorthroadDun', 'NorthroadHollow', 'NorthroadSepul'))


def job(a):
    scene, out, at = a; sym = symbols(); rom = Path(play.ROM).read_bytes(); t = {}
    for i in range(260): t.setdefault(struct.unpack_from('<I', rom, sym['gSongTable']-0x08000000+i*8)[0], i)
    rows = []
    try: S = spots(scene)
    except (Exception, SystemExit) as e: return scene, [dict(spot=(0, 0), said=['no way in found: '+repr(e)[:90]])]
    for c in S:
        try: rows.append(visit(scene, c, out, sym, BELOW if below(scene) else sweep.STAGES[at][0], t))
        except Exception as e: rows.append(dict(spot=c, said=['the check itself: '+repr(e)[:90]]))
    return scene, rows


def main(a):
    import multiprocessing as mp
    out = Path(a[a.index('--out')+1] if '--out' in a else '/tmp/audit'); out.mkdir(parents=True, exist_ok=True); at = a[a.index('--at')+1] if '--at' in a else 'late'
    names = [x for i, x in enumerate(a) if not x.startswith('--') and (i == 0 or a[i-1] not in ('--out', '--at'))] or sweep.ours(); got = {}
    with mp.Pool(2) as p:
        for scene, rows in p.imap_unordered(job, [(n, str(out), at) for n in names]):
            got[scene] = rows; songs = sorted({str(r.get('song')) for r in rows if 'song' in r}); print(f"{scene:32s} {len(rows):3d} screens  {'/'.join(songs)}"+''.join(f"\n   {r['spot']}: {s}" for r in rows for s in r['said']), flush=True)
            (out/'audit.json').write_text(json.dumps(got, indent=1))


if __name__ == '__main__': main(sys.argv[1:])
