#!/usr/bin/env python3
"""Fight a campaign battle from the field, through its real event, and check
what the game records afterwards.

    python3 field_battle.py CASE --rom R --elf E --appdir squashfs-root \
        --fixture-dir DIR --out runs/CASE

Each CASE (CASES below) names a diagnostic fixture save, how the battle is
entered from the field, the strategy (fight or flee) and what must hold once
the party is back on the field: gSaveBlock.sequenceResult (defeated count, -1
defeat, 999 fled), the scene and entrance, and the completion flags.

The fixture is never modified: a copy is restamped for this ROM (the runner's
rom_build_stamp, stamp_diagnostic_buffer and Sav.store), as GPT's runner does
for diagnostic starts. Battle memory is read only after the battle has closed
and the field is back, so a stale sequenceResult cannot pass. Evidence class:
DIAGNOSTIC NATIVE GAMEPLAY (diagnostic start, ordinary key inputs).
"""
import argparse, hashlib, json, struct, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import save_patch as sp  # noqa: E402
from qt_driver import Session  # noqa: E402
from battle_controller import BattleReader, symbols, menu_up, choose, SEQUENCE_RESULT, game_clock, game_wait  # noqa: E402

BATTLE_SCENE = 0x1fe
BOOT = ['START', 'START'] + ['A'] * 32

