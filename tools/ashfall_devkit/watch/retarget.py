#!/usr/bin/env python3
"""retarget.py: nobody of the party wastes a turn on a foe who has already fallen (battle/retarget.c; the author, 30 December 2026).
Plays exact rounds in the built game: five foes stand in a line, a round is written over the one that was chosen, the foe aimed at falls, and what the others then do is read out of the battle:
whom they hit, and what it cost. Also that a heal, a revival or a potion never goes to a foe, and that the battle ends when the last one falls.   retarget.py   (needs what play.py needs, and the build's symbols.elf beside the ROM or in ASHFALL_ELF)"""
import os, struct, subprocess, sys, tempfile
from pathlib import Path
import play
from play import Game, SAVEBLOCK, FLAGBITS
UNIT, PARTY, ACTIONS, TURN, FOES, CHOOSING = 0x14c, SAVEBLOCK+0x2c0, 748, 1620, 0x66, 0x16b
ATTACK, PSYNERGY, ITEM, DJINN, SUMMON = 0, 1, 2, 5, 6
foe = lambda n: 0x80 | n
def symbols():
    elf = os.environ.get('ASHFALL_ELF') or str(Path(play.ROM).with_name('symbols.elf')); out = subprocess.check_output([os.environ.get('NM', 'arm-none-eabi-nm'), elf], text=True)
    return {x[2]: int(x[0], 16) for l in out.splitlines() if len(x := l.split()) == 3}
class Fight:
    def __init__(s):
        s.sym = symbols(); b = bytearray(Path(play.ROM).read_bytes()); z = s.sym['gEncounterZones']-0x8000000; f = s.sym['gFormations']-0x8000000+24                  # struct Formation: a layout, five halfword rows, five fewest, five most, and two of padding
        for n in range(148): struct.pack_into('<8H', b, z+28*n+4, *[1]*8)                                       # every encounter is formation 1, and that is five of one kind
        b[f:f+22] = bytes([2, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 5, 0, 0, 0, 0, 5, 0, 0, 0, 0]); s.tmp = tempfile.TemporaryDirectory(); rom = Path(s.tmp.name)/'retarget.gba'; rom.write_bytes(b)
        s.g = g = Game('LowerWorld', 1, (7972, 4148), off=[0x160], rom=str(rom))
        for n in range(260):
            g.hold([('LEFT', 'RIGHT')[n % 2]], 24)
            if g.scene() != 'LowerWorld': break
        else: raise SystemExit('no encounter came')
        for _ in range(60):
            g.advance(.5); p = g.frame().getpixel((185, 153))[:3]
            if p[0] < 60 and p[1] > 80 and p[2] > 120: break
            g.press('A', .3)
        s.state = str(Path(s.tmp.name)/'round.state'); g._cmd('state_save '+s.state); s.work = g.word(s.sym['gBattleWork']); s.enemies = g.word(s.sym['gEnemyUnits'])
        s.line = [v-0x80 for v in struct.unpack('<5H', g.rd(s.work+FOES, 10))]; s.most = [struct.unpack('<2h', g.rd(PARTY+UNIT*i+0x34, 4)) for i in range(4)]
    def write(s, at, raw): s.g._cmd(f'write {at:#x} {bytes(raw).hex()}')
    def unit(s, base, i): return struct.unpack('<4h', s.g.rd(base+UNIT*i+0x34, 8))
    def round(s, acts, hp, pack=(), pp=None):
        """acts: (unit, command, parameter, target, range); hp: the foes', in their line. The first act is only there to fell the foe: the round is under way when it is written. Gives, for each act, the foes hit and the PP spent."""
        g = s.g; g._cmd('state_load '+s.state); g.advance(.2)
        for i, h in enumerate(hp): s.write(s.enemies+UNIT*s.line[i]+0x34, struct.pack('<4h', max(h, 999), 99, h, 99))
        for i in range(4): s.write(PARTY+UNIT*i+0x34, struct.pack('<4h', *s.most[i], s.most[i][0], s.most[i][1] if pp is None else pp))
        if pack: s.write(PARTY+UNIT+0xd8, struct.pack('<15H', *pack, *[0]*(15-len(pack))))
        for _ in range(30):
            if not g.flag(CHOOSING): break
            g.press('A', .5)
        s.write(s.work+ACTIONS, b''.join([struct.pack('<hHHhhhhh', u, 0, 900-n, c, q, t, r, 0) for n, (u, c, q, t, r) in enumerate(acts)]+[struct.pack('<8H', 255, 0, 0x8000, 0, 0, 0, 0, 0)]*(20-len(acts))))
        turn, out, had = {}, {}, [s.unit(PARTY, i)[3] for i in range(4)]
        for k in range(3000):
            g._cmd('run 3'); g.frames += 3; g._cmd('keys %d' % (k % 8 < 2))
            raw = g.rd(s.work+TURN, 0x64)
            if raw[1]: turn[raw[0]] = raw
            for n, (u, *_) in enumerate(acts):
                if n not in out and struct.unpack('<h', g.rd(s.work+ACTIONS+16*n, 2))[0] != u:
                    t = turn.get(u, bytes(100)); left = s.unit(PARTY, u)[3]
                    out[n] = [(s.line.index(v-0x80) if v & 0x80 else 'p%d' % v) for v in t[2:2+t[1]]], had[u]-left; had[u] = left
            if len(out) == len(acts) or g.scene() == 'LowerWorld': break
        g._cmd('keys 0'); return [out.get(n) for n in range(len(acts))]
    def bag(s): return [v & 511 for v in struct.unpack('<15H', s.g.rd(PARTY+UNIT+0xd8, 30)) if v]
    def list(s): n, = struct.unpack('<i', s.g.rd(SAVEBLOCK+20+256, 4)); return n
