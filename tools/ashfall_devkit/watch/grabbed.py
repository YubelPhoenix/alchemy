#!/usr/bin/env python3
"""grabbed.py: a hero whom a monster has hold of is always put back where they stood (battle/pressure.c; the author, 30 December 2026: "just make sure grabbed doesnt break anything. we are messing with the axis").
Plays the built game until each of the three that grab has somebody, then, from that same moment, everything that can end it. After every round whoever isn't held must stand on their own place, on the ground, and only one may be held.   grabbed.py   (needs what retarget.py needs)"""
import struct, sys, tempfile
from pathlib import Path
import play
from play import Game
from retarget import UNIT, PARTY, ACTIONS, symbols
HELD = ACTIONS+328+122                                                                                         # BattleWork.heldGrab, one byte for each enemy place: whom, plus one
GRABBERS = [('Frost Trunk', 234, 0x27e), ('Grotto Maw', 231, 0x277), ('Cistern Drake', 244, 0x292)]
class Held:
    def __init__(s, row, move):
        s.sym = symbols(); b = bytearray(Path(play.ROM).read_bytes()); z = s.sym['gEncounterZones']-0x8000000; f = s.sym['gFormations']-0x8000000+24; e = s.sym['gEnemy_Definitions']-0x8000000+84*row
        for n in range(158): struct.pack_into('<8H', b, z+28*n+4, *[1]*8)
        b[f:f+24] = struct.pack('<2x5H10B2x', row, 0, 0, 0, 0, 2, 0, 0, 0, 0, 2, 0, 0, 0, 0)                       # two of them, and nothing but that move
        at = [i for i in range(0, 69, 2) if move in struct.unpack('<8H', b[e+i:e+i+16])][0]; struct.pack_into('<8H', b, e+at, *[move]*8)
        s.tmp = tempfile.TemporaryDirectory(); rom = Path(s.tmp.name)/'grabbed.gba'; rom.write_bytes(b); s.g = g = Game('LowerWorld', 1, (7972, 4148), off=[0x160], rom=str(rom))
        for n in range(260):
            g.hold([('LEFT', 'RIGHT')[n % 2]], 24)
            if g.scene() != 'LowerWorld': break
        else: raise SystemExit('no encounter came')
        s.to_menu(); s.work = g.word(s.sym['gBattleWork']); s.foes = g.word(s.sym['gEnemyUnits'])
        for _ in range(12):
            s.whole(); s.round({})
            if s.held(): break
        else: raise SystemExit('nobody was grabbed')
        s.whole(); s.state = str(Path(s.tmp.name)/'held.state'); g._cmd('state_save '+s.state); s.place, s.who = next((n, w-1) for n, w in enumerate(s.grabs()) if w)
    def menu(s): p = s.g.frame().getpixel((185, 153))[:3]; return p[0] < 60 and p[1] > 80 and p[2] > 120
    def over(s): return s.g.scene() == 'LowerWorld'
    def to_menu(s):
        for _ in range(900):
            if s.over(): return False
            if s.menu():
                s.g.advance(.6)
                if s.menu(): return True
            s.g.press('A' if not s.g.flag(0x16b) else 'B', .25)
        raise SystemExit('the fight stands still')
    def write(s, at, raw): s.g._cmd(f'write {at:#x} {bytes(raw).hex()}')
    def hp(s, base, i, v=None): most, _, now, _ = struct.unpack('<4h', s.g.rd(base+UNIT*i+0x34, 8)); v = most if v is None else v; s.write(base+UNIT*i+0x38, struct.pack('<h', v)); s.write(base+UNIT*i+0x14, struct.pack('<H', max(1, v*0x4000//max(1, most))))
    def left(s, base, i): return struct.unpack('<h', s.g.rd(base+UNIT*i+0x38, 2))[0]
    def grabs(s): return list(s.g.rd(s.work+HELD, 6))
    def held(s): return [w-1 for w in s.grabs() if w]
    def whole(s):
        for i in range(4): s.left(PARTY, i) > 0 and s.hp(PARTY, i)
        for i in range(2): s.left(s.foes, i) > 0 and s.hp(s.foes, i)
    def round(s, acts):
        """Everybody defends but whom `acts` says: {hero: (command, parameter, foe's place, range)}."""
        g = s.g; g.press('A', 1.0)
        for u in range(4):
            if s.left(PARTY, u) <= 0: continue
            g.press('LEFT', .35); g.press('A', .9)
        for k in range(20):
            u, = struct.unpack('<h', g.rd(s.work+ACTIONS+16*k, 2))
            if u in acts: c, p, t, r = acts.pop(u); s.write(s.work+ACTIONS+16*k+6, struct.pack('<4h', c, p, 0x80 | t, r))
        return s.to_menu()
    def wrong(s):
        ix = s.g.rd(s.work+0x2dc, 4); out = ['two are held'] if len(s.held()) > 1 else []
        for u in range(4):
            o = s.g.rd(s.work+0x74+44*ix[u], 20); actor, = struct.unpack_from('<I', o); ax, az = struct.unpack_from('<2i', o, 12)
            if actor and u not in s.held():
                x, y, z = struct.unpack('<3i', s.g.rd(actor+8, 12)); off = [round(v/65536, 1) for v in (x-ax, y, z-az)]
                if max(map(abs, off)) > .6: out.append(f'{("Isaac", "Garet", "Ivan", "Mia")[u]} is {off} from their place')
        return out
    def case(s, name):
        g = s.g; g._cmd('state_load '+s.state); g.advance(.2); hold, who = s.place, s.who; others = [u for u in range(4) if u != who and s.left(PARTY, u) > 0]; acts = {}; bad = []
        if name == 'it dies': s.hp(s.foes, hold, 1); acts = {u: (0, 0, hold, 1) for u in others}
        if name == 'it falls asleep': s.write(s.foes+UNIT*hold+0x13c, [5])
        if name == 'it is stunned': s.write(s.foes+UNIT*hold+0x13b, [5])
        if name == 'a great Psynergy': acts = {u: (1, p, hold, 7) for u, p in zip(others, (7, 70, 55))}
        if name == 'the held one falls': s.hp(PARTY, who, 1)
        if name == 'the others fall': [s.hp(PARTY, u, 1) for u in others]
        if name == 'everybody falls': [s.hp(PARTY, u, 1) for u in range(4)]
        if name == 'they win': [s.hp(s.foes, i, 1) for i in range(2)]; acts = {u: (1, 7, hold, 7) for u in others}
        if name == 'they run':
            for _ in range(6):
                s.write(s.work+0x46, [40]); g.press('RIGHT', .4); g.press('A', .8)
                if not s.to_menu(): break
                bad += s.wrong()
            return bad or ([] if s.over() else ['still fighting'])
        for n in range(4):
            if not s.round(acts): break
            bad += s.wrong(); acts = {}
            if name == 'everybody falls' or name == 'the others fall': [s.hp(PARTY, u, 1) for u in range(4) if s.left(PARTY, u) > 0 and (u != who or name[0] == 'e')]
        if not s.over():                                                                                       # and whoever was held can fight: two rounds of blows from everybody
            for n in range(2):
                s.whole()
                if not s.round({u: (0, 0, 0 if s.left(s.foes, 0) > 0 else 1, 1) for u in range(4)}): break
                bad += s.wrong()
        return bad
CASES = ['it dies', 'it falls asleep', 'it is stunned', 'a great Psynergy', 'the held one falls', 'the others fall', 'everybody falls', 'they win', 'they run', 'it lets go by itself']
if __name__ == '__main__':
    failed = 0
    for name, row, move in GRABBERS:
        h = Held(row, move)
        for c in CASES: bad = h.case(c); failed += bool(bad); print('WRONG' if bad else 'ok   ', name+':', c, *bad[:3], flush=True)
    sys.exit(failed > 0)