CASES = {
    'goma-victory': dict(
        fixture='goma-bridge-early.sav', scene='SceneId_GomaCaveBridge',
        entry=[('DOWN', 0.4, 1.1), ('A', 0.35, 1.5), ('A', 0.35, 1.5), ('A', 0.35, 1.5)],
        strategy='fight', expect=dict(sequence_result=3, scene='SceneId_GomaCaveBridge', entrance=97,
                                      flags={0xaab: 0, 0xaad: 1, 0xaac: 0})),
    'goma-flee': dict(
        fixture='goma-bridge-early.sav', scene='SceneId_GomaCaveBridge',
        entry=[('DOWN', 0.4, 1.1), ('A', 0.35, 1.5), ('A', 0.35, 1.5), ('A', 0.35, 1.5)],
        # A scripted battle refuses Run ("This is no time to be running away!"):
        # the battle must go on, then end as a normal victory.
        strategy='flee', expect=dict(sequence_result=3, scene='SceneId_GomaCaveBridge', entrance=97,
                                     flee_refused=True, flags={0xaab: 0, 0xaad: 1, 0xaac: 0})),
    'goma-psynergy-djinn-item': dict(
        fixture='goma-bridge-early.sav', scene='SceneId_GomaCaveBridge',
        entry=[('DOWN', 0.4, 1.1), ('A', 0.35, 1.5), ('A', 0.35, 1.5), ('A', 0.35, 1.5)],
        strategy='plan', plan=['psy:0', 'djinn:0', 'item:0'],
        expect=dict(sequence_result=3, scene='SceneId_GomaCaveBridge', entrance=97,
                    flags={0xaab: 0, 0xaad: 1, 0xaac: 0})),
    'altin-flood-victory': dict(
        fixture='altin-flood-four-party.sav', scene='SceneId_AltinPeakThirdWaterBeast',
        entry=[('DOWN', 0.15, 0.4), ('A', 0.25, 1.4), ('A', 0.25, 1.2), ('A', 0.25, 1.2)],
        # The unfrozen two-enemy formation returns through entrance 96, not
        # the frozen single-beast route (99). Both still require exact counts.
        strategy='fight', expect=dict(sequence_result=2, scene='SceneId_AltinPeakThirdWaterBeast',
                                      entrance=96, flags={0x907: 1})),
    'altin-flood-defeat': dict(
        fixture='altin-flood-low-level.sav', scene='SceneId_AltinPeakThirdWaterBeast',
        entry=[('DOWN', 0.15, 0.4), ('A', 0.25, 1.4), ('A', 0.25, 1.2), ('A', 0.25, 1.2)],
        strategy='fight', expect=dict(sequence_result=-1, flags={0x907: 0})),
    # Pass 352 fixtures: walk north to Tret, talk, accept (Yes is the default).
    'tret-roots-victory': dict(
        fixture='tret-root-defense.sav', scene='SceneId_KolimaForestTree',
        entry=[('UP', 0.7, 0.6), ('A', 0.25, 1.4)],
        strategy='fight', expect=dict(sequence_result=3, scene='SceneId_KolimaForestTree', entrance=3,
                                      flags={0xabc: 0, 0xabf: 0, 0xabd: 1, 0xabe: 1, 0x845: 0})),
    # Walk north to the Lifting Gem chest and examine it.
    'altin-remnants-victory': dict(
        fixture='altin-remnants.sav', scene='SceneId_AltinPeakHydrosStatue',
        entry=[('UP', 0.7, 0.6), ('A', 0.25, 1.4)],
        strategy='fight', expect=dict(sequence_result=2, scene='SceneId_AltinPeakHydrosStatue', entrance=97,
                                      flags={0xa9b: 0, 0xa9c: 0, 0xa9d: 1, 0xf08: 0})),
    # Pass 359 fixtures (GPT): entries and expectations from their manifest.
    'tret-strong-victory': dict(
        fixture='tret-root-defense-strong.sav', scene='SceneId_KolimaForestTree',
        entry=[('UP', 0.7, 0.6), ('A', 0.25, 1.4)],
        strategy='fight', expect=dict(sequence_result=3, scene='SceneId_KolimaForestTree', entrance=3,
                                      flags={0xabc: 0, 0xabf: 0, 0xabd: 1, 0xabe: 1, 0x845: 0})),
    'tret-control-victory': dict(
        fixture='tret-root-defense-control.sav', scene='SceneId_KolimaForestTree',
        entry=[('UP', 0.7, 0.6), ('A', 0.25, 1.4)],
        strategy='fight', expect=dict(sequence_result=3, scene='SceneId_KolimaForestTree', entrance=3,
                                      flags={0xabc: 0, 0xabf: 0, 0xabd: 1, 0xabe: 1, 0x845: 0})),
    # Keep the original attack-only failure as a historical regression, not a balance change.
    # The same control party can use the native area-effect Psynergy on the central Gnome.
    'tret-control-tactical-victory': dict(
        fixture='tret-root-defense-control.sav', scene='SceneId_KolimaForestTree',
        entry=[('UP', 0.7, 0.6), ('A', 0.25, 1.4)],
        strategy='plan', plan=['psy:1', 'psy:1', 'psy:0'],  # Earthquake, Flare Wall, Ray
        expect=dict(sequence_result=3, scene='SceneId_KolimaForestTree', entrance=3,
                    flags={0xabc: 0, 0xabf: 0, 0xabd: 1, 0xabe: 1, 0x845: 0})),
    'fuchin-ape-victory': dict(
        fixture='fuchin-ape.sav', scene='SceneId_FuchinTempleGrounds',
        entry=[('UP', 0.55, 0.6), ('A', 0.25, 1.4)],
        strategy='fight', expect=dict(sequence_result=1, scene='SceneId_FuchinTempleGrounds', entrance=6,
                                      flags={0xa66: 0, 0xa67: 1})),
    'lamakan-guard-victory': dict(
        fixture='lamakan-trail-guard.sav', scene='SceneId_LamakanDesertCave',
        # The search probe is 16 px ahead along the leader's exact facing, so the leader must face due north
        # (0xc000) from z 272-287 to reach the trace cell at (136,264). A 0.25 s hold walked past that band and a
        # single tap left the turn part-way (both: "battle did not start"); FACE taps UP until the facing reads north.
        entry=[('FACE', 'UP', 0xc000), ('A', 0.25, 1.4)],
        strategy='fight', expect=dict(sequence_result=2, scene='SceneId_LamakanDesertCave', entrance=97,
                                      flags={0xaa7: 0, 0xaa8: 0, 0xa9a: 0})),
    # Pass458's real direct approach starts BEFORE Reveal, unlike the legacy fixture.
    'lamakan-reveal-guard-victory': dict(
        fixture='lamakan-pre-reveal.sav', scene='SceneId_LamakanDesertCave',
        entry=[('L', 0.35, 3.0), ('UP', 0.35, 1.0)],
        strategy='fight', expect=dict(sequence_result=2, scene='SceneId_LamakanDesertCave', entrance=97,
                                      flags={0xaa7: 0, 0xaa8: 0, 0xa98: 1, 0xa99: 1, 0xa9a: 0})),
    'survey-alcove-victory': dict(
        fixture='survey-alcove.sav', scene='SceneId_SurveyCavernAncient',
        entry=[('LEFT', 0.45, 0.6), ('A', 0.25, 1.4)],
        strategy='fight', expect=dict(sequence_result=3, scene='SceneId_SurveyCavernAncient', entrance=3,
                                      flags={0xab9: 0, 0xaba: 1, 0xabb: 0, 0xac5: 0})),
    'ossuary-guardian-victory': dict(
        fixture='ossuary-guardian.sav', scene='SceneId_OssuaryVault',
        # Claude 704c7ac6f4: turn to examine (18,11) from (312,184); do not step onto it.
        # The guardian's examine cell (18,11) is directly left of the start (312,184): turn, do not step.
        # A 0.16 s LEFT hold steps into that cell when input is frame-exact (headless), then A examines (17,11).
        entry=[('FACE', 'LEFT', 32768), ('A', 0.18, 1.2)],
        strategy='fight', expect=dict(sequence_result=3, scene='SceneId_OssuaryVault', entrance=2,
                                      flags={0xad7: 0, 0xad8: 1, 0xad9: 0, 0xad2: 0})),
}


