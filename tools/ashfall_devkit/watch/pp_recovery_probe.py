#!/usr/bin/env python3
"""Native diagnostic for Ashfall's six-tile walking PP policy.

Uses ordinary directional input in five exact Nythera scene starts. Only the
temporary diagnostic save is edited (party PP + gauge, flags, position).
No live memory writes, no original save changes, no ROM/save output. Results
are diagnostic receipts, never natural campaign or author acceptance.
"""
import argparse
import struct
from pathlib import Path
from typing import NamedTuple

Q = 65536
TILE = 16 * Q
INTERVAL = 6 * TILE
PARTY = (0, 1, 2)
UNIT_OFFSET = 0x2c0  # SaveBlock.units
UNIT_STRIDE = 0x14c  # BATTLE_UNIT_SIZE
PP_GAUGE = 0x16
PP_MAX = 0x36
PP = 0x3a
WALKING_DISTANCE = 0x1b4  # FieldWork static assert
LANES = {
    "NorthroadMoonlightVillage": (176, 808),
    "NorthroadNytheraAccess": (232, 376),
    "NorthroadNytheraReflection": (152, 392),
    "NorthroadNytheraSpillway": (232, 312),
    "NorthroadNytheraReceiver": (264, 344),
}

class Reading(NamedTuple):
    x: int
    z: int
    counter: int
    pp: tuple
    pp_max: tuple

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

class Cadence:
    """Cross-check every PP change with actual distance and the engine counter."""
    def __init__(self, baseline):
        require(0 <= baseline.counter < INTERVAL, "invalid initial walking counter")
        require(len(baseline.pp) == len(PARTY) and len(baseline.pp_max) == len(PARTY),
                "incomplete party readback")
        require(all(v == 0 for v in baseline.pp), "seeded PP was not zero")
        require(all(v >= 5 for v in baseline.pp_max), "fixture party has insufficient PP capacity")
        self.first = self.last = baseline
        self.wraps = 0
        self.walked = 0
        self.counted = 0
        self.recoveries = []

    def observe(self, current):
        previous = self.last
        require(0 <= current.counter < INTERVAL, "walking counter outside six-tile range")
        require(current.pp_max == previous.pp_max, "party PP capacity changed")
        move = abs(current.x - previous.x) + abs(current.z - previous.z)
        require(move <= 8 * Q, "unexpected movement or scene teleport")
        self.walked += move
        wrap = int(current.counter < previous.counter)
        counted = current.counter - previous.counter + wrap * INTERVAL
        require(counted <= 8 * Q, "counter jumped more than one movement sample")
        self.counted += counted
        expected = tuple(min(v + wrap, maximum) for v, maximum in zip(previous.pp, current.pp_max))
        require(current.pp == expected,
                f"PP change disagrees with six-tile counter: {previous.pp} -> {current.pp}; expected {expected}")
        self.wraps += wrap
        if wrap:
            threshold = self.wraps * INTERVAL - self.first.counter
            # At each sampled wrap, the measured movement must agree with
            # the exact 96px threshold to within one small input sample.
            require(abs(self.walked - threshold) <= 4 * Q,
                    f"PP recovered at {self.walked/Q:.3f}px, not near {threshold/Q:.3f}px")
            self.recoveries.append((self.walked/Q, current.pp, current.counter/Q))
        self.last = current
        return bool(wrap)

    def finish(self):
        require(self.wraps >= 3, "fewer than three observed PP-recovery intervals")
        require(abs(self.walked - self.counted) <= 4 * Q,
                "walking counter does not track measured traversal")
        return self.recoveries

def seed(buf, sp):
    # The three existing campaign party units are seeded to 0 PP and their
    # matching gauge to 0; max PP and all other character stats are untouched.
    for unit in PARTY:
        base = sp.bidx(sp.SAVEBLOCK_OFF + UNIT_OFFSET + unit * UNIT_STRIDE)
        struct.pack_into("<h", buf, base + PP_GAUGE, 0)
        struct.pack_into("<h", buf, base + PP, 0)