def check():
    f = Fight(); bad = []; first = (0, ATTACK, 0, foe(2), 1); full = [900, 900, 1, 900, 900]
    def say(name, ok, got): print(('ok   ' if ok else 'WRONG'), name, '' if ok else got); bad.append(name) if not ok else None
    r = f.round([first, (1, 0, 0, foe(2), 1), (2, 0, 0, foe(2), 1)], full); say('an attack goes to the nearest', r[1][0] == [1] and r[2][0] in ([1], [3]), r)
    r = f.round([first, (1, PSYNERGY, 45, foe(2), 2)], [3000, 3000, 1, 3000, 3000]); say('a Psynergy of range 2 keeps its range and is paid once', r[1] == ([0, 1], 4), r)
    r = f.round([first, (1, PSYNERGY, 90, 1, 1)], full); say('a heal stays on the party', r[1][0] == ['p1'], r)
    pack = (0xe2, 0xee, 0xb7)                                                                                   # Smoke Bomb, Oil Drop, Potion
    r = f.round([first, (1, ITEM, 0, foe(2), 1)], full, pack); say('an item goes to the nearest and is used up once', r[1][0] == [1] and f.bag() == [0xee, 0xb7], (r, f.bag()))
    r = f.round([first, (1, ITEM, 2, 1, 1)], full, pack); say('a potion stays on the party', r[1][0] == ['p1'] and f.bag() == [0xe2, 0xee], (r, f.bag()))
    r = f.round([first, (3, PSYNERGY, 5, foe(2), 4), (1, 0, 0, foe(2), 1)], [1]*5)
    for _ in range(60):
        if f.g.scene() == 'LowerWorld': break
        f.g.press('A', .5)
    say('the last foe falls and the battle ends', f.g.scene() == 'LowerWorld', r); f.g.stop(); f.tmp.cleanup(); return bad
if __name__ == '__main__':
    if not play.ready(): sys.exit('retarget.py needs ASHFALL_ROM, ASHFALL_SAVE and ASHFALL_MGBA_HOST')
    sys.exit(1 if check() else 0)