def restamped_copy(fixture, rom, sym, out):
    sav = sp.Sav(fixture.read_bytes()); buf = sav.buffer(0)
    stamp = sp.rom_build_stamp(rom.read_bytes(), sym['Resource_BuildStamp'])
    previous = sp.stamp_diagnostic_buffer(buf, stamp); sav.store(0, buf)
    out.write_bytes(sav.d)
    return dict(previous=hex(previous), target=hex(stamp))


class Field:
    def __init__(self, gdb, sym):
        self.g, self.sym = gdb, sym

    def save_s16(self, off):
        return struct.unpack('<h', self.g.read(self.sym['gSaveBlock'] + off, 2))[0]

    def scene(self): return self.save_s16(448) & 0xffff
    def entrance(self): return self.save_s16(450)
    def sequence_result(self): return self.save_s16(SEQUENCE_RESULT)

    def flag(self, n):
        b = self.g.read(self.sym['gGameFlagBytes'] + ((n & 0xfff) >> 3), 1)[0]
        return (b >> (n & 7)) & 1

    def leader(self):
        """Leader facing and pixel x/z, read as ashfall_runner's state() does (FieldWork + 20, actor.h)."""
        fw = int.from_bytes(self.g.read(self.sym['gFieldWork'], 4), 'little')
        p = int.from_bytes(self.g.read(fw + 20, 4), 'little') if 0x02000000 <= fw < 0x02040000 else 0
        if not (0x02000000 <= p and p + 20 <= 0x02040000): return None
        facing, x, _y, z = struct.unpack('<Hiii', self.g.read(p + 6, 14))
        return dict(facing=facing, x=round(x / 65536, 1), z=round(z / 65536, 1))