def read(game, scene):
    from play import SAVEBLOCK
    require(game.scene() == scene and not game.busy(), "scene changed or event blocked walking")
    field = game.field()
    person = game.person(0)
    require(field and person is not None and person.seen, "no visible field leader")
    counter, = struct.unpack("<i", game.rd(field+WALKING_DISTANCE, 4))
    pp, ppmax = [], []
    for unit in PARTY:
        base = SAVEBLOCK + UNIT_OFFSET + unit * UNIT_STRIDE
        maximum, hp, current = struct.unpack("<3h", game.rd(base + PP_MAX, 6))
        require(hp > 0, f"fixture party member {unit} is downed")
        pp.append(current)
        ppmax.append(maximum)
    return Reading(round(person.x*Q),round(person.z*Q),counter,tuple(pp),tuple(ppmax))

def run(scene, out):
    from play import Game, sp
    from PIL import Image, ImageDraw
    x,z = LANES[scene]
    g = Game(scene, 1, (x,z), party=PARTY, fresh=False,
             on=(0x855,0x854,0x850,0x96f,0x89f,0x8e2,
                 "FLAG_MOONLIGHT_ATTACK_SEEN","FLAG_NYTHERA_JEZERA_TALKED","FLAG_NO_ENCOUNTERS"),
             edit=lambda buf: seed(buf,sp))
    shots = []
    try:
        g.advance(1)
        before = read(g,scene)
        require(abs(before.x-x*Q) <= 2*Q and abs(before.z-z*Q) <= 2*Q,
                "diagnostic start did not reach intended flat lane")
        # Inspect the actual live floor as well as source-selected lane.
        for px in range(x-4,x+37,4):
            require(g.cell(px//16,z//16)[2] == 0,
                    f"diagnostic lane meets a non-flat event/blocked cell: {px},{z}")
        g.run(120)
        baseline = read(g,scene)
        require(baseline == before, "PP, walking counter or position changed while idle")
        trace = Cadence(baseline)
        shots.append(("idle baseline",g.frame().copy()))
        print(f"{scene}: baseline xz=({baseline.x/Q},{baseline.z/Q}), PP={baseline.pp}, max={baseline.pp_max}, counter={baseline.counter/Q}",flush=True)
        # Twelve 32px legs: 384px total, no exit, puzzle, battle or dialogue.
        # Single-frame samples throughout resolve the actual recovery frame.
        for leg in range(12):
            target = (x+32 if leg%2==0 else x)*Q
            direction = "RIGHT" if leg%2==0 else "LEFT"
            for _ in range(90):
                previous = trace.last
                if (direction == "RIGHT" and previous.x >= target) or (direction == "LEFT" and previous.x <= target):
                    break
                g.hold([direction],1)
                current = read(g,scene)
                require(abs(current.z-z*Q) <= Q and (x-3)*Q <= current.x <= (x+35)*Q,
                        "walk left the selected flat lane")
                if trace.observe(current):
                    print(f"recovery {trace.wraps}: measured={trace.walked/Q:.3f}px, PP={current.pp}, counter={current.counter/Q:.3f}",flush=True)
                    if len(shots) < 4:
                        shots.append((f"{trace.walked/Q:.1f}px: PP {current.pp}",g.frame().copy()))
            else:
                raise RuntimeError(f"leg {leg+1} did not reach its target")
        g.run(1)
        trace.observe(read(g,scene))
        recovered = trace.finish()
        final = trace.last
        g.run(120)
        require(read(g,scene) == final, "PP, walking counter or position changed while idle after traversal")
        print(f"PASS {scene}: {len(recovered)} recoveries, walked={trace.walked/Q:.3f}px, counted={trace.counted/Q:.3f}px; idle controls unchanged",flush=True)
    finally:
        if shots:
            sheet = Image.new("RGB",(240*len(shots),160))
            draw = ImageDraw.Draw(sheet)
            for i,(label,frame) in enumerate(shots):
                sheet.paste(frame,(240*i,0))
                draw.text((240*i+3,2),label,fill=(255,64,64))
            sheet.save(out/(scene+"-pp.png"))
        g.stop()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scene", choices=LANES)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    run(args.scene,args.out)

if __name__ == "__main__":
    main()
