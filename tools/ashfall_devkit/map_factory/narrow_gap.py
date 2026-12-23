"""Rooms narrower than the screen: the camera shows up to two squares left of the room, and there the upper layer, stored right beside the ground
layer, read the ground layer's last columns (wall pieces in the void, seen by the author twice). Leaves two empty columns between the two. Run it
after mapfab.py regenerates such a room; it does nothing to a room that already has its gap."""
from pathlib import Path
import re
MAPS = Path(__file__).resolve().parents[3]/'games/tbs/src/map'; GAP = 2
def narrow():
    for m in sorted(MAPS.glob('fab_*/map.s')):
        s = m.read_text(); h = re.search(r'map_header 0, 0, (\d+), (\d+),', s); l = re.findall(r'map_layer (\d+), (\d+),', s)
        if h and int(h[1]) < 30 and len(l) == 3: yield m, s, int(h[1])//2, int(h[2])//2, int(l[1][0])//2
def fix():
    for m, s, W, H, at in narrow():
        if at != W: continue
        t = m.with_name('map.txt'); rows = t.read_text().rstrip('\n').split('\n'); out = [rows[0]]
        for z, r in enumerate(rows[1:]): c = r.split(); out.append(' '.join(c[:W]+['0:ff:0' if z < H else '0:0:0']*GAP+c[W:]))
        t.write_text('\n'.join(out)+'\n'); m.write_text(s.replace(f'map_layer {W*2}, 0,', f'map_layer {(W+GAP)*2}, 0,', 1)); print(m.parent.name)
if __name__ == '__main__': fix()