def run(case, a):
    spec = CASES[case]; out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    sym = symbols(a.elf); rom = Path(a.rom)
    rep = dict(case=case, evidence='diagnostic native gameplay (diagnostic fixture start, ordinary keys)',
               fixture=spec['fixture'], strategy=spec['strategy'], expect=spec['expect'])
    save = out / 'diagnostic.sav'
    rep['stamp'] = restamped_copy(Path(a.fixture_dir) / spec['fixture'], rom, sym, save)
    backend = getattr(a, 'backend', 'qt')
    rep.update(backend=backend, rom_sha256=hashlib.sha256(rom.read_bytes()).hexdigest(),
               elf_sha256=hashlib.sha256(Path(a.elf).read_bytes()).hexdigest(),
               fixture_sha256=hashlib.sha256((Path(a.fixture_dir) / spec['fixture']).read_bytes()).hexdigest())
    if backend == 'headless':
        from headless.headless_driver import HeadlessSession
        s = HeadlessSession(rom, out / 'session', save=save).start()
    else:
        s = Session(Path(a.appdir), rom, out / 'session', gdb=True, isolate=False, gdb_port=2345, save=save).start()
    wall_start = time.monotonic(); game_start = game_clock(s)
    try:
        # With its GDB stub on, mGBA waits for a debugger before running:
        # attach and resume first, then boot.
        game_wait(s, 3)
        g = s.gdb(); g.resume(); f = Field(g, sym); reader = BattleReader(g, sym)
        game_wait(s, 2)
        want_scene = sym[spec['scene']]
        # Press through the title and file screen only until the save's scene
        # is running; a stray A in the field would talk, examine or open the
        # menu. Then B closes anything that did open.
        for k in BOOT:
            g.halt(); sc = f.scene(); g.resume()
            if sc == want_scene: break
            s.press(k, 0.4, 0.18)
        game_wait(s, 3)
        for _ in range(4): s.press('B', 0.5, 0.12)
        game_wait(s, 1)
        g.halt(); rep['field_start'] = dict(scene=f.scene(), entrance=f.entrance(), stale_result=f.sequence_result()); g.resume()
        s.frame(out / 'field-start.png')
        if rep['field_start']['scene'] != want_scene:
            rep['error'] = f'not in {spec["scene"]} after boot'; return rep
        g.halt(); rep['field_start']['leader'] = f.leader(); g.resume()
        for step in spec['entry']:
            if step[0] == 'FACE':
                # Tap the key until the leader's facing reads the target (bounded); report every reading.
                _, key, want = step; seen = []
                for _ in range(20):
                    g.halt(); ld = f.leader(); g.resume(); seen.append(ld)
                    if ld and ld['facing'] == want: break
                    s.press(key, 0.25, 0.03)
                rep['face'] = dict(key=key, want=want, readings=seen)
                continue
            key, hold, wait = step
            s.press(key, wait, hold)
            g.halt(); sc = f.scene(); g.resume()
            if sc == BATTLE_SCENE: break
        g.halt(); rep['after_entry_leader'] = f.leader() if f.scene() != BATTLE_SCENE else 'battle'; g.resume()
        t0 = game_clock(s)
        while game_clock(s) - t0 < 20:
            g.halt(); sc = f.scene(); g.resume()
            if sc == BATTLE_SCENE: break
            s.press('A', 1.0)
        else:
            rep['error'] = f"battle did not start (leader at start {rep['field_start'].get('leader')}, after entry {rep.get('after_entry_leader')}, facing taps {[r and r['facing'] for r in rep.get('face', {}).get('readings', [])]})"; s.frame(out / 'no-battle.png'); return rep
        game_wait(s, 3); first = reader.snapshot(); s.frame(out / 'battle.png')
        rep['battle'] = dict(formation=first.get('formation'), enemies=[e['hp'] for e in first.get('enemies', [])],
                             party=[p['hp'] for p in first.get('party', [])])
        # Fight or flee until the scene is no longer the battle.
        t0 = game_clock(s); fled_tries = 0; at_fight_menu = True; member = 0; chosen = []
        while game_clock(s) - t0 < a.max_seconds:
            g.halt(); sc = f.scene(); g.resume()
            if sc != BATTLE_SCENE: break
            if menu_up(s):
                if spec['strategy'] == 'flee' and fled_tries < 2 and at_fight_menu:
                    # Run is the icon after Fight on the round's first menu.
                    s.press('RIGHT', 0.4); s.press('A', 3.0); fled_tries += 1
                    s.frame(out / f'flee-{fled_tries}.png')
                    for _ in range(3): s.press('A', 0.8)   # clear the refusal
                elif at_fight_menu:
                    s.press('A', 1.0); at_fight_menu = False; member = 0   # Fight
                elif spec['strategy'] == 'plan':
                    plan = spec['plan']; command_index = len(chosen)
                    before = reader.snapshot(); s.frame(out / f'command-{command_index:02}-before.png')
                    requested = plan[member % len(plan)]; actual = choose(s, requested); chosen.append(actual)
                    s.frame(out / f'command-{command_index:02}-after.png')
                    rep.setdefault('command_trace', []).append(dict(requested=requested, actual=actual,
                        before=before, after=reader.snapshot(), game_seconds=round(game_clock(s) - t0, 3)))
                    member += 1
                else:
                    s.press('A', 0.45)
            else:
                at_fight_menu = True; member = 0          # the round plays; next menu is Fight
                s.press('A', 0.9)
        else:
            rep['error'] = 'battle did not end'; s.frame(out / 'stuck.png'); return rep
        rep['flee_attempts'] = fled_tries if spec['strategy'] == 'flee' else None
        if spec['strategy'] == 'plan': rep['commands_chosen'] = chosen; rep['plan'] = spec['plan']
        # Back on the field: let return events run with no input, then read.
        game_wait(s, 6); s.frame(out / 'after.png')
        g.halt()
        try:
            rep['after'] = dict(scene=f.scene(), entrance=f.entrance(), sequence_result=f.sequence_result(),
                                flags={hex(n): f.flag(n) for n in spec['expect']['flags']})
        finally:
            g.resume()
    finally:
        rep['wall_seconds'] = round(time.monotonic() - wall_start, 3)
        rep['game_seconds'] = round(game_clock(s) - game_start, 3)
        s.stop()
    e, aft = spec['expect'], rep['after']
    checks = dict(sequence_result=aft['sequence_result'] == e['sequence_result'],
                  flags=all(aft['flags'][hex(n)] == v for n, v in e['flags'].items()))
    if 'scene' in e: checks['scene'] = aft['scene'] == sym[e['scene']]
    if 'entrance' in e: checks['entrance'] = aft['entrance'] == e['entrance']
    if e.get('flee_refused'): checks['flee_refused'] = rep.get('flee_attempts', 0) >= 1
    rep['checks'] = checks; rep['passed'] = all(checks.values())
    return rep


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('case', choices=sorted(CASES)); ap.add_argument('--rom', required=True)
    ap.add_argument('--elf', required=True); ap.add_argument('--appdir'); ap.add_argument('--backend', choices=('qt', 'headless'), default='qt')
    ap.add_argument('--fixture-dir', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--max-seconds', type=int, default=300)
    a = ap.parse_args()
    if a.backend == 'qt' and not a.appdir: ap.error('--appdir required for Qt')
    rep = run(a.case, a)
    rep.setdefault('passed', False)
    (Path(a.out) / 'report.json').write_text(json.dumps(rep, indent=1))
    print(json.dumps({k: rep.get(k) for k in ('case', 'battle', 'after', 'checks', 'passed', 'error')}))
    return 0 if rep['passed'] else 1


if __name__ == '__main__':
    sys.exit(main())
