"""Append local in-between poses from existing indexed character art.
Run once on the R530 original sheets. No changes to existing cells or palettes.
The donor crop coordinates are hand-selected to retain the wind-up torso and
sword while extending the legs. Aja's copied leg crop is mirrored to match
her existing wind-up stance; Ash Jenna uses her own raised-leg cast stance.
"""
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path('games/tbs/src/graphics/monster')


def append_pose(name, old_count):
    path = ROOT / f'{name}.png'
    src = Image.open(path)
    assert src.mode == 'P' and src.size == (64, old_count * 64)

    def frame(index):
        return src.crop((0, index * 64, 64, (index + 1) * 64))

    if name == 'aja':
        pose = frame(2).copy()
        # Clear only the tucked legs. Keep the entire original sword.
        pose.paste(0, (0, 34, 34, 64))
        legs = ImageOps.mirror(frame(4)).crop((0, 34, 34, 54))
        pose.paste(legs, (-2, 33), legs.point(lambda p: 255 if p else 0, 'L'))
    else:
        pose = Image.new('P', (64, 64), 0)
        pose.putpalette(src.getpalette())
        pose.paste(frame(2).crop((0, 0, 64, 51)), (0, -7))
        legs = frame(8).crop((21, 41, 46, 64))
        pose.paste(legs, (19, 40), legs.point(lambda p: 255 if p else 0, 'L'))

    out = Image.new('P', (64, (old_count + 2) * 64), 0)
    out.putpalette(src.getpalette())
    out.paste(src, (0, 0))
    out.paste(pose, (0, old_count * 64))
    out.paste(pose, (0, (old_count + 1) * 64))
    assert out.crop((0, 0, 64, old_count * 64)).tobytes() == src.tobytes()
    save_args = {'transparency': src.info['transparency']} if 'transparency' in src.info else {}
    out.save(path, **save_args)
    print(name, old_count, '→', old_count + 2, 'new pose bbox:', pose.getbbox())


if __name__ == '__main__':
    append_pose('aja', 34)
    append_pose('slime', 14)
