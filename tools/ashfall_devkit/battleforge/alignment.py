"""Enemy battle alignment: where each enemy's feet land against its battle spot, read from the game's own data.

The battle draws an enemy sprite (Render_PlaceProjectedSprite, field/field/sprite_draw.c) with its image centre
(height/2 - adjust_y) x scale above the projected spot, so the image's bottom edge lands adjust_y x scale below it.
The feet therefore sit (adjust_y - foot_margin) x scale below the spot, where foot_margin is the number of empty
rows under the lowest opaque pixel of the frame. scale is the sprite's metadata scale (sprites.tsv, 8.8), times the
enemy's battle scale (BattleObject_Make: actor->scale, 1.0 unless listed) and the 1.3 that every enemy is drawn at.
The perspective factor is common to every enemy at the same depth and is left out, so values are relative.

Each enemy's spot depth is BattlePlacement_LayoutEnemies' x (-80, or nearer for the listed exceptions).

Used by `battleforge.py align`. Nothing here edits games/.
"""
import re
import statistics
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / 'games' / 'tbs' / 'src'
SPRITES_TSV = SRC / 'graphics' / 'sprite' / 'sprites.tsv'
ANIMDATA = SRC / 'system' / 'resource' / 'animdata.s'
MONSTERS = SRC / 'graphics' / 'monster'
SPRITE_DIR = SRC / 'graphics' / 'sprite'
BATTLE_SPRITES = SRC / 'battle' / 'battle_sprites.c'
PLACEMENT = SRC / 'battle' / 'battle' / 'placement.c'

ENEMY_DRAW_SCALE = 0x14ccc / 0x10000      # BattleObject_Make: enemies are drawn at 1.3 times their size
POSE_STANDING, POSE_LEAP, POSE_CAST, POSE_DAMAGE = 1, 2, 3, 5
KIND_AJA = 44                              # per-frame ground table (AshfallAjaGroundOffsetY); excluded here
ELEVATED_MARGIN = 3                        # rest feet this many sprite rows above adjust_y: treated as a flier
VANILLA_SPRITE_LAST = 493                  # sprites up to here are The Broken Seal's; later ones Ashfall's or TLA's
# Tolerances calibrated on the base game: its own formations put grounded feet up to 5.4 px apart (the hovering
# robed casters on sprite 404 sit 1 px above their spots, most others 2-4 px below), its standing loops bob up to
# 4.9 px and its back frames drift up to 2.5 px. Only Ashfall/TLA sprites are held to the base game's envelope.
GROUND_TOLERANCE = 5.5                     # screen px: grounded members of one formation may differ by this much
# An imported sprite may stand at most this far from the median of its grounded formation-mates (screen px before
# perspective). Native capture of formation 405 (Round 86) showed a 3.6 px residual as a clearly forward enemy.
IMPORT_OUTLIER = 2.5
ROTATION_TOLERANCE = 2.5                   # screen px: a back frame may sit this far from its front frame
RETURN_TOLERANCE = 3.0                     # screen px: standing frames may bob this much


def metadata():
    out = {}
    for line in SPRITES_TSV.read_text().splitlines()[1:]:
        p = line.split('\t')
        if len(p) < 7 or not p[0].startswith('SPR_'):
            continue
        out[int(p[0][4:])] = dict(width=int(p[1]), height=int(p[2]), scale=int(p[3], 16), draw=int(p[4]),
                                  adjust_x=int(p[5]), adjust_y=int(p[6]))
    return out


def frame_sources():
    """Sprite id -> monster PNG, through gSpriteFrameCache_Sources and the monster .s files."""
    label_png = {}
    for f in MONSTERS.glob('*.s'):
        for m in re.finditer(r'(\w+Sprites):\s*\n\s*\.incbin "[^"]*/([\w]+)\.frames\.lz"', f.read_text()):
            label_png[m.group(1)] = MONSTERS / (m.group(2) + '.png')
    out = {}
    for res, sid in re.findall(r'\.2byte ResourceId_(\w+),\s*(\d+)', ANIMDATA.read_text()):
        png = label_png.get('Monster_' + res) or label_png.get(res)
        if png and png.exists():
            out[int(sid)] = png
    return out


def scripts(sid):
    """Animation scripts of a sprite (spr_NNN.tsv): a list of [(frame, length), ...], one per animation."""
    path = SPRITE_DIR / f'spr_{sid:03d}.tsv'
    if not path.exists():
        return []
    out = []
    for line in path.read_text().splitlines():
        if line.startswith('anim'):
            out.append([(int(a), int(b)) for a, b in re.findall(r'frame (\d+) (\d+)', line)])
    return out


