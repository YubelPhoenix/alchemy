#!/usr/bin/env python3
"""The one hut of Reedhaven: a round room woven of sticks, from the huts of the Lost Age's map 106 as High-Roost's are, for those who are too old for a tent.
Door 2, as on reedhaven.py.    reedhaven_room.py [--png OUT.png] [--write]"""
import argparse
import bleakwatch_rooms as R
from high_roost_rooms import N, A, C, D_, E, G, K, dry, hut

ROOMS = {'hut': (hut(2, D_, (7, 25), (7, 24), (8, 20), flip=True), 0, 0)}
if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--png'); ap.add_argument('--write', action='store_true'); ap.add_argument('--all', action='store_true'); args = ap.parse_args()
    if args.all: ROOMS = {str(i): (hut(2, b, (b[0] + 5, b[1] + 9), (b[0] + 5, b[1] + 8), (b[0] + 5, b[1] + 5)), i % 3 * 12, i // 3 * 12) for i, b in enumerate((A, C, D_, E, G, K))}
    p, spots = R.build(N, ROOMS, dry, (36, 24) if args.all else (20, 20)); print(spots)
    if args.png: R.picture(p, args.png)
    if args.write:
        from tla_import import MAPS
        (MAPS / 'fab_reedhaven_hut').mkdir(exist_ok=True)
        print(p.write('fab_reedhaven_hut', 'Field_FabReedhavenHut', 'Our own hut from Lost Age pieces: tools/ashfall_devkit/map_factory/reedhaven_room.py', own_art=True, blend='games/tbs/src/map/fab_veylan_storehouse/blend.script.lz'))
