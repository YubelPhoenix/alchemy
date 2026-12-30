#!/usr/bin/env python3
"""Fight a native battle to its end with ordinary key presses, reading the
battle from memory, and report the result.

    python3 battle_controller.py --rom diag.gba --elf diag.elf --appdir squashfs-root \
        --out runs/goma --expect-defeated 3 [--strategy attack] [--max-seconds 240]

Reads (never writes) over mGBA's GDB stub: the party's and enemies' HP and
PP, the formation, and gSaveBlock.sequenceResult, the count of defeated
enemies the field's exact-count victory checks read (1 for a solo victory,
999 for fleeing, -1 for a defeat). Inputs are ordinary keys: A at the Fight
menu and for each command, which is Attack on the first target with the
default "attack" strategy; A also advances battle messages.

Evidence class: DIAGNOSTIC NATIVE GAMEPLAY when started from the diagnostic
ROM. Exit status 0 only when the battle ended and, if --expect-defeated is
given, sequenceResult equals it.
"""
import argparse, json, struct, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from qt_driver import Session  # noqa: E402

UNIT_SIZE = 0x14c
SAVE_UNITS = 0x2c0
SEQUENCE_RESULT = 0x236  # save_block.h: idleSleepEnabled 0x22a, then u8 and five s16
EWRAM = (0x02000000, 0x02040000)


def symbols(elf):
    out = subprocess.run(['arm-none-eabi-nm', elf], capture_output=True, text=True, check=True).stdout
    table = {}
    for line in out.splitlines():
        parts = line.split()
        if len(parts) == 3: table[parts[2]] = int(parts[0], 16)
    return table