def foot_margins(png, width, height):
    """Empty rows under the lowest opaque pixel of each frame (None for an empty frame)."""
    a = np.array(Image.open(png))
    out = []
    for f in range(a.shape[0] // height):
        rows = np.nonzero((a[f * height:(f + 1) * height, :width] != 0).any(axis=1))[0]
        out.append(None if len(rows) == 0 else height - 1 - int(rows[-1]))
    return out


def class_sprites():
    """Class id (row of gBattleSprites) -> sprite id."""
    text = re.sub(r'//[^\n]*', '', BATTLE_SPRITES.read_text())
    body = text[text.index('gBattleSprites[]'):]
    out, depth, start = {}, 0, None
    idx = 0
    for i, ch in enumerate(body):
        if ch == '{':
            depth += 1
            if depth == 2:
                start = i
        elif ch == '}':
            depth -= 1
            if depth == 1:
                m = re.search(r'\.animation\s*=\s*(\d+)', body[start:i])
                out[idx] = int(m.group(1)) if m else 0
                idx += 1
            if depth == 0:
                break
    return out


def battle_scales(defs):
    """Class id -> actor->scale from BattleObject_Make's switch (16.16 -> float); 1.0 when not listed."""
    text = PLACEMENT.read_text()
    body = text[text.index('actor->scale = Q16_ONE;'):text.index('actor->actor = object;')]
    out, pending = {}, []
    for m in re.finditer(r'case\s+([^:]+):|actor->scale\s*=\s*(0x[0-9a-fA-F]+|Q16_ONE)', body):
        if m.group(1):
            pending.append(m.group(1).strip())
        else:
            v = 1.0 if m.group(2) == 'Q16_ONE' else int(m.group(2), 16) / 0x10000
            for label in pending:
                cid = _resolve(label, defs)
                if cid is not None:
                    out[cid] = v
            pending = []
    return out


def _resolve(label, defs):
    label = label.strip()
    if re.fullmatch(r'\d+', label):
        return int(label)
    if label in defs:
        return defs[label]
    m = re.fullmatch(r'(\w+)\s*\+\s*(\w+)', label)
    if m:
        a, b = (_resolve(x, defs) for x in m.groups())
        if a is not None and b is not None:
            return a + b
    return None


def depth_exceptions(defs):
    """Class ids BattlePlacement_LayoutEnemies stands nearer than -80, with their x."""
    text = PLACEMENT.read_text()
    body = text[text.index('void BattlePlacement_LayoutEnemies'):]
    block = body[body.index('xPositions[index] = -80;'):body.index('xPositions[index] = -62;')]
    out = {}
    for label in re.findall(r'->id\s*==\s*([^|)]+?)\s*(?:\)\s*\|\||\|\||\)\))', block):
        cid = _resolve(re.sub(r'//.*', '', label), defs)
        if cid is not None:
            out[cid] = -62
    return out


def measure(sid, meta, png, battle_scale=1.0):
    """One sprite's alignment: rest ground offset, standing bob, pose landings and back-frame drift, in screen px
    below the spot (positive = feet drawn below the spot, i.e. nearer the camera)."""
    md = meta[sid]
    margins = foot_margins(png, md['width'], md['height'])
    px = md['scale'] / 256 * ENEMY_DRAW_SCALE * battle_scale
    below = lambda f: None if f >= len(margins) or margins[f] is None else (md['adjust_y'] - margins[f]) * px  # noqa: E731
    anims = scripts(sid)
    standing = [f for f, _ in anims[POSE_STANDING]] if len(anims) > POSE_STANDING else [0]
    rest = below(standing[0])
    stand_values = [v for v in (below(f) for f in standing) if v is not None]
    poses = {}
    for pose, name in ((POSE_LEAP, 'leap'), (POSE_CAST, 'cast'), (POSE_DAMAGE, 'damage')):
        if len(anims) > pose and anims[pose]:
            last = anims[pose][-1][0]
            v = below(last)
            poses[name] = None if v is None else round(v - rest, 1)
    rotation = []
    if md['draw'] in (2, 22):   # front/back facing: the back frame is the front frame + 1
        for f in sorted(set(standing)):
            b, a = below(f), below(f + 1)
            if a is not None and b is not None:
                rotation.append(round(a - b, 1))
    elevated = margins[standing[0]] is not None and margins[standing[0]] - md['adjust_y'] >= ELEVATED_MARGIN
    return dict(sprite=sid, png=png.name, scale=hex(md['scale']), draw=md['draw'], adjust_y=md['adjust_y'],
                rest_foot_margin=margins[standing[0]], rest=round(rest, 1),
                bob=round(max(stand_values) - min(stand_values), 1) if stand_values else 0.0,
                pose_landing=poses, back_frame_drift=rotation, elevated=elevated,
                aja_table=md['draw'] == KIND_AJA)


def audit(defs, names=None, formations=None):
    """Every enemy class's alignment, and each formation's grounded spread."""
    meta, pngs, cls = metadata(), frame_sources(), class_sprites()
    scales, depths = battle_scales(defs), depth_exceptions(defs)
    first = defs.get('ENEMY_ID_FIRST', 8)
    enemies, problems = {}, []
    for cid, sid in cls.items():
        if sid not in meta or sid not in pngs:
            continue
        r = measure(sid, meta, pngs[sid], scales.get(cid, 1.0))
        r.update(class_id=cid, row=cid - first, depth=depths.get(cid, -80), battle_scale=scales.get(cid, 1.0),
                 name=(names or {}).get(cid - first, ''))
        enemies[cid] = r
        if r['aja_table'] or sid <= VANILLA_SPRITE_LAST:
            continue
        if r['bob'] > RETURN_TOLERANCE and not r['elevated']:
            problems.append(f"class {cid} ({r['name']}, sprite {sid}): standing frames bob {r['bob']} px")
        for d in r['back_frame_drift']:
            if abs(d) > ROTATION_TOLERANCE and not r['elevated']:
                problems.append(f"class {cid} ({r['name']}, sprite {sid}): back frame sits {d:+} px from its front")
                break
    report = []
    for fid, f in enumerate(formations or []):
        fl = f['fields']
        mins, maxs = fl.get('minimumCounts', []), fl.get('maximumCounts', [])
        ids = [m + first for k, m in enumerate(fl.get('memberIds', []))
               if isinstance(m, int) and ((mins[k] if k < len(mins) else 0) or (maxs[k] if k < len(maxs) else 0))]
        rows = [enemies[c] for c in ids if c in enemies and not enemies[c]['aja_table']]
        grounded = [r for r in rows if not r['elevated']]
        if len(grounded) < 2:
            continue
        rests = [r['rest'] for r in grounded]
        depth_set = {r['depth'] for r in grounded}
        spread = round(max(rests) - min(rests), 1)
        entry = dict(formation=fid, members=[(r['class_id'], r['name'], r['rest'], r['depth']) for r in rows],
                     grounded_spread=spread, depths=sorted(depth_set))
        report.append(entry)
        if spread > GROUND_TOLERANCE:
            problems.append(f'formation {fid}: grounded feet differ by {spread} px '
                            + ', '.join(f"{n or c}={v:+}" for c, n, v, _ in entry['members']))
        for r in grounded:
            if r['sprite'] <= VANILLA_SPRITE_LAST:
                continue
            others = [o['rest'] for o in grounded if o is not r]
            residual = round(r['rest'] - statistics.median(others), 1)
            if abs(residual) > IMPORT_OUTLIER:
                problems.append(f"formation {fid}: {r['name'] or r['class_id']} (sprite {r['sprite']}) stands "
                                f"{residual:+} px {'below' if residual > 0 else 'above'} its formation-mates")
        if len(depth_set) > 1:
            problems.append(f'formation {fid}: grounded members stand at different depths {sorted(depth_set)}')
    native = [r['rest'] for c, r in enemies.items()
              if r['sprite'] <= VANILLA_SPRITE_LAST and not r['elevated'] and not r['aja_table']]
    lo, hi = (min(native), max(native)) if native else (None, None)
    for cid, r in enemies.items():
        if r['sprite'] > VANILLA_SPRITE_LAST and not r['elevated'] and not r['aja_table'] and native \
                and not lo <= r['rest'] <= hi:
            problems.append(f"class {cid} ({r['name']}, sprite {r['sprite']}): rest {r['rest']:+} px is outside "
                            f"the base game's grounded range {lo:+}..{hi:+}")
    return dict(enemies=enemies, formations=report, problems=problems,
                native_rest_range=(lo, hi), native_rest_median=round(statistics.median(native), 1) if native else None)


def preview(class_ids, defs, out_path, zoom=3):
    """A host sketch of class_ids standing side by side on one ground line at the same depth, each frame placed as
    Render_PlaceProjectedSprite places it (no perspective, no palette fade). Red: the ground line through the
    spots; dark ellipses: the 16x8 shadows. A sketch for review, not a native screenshot."""
    from PIL import ImageDraw
    meta, pngs, cls, scales = metadata(), frame_sources(), class_sprites(), battle_scales(defs)
    w, h, ground = 80 * len(class_ids), 110, 90
    img = Image.new('RGB', (w, h), (58, 66, 60))
    d = ImageDraw.Draw(img)
    d.line([(0, ground), (w, ground)], fill=(200, 40, 40))
    for i, cid in enumerate(class_ids):
        sid = cls[cid]
        md = meta[sid]
        src = Image.open(pngs[sid])
        a = np.array(src)[:md['height'], :md['width']]
        frame = src.convert('RGBA').crop((0, 0, md['width'], md['height']))
        frame.putalpha(Image.fromarray(((a != 0) * 255).astype('uint8'), 'L'))
        if md['draw'] == 22:
            frame = frame.transpose(Image.FLIP_LEFT_RIGHT)
        s = md['scale'] / 256 * ENEMY_DRAW_SCALE * scales.get(cid, 1.0)
        nw, nh = round(md['width'] * s), round(md['height'] * s)
        frame = frame.resize((nw, nh), Image.NEAREST)
        cx = 40 + 80 * i
        cy = ground - (md['height'] / 2 - md['adjust_y']) * s
        d.ellipse([cx - 8, ground - 4, cx + 8, ground + 4], fill=(24, 24, 24))
        img.paste(frame, (round(cx - nw / 2), round(cy - nh / 2)), frame)
    img.resize((w * zoom, h * zoom), Image.NEAREST).save(out_path)
    return out_path
