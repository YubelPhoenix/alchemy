#!/usr/bin/env python3
"""R654: furnish the western memory fragment using its own native Vale art.

Only the existing gallery is touched. Keep the earned bridge strips, actor
triggers, underlying timber art and all approach/return cells intact.
"""
import json
import mapfab as m
import assetforge as af

REF = 'fab_rift_fractured'
DONOR = (11, 13, 3, 2)
TARGET = (13, 33)


def apply():
    source = m.Source.get(REF)
    assert (source.W, source.H, source.offs) == (44, 42, [(0, 0), (44, 0), (0, 42)])
    sx, sy, width, height = DONOR
    tx, ty = TARGET
    donor = af.donor_review(dict(source=REF, origin=[sx, sy], w=width, h=height,
                                 cells=[], overhead=[]))
    # The reviewed source contains the complete pot and plant, with no upper
    # art continuing beyond the rectangle. Copy the object layer only; donor
    # ground includes the torn edge of the original room and must stay there.
    assert not donor['edge_contacts'], donor['edge_contacts']
    path = m.ROOT / m.MAPDIR / REF / 'map.txt'
    lines = path.read_text().splitlines()
    rows = [line.split() for line in lines[1:]]
    changes = []
    for dy in range(height):
        for dx in range(width):
            x, y = tx + dx, ty + dy
            floor = source.cell(0, x, y)
            assert floor[1:] == (0, 0) and floor[0] in (59, 60, 72, 74)
            assert all(source.cell(layer, x, y) == (0, 0, 0) for layer in (1, 2))
            art = source.cell(1, sx + dx, sy + dy)
            assert art[0] and art[1:] == (0, 0)
            # Native props' upper halves use the original upper layer. Their
            # bases are explicitly solid instead of inheriting donor shapes.
            if dy == height - 1:
                rows[y][x] = m.hexcell((floor[0], 255, 0))
                changes.append([0, x, y])
            rows[y][x + source.W] = m.hexcell(art)
            changes.append([1, x, y])
    gallery = {(x, y) for y in range(32, 39) for x in range(8, 20)
               if source.cell(0, x, y)[1] == 0}
    blocked = {(tx + dx, ty + height - 1) for dx in range(width)}
    assert af._connected(gallery - blocked)
    assert {(10, 32), (11, 32), (16, 36), (19, 36)} <= gallery - blocked
    path.write_text(lines[0] + '\n' + '\n'.join(' '.join(row) for row in rows) + '\n')
    print(json.dumps(dict(donor=donor, target=TARGET, changed=changes,
                          gallery_floor_before=len(gallery),
                          gallery_floor_after=len(gallery - blocked)), indent=2))


if __name__ == '__main__':
    apply()
