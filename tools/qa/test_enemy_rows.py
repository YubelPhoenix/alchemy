"""Every numbered row of the enemies' table stands at its number, and the empty name that ends the table stands once, last.
(30 December 2026: a merge left a second one in the middle, and Kaelen fought with the Baker's moves in the Crucible.)"""
import re
from pathlib import Path


def test_rows_stand_at_their_numbers():
    t = (Path(__file__).resolve().parents[2] / 'games/tbs/src/game/enemies.c').read_text()
    t = t[t.index('gEnemy_Definitions['):]
    row, said, wrong = -1, None, []
    for m in re.finditer(r'\n    // Row (\d+)|\n    \{\n', t):
        if m[1]:
            said = int(m[1])
            continue
        row += 1
        if said is not None and said != row:
            wrong.append((said, row))
        said = None
    assert not wrong, f'(row in the comment, row it is): {wrong[:5]}'
    assert t.count('.name = "\\xff"') == 1


def test_battle_sheets_have_every_frame_that_is_asked_for():
    """An animation that asks for a frame past the end of its sheet unpacks garbage over the battle's memory: Glassback stopped the game when it was first hit (30 December 2026)."""
    from pathlib import Path
    import re
    from PIL import Image
    root = Path(__file__).resolve().parents[2] / 'games/tbs/src'; pairs = re.findall(r'ResourceId_(\w+), (\d+)', (root / 'system/resource/animdata.s').read_text()); bad = []
    art = {label: path for f in (root / 'graphics/monster').glob('*.s') for label, path in re.findall(r'\nMonster_(\w+):\s*\n\s*\.incbin "([^"]+)\.frames\.lz"', f.read_text())}
    for name, sheet in pairs:
        tsv, png = root / f'graphics/sprite/spr_{int(sheet):03d}.tsv', art.get(name)
        if not png or not tsv.exists(): continue
        im = Image.open(root.parents[2] / f'{png}.png'); size = im.width; have = im.height // size; most = max([int(n) for n in re.findall(r'frame (\d+)', tsv.read_text())] or [0])
        if most >= have: bad.append((name, sheet, have, most))
    assert not bad, bad
