#!/usr/bin/env python3
"""Build Ash Jenna's overworld sprite from her four original standing poses.

She takes over SPR_094 (sprite id 0x5e, SPRITE_ASH_JENNA), one of the sprite table's
empty rows, so no other actor shares it. (SPR_090 to SPR_093 are the four
elements' Djinn; never reuse those.)  An overworld sprite of draw kind 8 is a stack of 32x32
frames at 8 bits per pixel (raw indices into the shared 224-colour palette,
index 0 transparent); each animation step contains four distinct frames: front, right, back, left.
Use draw kind 8 with an explicit facing table (as in Aja SPR_072), rather than
mirroring the right eye into the left profile. Preserve all eleven native
animation steps and remap their logical frame references.

  assets/ash_jenna/overworld_1.png  facing left   (mirrored for the side frame)
  assets/ash_jenna/overworld_2.png  front
  assets/ash_jenna/overworld_3.png  back
  assets/ash_jenna/overworld_4.png  facing right

Her six-step walk uses full-body weight shifts, arm swing and alternating
planted boots, with the same cadence as regular Jenna (spr_005 animation 2).
The supplied Ash Jenna artwork and palette remain the source of her walk.
"""
from pathlib import Path
from collections import Counter
import re
import sys

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "assets" / "ash_jenna"
SPRITES = ROOT / "games/tbs/src/graphics/sprite"
SHARED_PALETTE = ROOT / "games/tbs/src/system/memory/basic.png"

FRAME = 32
STEPS = 11
FOOT_ROW = 31  # the last row her feet may touch, as in SPR_042
# Native six-step order: contact, passing, swing, opposite contact,
# opposite passing, opposite swing. Each tuple is (left dx, lift, right dx, lift).
WALK = {30: (-1, 0, 1, 1), 15: (0, 0, 0, 2), 18: (0, 1, 0, 0),
        21: (1, 1, -1, 0), 24: (0, 2, 0, 0), 27: (0, 0, 0, 1)}
SIDE_WALK = {30: (-3, 0, 3, 1), 15: (-1, 0, 1, 2), 18: (2, 1, -2, 0),
             21: (3, 1, -3, 0), 24: (1, 2, -1, 0), 27: (-2, 1, 2, 0)}

palette = Image.open(SHARED_PALETTE).getpalette()[:224 * 3]
colors = np.array(palette, dtype=np.float64).reshape(-1, 3)


def to_lab(rgb):
    rgb = np.asarray(rgb, dtype=np.float64) / 255.0
    rgb = np.where(rgb > 0.04045, ((rgb + 0.055) / 1.055) ** 2.4, rgb / 12.92)
    m = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722],
                  [0.0193, 0.1192, 0.9505]])
    xyz = rgb @ m.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]),
                     200 * (f[..., 1] - f[..., 2])], axis=-1)


palette_lab = to_lab(colors)


def pose(name):
    return Image.open(SOURCE / name).convert("RGBA")


FRONT, BACK = pose("overworld_2.png"), pose("overworld_3.png")
SIDE = pose("overworld_4.png")  # faces right, like SPR_042's side frames


def place(src, rise):
    frame = Image.new("RGBA", (FRAME, FRAME), (0, 0, 0, 0))
    x = (FRAME - src.width) // 2
    y = FOOT_ROW + 1 - src.height - rise
    frame.alpha_composite(src, (x, y))
    return frame


def walk_pose(src, direction, base):
    """Animate boots independently; the stationary torso retains its art."""
    if base not in WALK:
        return place(src, 0)
    pose = place(src, 0)
    x = (FRAME - src.width) // 2
    y = FOOT_ROW + 1 - src.height
    if direction == 1:
        # Profile art has overlapping boots. Split them in depth, shade the
        # far boot, and alternate which foot leads without moving the head.
        cut = y + 23
        boot = pose.crop((x + 8, cut, x + 15, FRAME))
        pose.paste((0, 0, 0, 0), (0, cut, FRAME, FRAME))
        dx1, up1, dx2, up2 = SIDE_WALK[base]
        far = boot.copy()
        far_data = np.array(far)
        far_data[..., :3] = (far_data[..., :3].astype(float) * .78).astype(np.uint8)
        far = Image.fromarray(far_data, "RGBA")
        pose.alpha_composite(far, (x + 8 + dx1, cut - up1))
        pose.alpha_composite(boot, (x + 8 + dx2, cut - up2))
    else:
        # The front/back originals already have separate left and right
        # boot art. Keep the hem fixed; shorten one leg while the other plants.
        cut = y + (24 if direction == 0 else 23)
        mid = FRAME // 2
        left = pose.crop((x + 6, cut, mid, FRAME))
        right = pose.crop((mid, cut, x + 14, FRAME))
        pose.paste((0, 0, 0, 0), (0, cut, FRAME, FRAME))
        dx1, up1, dx2, up2 = WALK[base]
        pose.alpha_composite(left, (x + 6 + dx1, cut - up1))
        pose.alpha_composite(right, (mid + dx2, cut - up2))
    return pose