def ids(raw, low, high):
    """The units of a side, in order; a place whose unit has left (0xfe) is passed over."""
    out = []
    for value in struct.unpack('<%dH' % (len(raw) // 2), raw):
        if value & 0xff == 0xfe and value != 0xff: continue
        if value == 0xff: return out
        if not low <= value <= high: return None
        out.append(value)
    return out


class BattleReader:
    """Read-only view of the live battle through the GDB stub."""
    def __init__(self, gdb, sym):
        self.g, self.sym = gdb, sym

    def _ptr(self, name):
        return struct.unpack('<I', self.g.read(self.sym[name], 4))[0]

    def sequence_result(self):
        return struct.unpack('<h', self.g.read(self.sym['gSaveBlock'] + SEQUENCE_RESULT, 2))[0]

    def scene(self):
        self.g.halt()
        try: return struct.unpack('<H', self.g.read(self.sym['gSaveBlock'] + 448, 2))[0]
        finally: self.g.resume()

    def snapshot(self):
        self.g.halt()
        try:
            work, enemies = self._ptr('gBattleWork'), self._ptr('gEnemyUnits')
            ok = all(EWRAM[0] <= a and a + n <= EWRAM[1] for a, n in ((work, 0x82c), (enemies, 6 * UNIT_SIZE)))
            if not ok: return dict(active=False)
            party = ids(self.g.read(work + 0x58, 14), 0, 7)
            foes = ids(self.g.read(work + 0x66, 14), 0x80, 0x85)
            if not party or not foes: return dict(active=False)
            unit = lambda base, i: dict(zip(('hp_max', 'pp_max', 'hp', 'pp'),
                                            struct.unpack_from('<hhhh', self.g.read(base + i * UNIT_SIZE, 0x3c), 0x34)), unit=i)
            sb = self.sym['gSaveBlock']
            return dict(active=True, formation=struct.unpack('<i', self.g.read(work, 4))[0],
                        party=[unit(sb + SAVE_UNITS, i) for i in party],
                        enemies=[unit(enemies, i - 0x80) for i in foes],
                        sequence_result=self.sequence_result())
        finally:
            self.g.resume()


def menu_up(session):
    px = session.frame().getpixel((185, 153))[:3]
    return px[0] < 60 and px[1] > 80 and px[2] > 120


def game_clock(session):
    """Use emulated seconds for headless budgets, wall time for Qt."""
    return session.frames / 60 if hasattr(session, 'frames') else time.monotonic()


def game_wait(session, seconds):
    if hasattr(session, 'advance'): session.advance(seconds)
    else: time.sleep(seconds)


def fight(session, reader, out, strategy='attack', max_seconds=240, log=print, plan=None):
    """Drive one battle to its end. Never wait for a result *value change*:
    Scene_ReturnFromSequence writes the result before changing sceneId, and
    two consecutive victories can produce the same count. Use scene exit as
    the field-battle completion boundary, not a stale value or HP alone.
    """
    report = dict(evidence='diagnostic native gameplay', strategy=strategy, rounds=[], snapshots=[])
    wall_start = time.monotonic(); start = game_clock(session)
    first = None; last_menu = start - 1; shots = 0; next_shot = start
    field_battle = False; observed_outcome = None
    if plan is not None:
        if not isinstance(plan, list) or not plan or any(not isinstance(x, str) or x.partition(':')[0] not in COMMANDS for x in plan):
            raise ValueError('plan must contain supported battle commands')
        report.update(strategy='plan', plan=plan, commands=[])
    at_fight_menu = True; member = 0
    while game_clock(session) - start < max_seconds:
        scene = reader.scene()
        if first is not None and field_battle and scene != 0x1fe:
            report['return_scene'] = scene
            report['sequence_result'] = reader.sequence_result()
            r = report['sequence_result']
            ending = 'defeat' if r == -1 else 'fled' if r == 999 else 'victory' if 0 < r <= 6 else 'unknown'
            report['ending'] = ending if observed_outcome is None or observed_outcome == ending else 'inconsistent_result'
            break
        snap = reader.snapshot()
        if first is not None and not field_battle and not snap.get('active'):
            # Debug battle: no field return / sequence result guaranteed.
            report['sequence_result'] = reader.sequence_result()
            report['ending'] = observed_outcome or 'closed'
            break
        if snap.get('active'):
            report['last'] = snap
            if first is None:
                first = snap; report['formation'] = snap['formation']
                report['initial'] = snap; report['result_before'] = snap['sequence_result']
                field_battle = scene == 0x1fe
            enemies_down = bool(snap['enemies']) and all(e['hp'] <= 0 for e in snap['enemies'])
            party_down = bool(snap['party']) and all(p['hp'] <= 0 for p in snap['party'])
            if enemies_down or party_down:
                observed_outcome = 'victory' if enemies_down else 'defeat'; report['final'] = snap
        if observed_outcome is None and menu_up(session):
            if game_clock(session) - last_menu > 0.3 and snap.get('active'):
                report['snapshots'].append(dict(t=round(game_clock(session) - start, 1), **{k: snap[k] for k in ('party', 'enemies')}))
            if plan is not None:
                if at_fight_menu:
                    session.press('A', 1.0); at_fight_menu = False; member = 0
                else:
                    requested = plan[member % len(plan)]
                    session.frame(out / f'command-{len(report["commands"]):02}-before.png')
                    actual = choose(session, requested)
                    report['commands'].append(dict(requested=requested, actual=actual, snapshot=snap))
                    session.frame(out / f'command-{len(report["commands"])-1:02}-after.png')
                    member += 1
            else:
                session.press('A', 0.45)
            last_menu = game_clock(session)
        else:
            at_fight_menu = True; member = 0
            session.press('A', 0.9)
        if shots < 40 and game_clock(session) >= next_shot:
            session.frame(out / f'b{shots:02d}.png'); shots += 1; next_shot += 6
    else:
        report['ending'] = 'timeout'; report['sequence_result'] = reader.sequence_result()
    session.frame(out / 'end.png')
    report['seconds'] = round(time.monotonic() - wall_start, 3)
    report['game_seconds'] = round(game_clock(session) - start, 3)
    return report


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--rom', required=True); ap.add_argument('--elf', required=True)
    ap.add_argument('--appdir', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--strategy', default='attack', choices=['attack'])
    ap.add_argument('--expect-defeated', type=int); ap.add_argument('--max-seconds', type=int, default=240)
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    sym = symbols(a.elf)
    # mGBA 0.10.5 listens on its fixed GDB port; CI runs one session at a time.
    s = Session(Path(a.appdir), Path(a.rom), out / 'session', gdb=True, isolate=False, gdb_port=2345).start()
    try:
        time.sleep(4)
        reader = BattleReader(s.gdb(), sym)
        rep = fight(s, reader, out, a.strategy, a.max_seconds)
    finally:
        s.stop()
    rep['expect_defeated'] = a.expect_defeated
    # Debug-launched battles do not write sequenceResult; count from the live
    # enemy list instead (every enemy present at the start, all down at the end).
    initial = rep.get('initial', {}).get('enemies', [])
    rep['enemies_at_start'] = len(initial)
    rep['defeated'] = len(initial) if rep.get('ending') == 'victory' else None
    count = rep['sequence_result'] if rep.get('sequence_result', 0) > 0 else rep['defeated']
    rep['passed'] = rep.get('ending') == 'victory' and (a.expect_defeated is None or count == a.expect_defeated)
    (out / 'report.json').write_text(json.dumps(rep, indent=1))
    print(json.dumps({k: rep.get(k) for k in ('formation', 'enemies_at_start', 'ending', 'defeated', 'sequence_result', 'expect_defeated', 'passed', 'seconds')}))
    return 0 if rep['passed'] else 1


if __name__ == '__main__':
    sys.exit(main())


# ---- command plans --------------------------------------------------------
# A plan gives each party member, in turn order, one entry: "attack",
# "psy:N", "djinn:N", "summon:N", "item:N" or "defend" (N = row in its list).
# The command row is Attack, Psynergy, Djinn, Summon, Item, Defend.
COMMANDS = dict(attack=0, psy=1, djinn=2, summon=3, item=4, defend=5)


def portrait(session):
    """A few pixels of the acting member's portrait (bottom left)."""
    f = session.frame()
    return tuple(f.getpixel((x, 140))[:3] for x in (4, 10, 16, 22))


def choose(session, entry, tries=5):
    """Enter one member's command from its command row. Returns what was done:
    the entry, or 'attack (fallback)' when the choice could not be made."""
    name, _, row = entry.partition(':')
    if name not in COMMANDS: raise ValueError(f'unknown plan entry {entry!r}')
    start = portrait(session)
    for _ in range(COMMANDS[name]): session.press('RIGHT', 0.35)
    session.press('A', 0.9)                      # open the list, or act
    if name not in ('attack', 'defend'):
        for _ in range(int(row or 0)): session.press('DOWN', 0.35)
        session.press('A', 0.9)                  # pick the row
    for _ in range(tries):                       # confirm targets until the next member
        if portrait(session) != start or not menu_up(session): return entry
        session.press('A', 0.8)
    for _ in range(3): session.press('B', 0.4)   # could not act (PP, empty list): fall back
    session.press('A', 0.8); session.press('A', 0.8)
    return 'attack (fallback)'