sheet = Image.new("RGBA", (FRAME, FRAME * STEPS * 4), (0, 0, 0, 0))
for step in range(STEPS):
    base = step * 3
    for offset, src in enumerate((FRONT, SIDE, BACK)):
        frame = walk_pose(src, offset, base)
        sheet.alpha_composite(frame, (0, (step * 4 + offset) * FRAME))
        if offset == 1:
            sheet.alpha_composite(frame.transpose(Image.Transpose.FLIP_LEFT_RIGHT),
                                  (0, (step * 4 + 3) * FRAME))

data = np.asarray(sheet)
visible = data[..., 3] >= 128
lab = to_lab(data[..., :3][visible])
distance = ((lab[:, None, :] - palette_lab[None, 1:, :]) ** 2).sum(axis=2)
indices = np.zeros(visible.shape, dtype=np.uint8)
indices[visible] = distance.argmin(axis=1).astype(np.uint8) + 1
# Her anatomical left eye is on the viewer's right in the front view.
# Native shared palette: bright red 2 (248,0,0), shaded red 48 (248,56,56).
# The left profile exposes the same eye beneath the hair; right stays intact.
for step in range(STEPS):
    for direction, x, y in ((0, 17, 13), (3, 10, 13)):
        row = (step * 4 + direction) * FRAME + y
        assert visible[row:row+2, x].all(), (step, direction)
        indices[row:row+2, x] = (2, 48)
# Standing about she blinks, nods, shakes her head and glances to one side as
# everybody else does. Her head and figure are Jenna's in other colours, so the
# four motions are Jenna's own frames (spr_005, five to a step: front 3, side 1,
# back 4) in Ash Jenna's colours, matched pixel by pixel on the standing frames.
jenna = np.array(Image.open(SPRITES / "spr_005.png")).reshape(-1, FRAME, FRAME)
plain = indices.reshape(-1, FRAME, FRAME)
colour_of = {}
for direction, view, dx, dy in ((0, 3, 0, 0), (1, 1, 2, 1), (2, 4, 0, 0)):
    still = np.roll(jenna[view], (dy, dx), (0, 1))
    both = (still > 0) & (plain[direction] > 0)
    counts = {}
    for theirs, hers in zip(still[both], plain[direction][both]):
        if hers not in (2, 48):                          # the red eye is put in below
            counts.setdefault(int(theirs), Counter())[int(hers)] += 1
    colour_of[direction] = {k: v.most_common(1)[0][0] for k, v in counts.items()}
every = {k: v for d in (2, 1, 0) for k, v in colour_of[d].items()}
own = np.array(sorted(set(plain[:4][plain[:4] > 0].tolist()) - {2, 48}))
nearest = lambda k: int(own[((palette_lab[own] - palette_lab[k]) ** 2).sum(axis=1).argmin()])
# Her left eye when she glances aside: (direction, x, y) of its two pixels. In the
# blink it is shut, and in the nod and the shake it is turned away or under her hair.
GLANCE = ((0, 16, 13), (3, 10, 14))
for step in range(1, 5):
    for direction, view, dx, dy in ((0, 3, 0, 0), (1, 1, 2, 1), (2, 4, 0, 0)):
        theirs = np.roll(jenna[step * 5 + view], (dy, dx), (0, 1))
        hers = np.zeros_like(theirs)
        for k in np.unique(theirs[theirs > 0]):
            hers[theirs == k] = colour_of[direction].get(int(k), every.get(int(k), nearest(k)))
        plain[step * 4 + direction] = hers
        if direction == 1:
            plain[step * 4 + 3] = hers[:, ::-1]
for direction, x, y in GLANCE:
    plain[4 * 4 + direction][y:y + 2, x] = (2, 48)
# The generated boots alone were nearly invisible at native GBA size. Give
# the supplied figure a passing pose (body rises) and a contact pose (body
# settles), and swing the hands in opposition to the leading foot. Work on
# the indexed Ash Jenna artwork so her colours and asymmetric eyes survive.
# Only the six walking steps are changed; other animations keep their frames.
def translate_pixels(src, dx, dy):
    out = np.zeros_like(src)
    x0, x1 = max(0, dx), min(FRAME, FRAME + dx)
    y0, y1 = max(0, dy), min(FRAME, FRAME + dy)
    out[y0:y1, x0:x1] = src[y0-dy:y1-dy, x0-dx:x1-dx]
    return out


def animate_weight_shift(frame, step, direction):
    contact = step in (7, 10)
    passing = step in (5, 8)
    phase = 1 if step in (5, 6, 10) else -1
    body = frame.copy()
    if direction in (0, 2):
        # Split at the edge of the torso, keeping the shoulders attached.
        for x0, x1, swing in ((0, 12, phase), (20, FRAME, -phase)):
            hand = np.zeros_like(body)
            hand[21:27, x0:x1] = frame[21:27, x0:x1]
            body[21:27, x0:x1] = 0
            if passing:
                swing = 0
            # Hands pass the hips at mid-stride; one rises as the other falls.
            hand = translate_pixels(hand, 0, swing * (2 if contact else 1))
            body[hand != 0] = hand[hand != 0]
    else:
        # Profile steps previously differed only in the boots. Shift the
        # visible shoulder and hand by one pixel over the moving hips.
        hand = np.zeros_like(body)
        hand[20:26, 20:FRAME] = frame[20:26, 20:FRAME]
        body[20:26, 20:FRAME] = 0
        hand = translate_pixels(hand, (phase if contact else 0), -1 if passing else 0)
        body[hand != 0] = hand[hand != 0]
    # Passing: lift the head/shoulder/hips together by one pixel. Stretch
    # the planted leg by one pixel at its existing ankle line so its sole
    # remains on the ground. No whole-sprite translation at contact.
    if passing:
        body = translate_pixels(body, 0, -1)
        body[30:] = frame[30:]
    return body


for step in range(5, STEPS):
    for direction in range(3):
        plain[step * 4 + direction] = animate_weight_shift(
            plain[step * 4 + direction], step, direction)
    # Left has its own red eye. Mirror the motion of the right profile,
    # preserving the independently coloured eye in the existing left art.
    plain[step * 4 + 3] = animate_weight_shift(
        plain[step * 4 + 3][:, ::-1], step, 1)[:, ::-1]

indices = plain.reshape(-1, FRAME)
visible = indices > 0
indexed = Image.fromarray(indices, "P")
indexed.putpalette(palette)

assert indexed.size == (FRAME, FRAME * 44), indexed.size
assert indices.max() <= 223 and indices.max() > 15
assert (indices[~visible] == 0).all() and (indices[visible] != 0).all()
for n in range(44):
    assert indices[n * FRAME:(n + 1) * FRAME].any(), f"frame {n} is empty"
indexed.save(SPRITES / "spr_094.png", optimize=False)
template = (SPRITES / "spr_042.tsv").read_text().rstrip()
assert all(int(n) % 3 == 0 for n in re.findall(r"frame (\d+)", template))
script = re.sub(r"frame (\d+)", lambda m: f"frame {int(m[1]) // 3 * 8}", template)
# Match regular Jenna's six-frame walk cadence. The facing groups here
# are eight pointers per step rather than her five, so translate the bases.
walk = (SPRITES / "spr_005.tsv").read_text().splitlines()[2]
assert all(int(n) % 5 == 0 and 5 <= int(n) // 5 <= 10
           for n in re.findall(r"frame (\d+)", walk))
scripts = script.splitlines()
scripts[2] = re.sub(r"frame (\d+)", lambda m: f"frame {int(m[1]) // 5 * 8}", walk)
script = "\n".join(scripts)
facing = [step * 4 + direction for step in range(STEPS)
          for direction in (0, 1, 1, 1, 2, 3, 3, 3)]
(SPRITES / "spr_094.tsv").write_text(script + "\nlist\t" + " ".join(map(str, facing)) + "\n")
print(f"Rebuilt spr_094.png: 44 frames, "
      f"{len(set(indices[visible].tolist()))} colours from the shared palette")
