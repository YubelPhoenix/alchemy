#!/usr/bin/env python3
"""Proposed Sunken Aqueduct floor plans (design brief, not tile geometry). Prints the cell grids per mechanism
state and renders plan pictures. Legend:
  ' ' outside     '#' wall / wall face    'V' cascade mouth (animated, falls into the pool below)
  '~' water (animated, flowing)           '.' walkable stone       '=' bridge or raised walkway
  ',' drained bed (wet stone, walkable)   'D' doorway              'S' sluice wheel   'O' outlet gate
  'N' maintenance inscription             'G' pressure gauge       'R' regulator wheel 'K' keeper's record and supply housing
  'I' inspection grate                    '>' water leaving the map (downstream / outfall)
"""
import sys

def grid(w, h):
    return [['#'] * w for _ in range(h)]

def rect(g, x, y, w, h, c):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            g[yy][xx] = c

def put(g, x, y, c):
    g[y][x] = c

# ---------------- Room 1: Intake Gallery, 32 x 28 (existing scene AqueductGallery; size and entrances kept)
# Entrance 1 (world) cell (15,26) facing north; entrance 2 (from the regulator) cell (15,1) facing south.
def gallery(state):
    """state: 0 initial, 1 west isolated, 2 outlet open, 3 east isolated, 4 inspected (door open)."""
    g = grid(32, 28)
    for x in (4, 10, 20, 26):                      # four northern cascades, two per header pool
        rect(g, x, 1, 2, 2, 'V')
    rect(g, 3, 3, 10, 4, '~')                      # west header pool (always fed, always flowing)
    rect(g, 19, 3, 10, 4, '~')                     # east header pool
    rect(g, 14, 3, 4, 5, '.')                      # landing before the regulator passage
    rect(g, 15, 1, 2, 2, 'D' if state >= 4 else '#')   # passage north, sealed until inspected
    rect(g, 13, 3, 1, 4, '~'); rect(g, 18, 3, 1, 4, '~')   # spillway weirs either side of the landing (view)
    rect(g, 14, 8, 4, 18, '=')                     # raised dry service spine from the entrance to the landing
    rect(g, 15, 26, 2, 2, '.')                     # entrance
    put(g, 14, 24, 'N')                            # maintenance inscription by the entrance
    # West basin: fed by the west inlet under the header; isolating it drains it into the collector.
    rect(g, 3, 8, 10, 10, ',' if state >= 1 else '~')
    put(g, 13, 9, 'S')                             # west inlet sluice wheel, on the spine's west parapet
    if state >= 1:
        rect(g, 13, 13, 1, 2, '.')                 # steps down from the spine into the drained west basin
    # East basin: same, east inlet; it can only drain once the collector can take it (outlet open).
    rect(g, 19, 8, 10, 10, ',' if state >= 3 else '~')
    put(g, 18, 9, 'S')                             # east inlet sluice wheel
    if state >= 3:
        rect(g, 18, 13, 1, 2, '.')                 # steps down into the drained east basin
        put(g, 27, 9, 'I')                         # inspection grate: the culvert to the regulator, now dry
    # Lower collector under the spine bridge: backed up and churning until the outlet opens. Its west end is a
    # raised maintenance ledge, reachable only through the drained west basin, with the outlet wheel on it.
    rect(g, 9, 19, 20, 3, '~' if state < 2 else ',')   # once the outlet is open the collector falls to a runnel
    if state >= 2:
        rect(g, 9, 20, 20, 1, '~'); rect(g, 9, 21, 3, 1, '~')   # the runnel turns into the open outlet
    rect(g, 3, 19, 6, 3, '.')                      # maintenance ledge (seen from the spine before it is reached)
    put(g, 8, 21, 'O')                             # outlet wheel
    rect(g, 14, 19, 4, 3, '=')                     # spine bridge over the collector
    rect(g, 9, 22, 3, 1, '#' if state < 2 else '~')     # outlet sluice in the collector's south wall
    rect(g, 9, 23, 3, 5, ',' if state < 2 else '~')     # downstream channel: dry until restored, then flowing
    put(g, 10, 27, '>')
    if state >= 1:
        rect(g, 5, 18, 3, 1, '.')                  # steps from the drained west basin down to the ledge
    return g

# ---------------- Room 2: Regulator Chamber and lower reservoir (existing scene AqueductRegulator, enlarged)
# Proposed size 32 x 24 (from 24 x 20). Entrance 1 (from the gallery) kept at cell (9,18) facing north.
def regulator(drained):
    g = grid(32, 24)
    rect(g, 2, 3, 12, 16, '.')                     # the chamber: a balcony overlooking the reservoir to the east
    rect(g, 9, 18, 2, 6, '.')                      # entrance corridor from the gallery passage (south)
    put(g, 5, 4, 'G'); put(g, 10, 4, 'R')          # pressure gauge and regulator wheel on the north wall
    rect(g, 14, 3, 1, 16, '#')                     # balustrade: the party looks down, cannot step off
    for x in (18, 25):                             # two cascades into the lower reservoir
        rect(g, x, 1, 2, 2, 'V')
    rect(g, 15, 3, 15, 17, ',' if drained else '~')   # the lower reservoir
    if drained:
        rect(g, 16, 4, 13, 2, '~')                 # the cascades still run: a channel carries them to the outfall
        rect(g, 29, 4, 1, 16, '~')
        put(g, 14, 10, '.'); put(g, 14, 11, '.')   # the balustrade gate and stairs down to the reservoir bed
        rect(g, 21, 20, 4, 3, '.')                 # the previously submerged passage (south wall)
        rect(g, 22, 23, 2, 1, 'D')                 # the arch: exit to the vault scene (proposed third scene)
    rect(g, 29, 20, 1, 4, '~'); put(g, 29, 23, '>')   # outfall leaving the map, always flowing
    return g

# ---------------- Room 3 (proposed): the Submerged Vault, 24 x 20, a new scene reached through the arch.
# 'B' guardian (one encounter, once), 'K' keeper's second record and the supply housing (Ring, Vial).
def vault(cleared):
    g = grid(24, 20)
    rect(g, 10, 17, 4, 3, '.')                     # the arch from the reservoir bed (entrance, south)
    rect(g, 7, 5, 10, 12, '.')                     # the vault floor: the keepers' sealed sluice hall
    for x in (6, 17):                              # two seep channels from the old waterline, still trickling,
        rect(g, x, 2, 1, 3, 'V'); rect(g, x, 5, 1, 12, '~'); put(g, x, 16, '>')   # into floor drains
    rect(g, 7, 9, 10, 4, ',')                      # the drained sump the guardian rises from
    if not cleared:
        put(g, 11, 10, 'B'); put(g, 12, 10, 'B')
    rect(g, 10, 3, 4, 2, '.'); put(g, 11, 3, 'K'); put(g, 12, 3, 'K')   # record and supply housing
    return g


def text(g):
    return '\n'.join(''.join(r) for r in g)

COLOURS = {'B': (200, 60, 200), ' ': (0, 0, 0), '#': (52, 60, 70), 'V': (170, 230, 255), '~': (40, 120, 220), '.': (196, 186, 160),
           '=': (150, 140, 112), ',': (110, 104, 90), 'D': (240, 200, 60), 'S': (230, 90, 60), 'O': (230, 90, 60),
           'N': (250, 250, 250), 'G': (250, 160, 220), 'R': (230, 90, 60), 'K': (240, 200, 60), 'I': (250, 250, 250),
           '>': (120, 200, 255)}

def picture(g, path, label):
    from PIL import Image, ImageDraw
    c = 12
    im = Image.new('RGB', (len(g[0]) * c, len(g) * c + 16), 'white')
    d = ImageDraw.Draw(im)
    d.text((2, 2), label, fill='black')
    for y, row in enumerate(g):
        for x, ch in enumerate(row):
            d.rectangle((x * c, 16 + y * c, x * c + c - 1, 16 + y * c + c - 1), fill=COLOURS[ch])
            if ch in 'SONGRKIDV>B':
                d.text((x * c + 3, 16 + y * c), ch, fill='black')
    im.save(path)
    return im

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else None
    names = ['0 initial', '1 west isolated', '2 outlet open', '3 east isolated', '4 inspected']
    ims = []
    for s, n in enumerate(names):
        g = gallery(s)
        print(f'Gallery state {n}\n{text(g)}\n')
        if out:
            ims.append(picture(g, f'{out}/gallery-{s}.png', f'Gallery: {n}'))
    for dr in (False, True):
        g = regulator(dr)
        print(f'Regulator {"drained" if dr else "before drain"}\n{text(g)}\n')
        if out:
            ims.append(picture(g, f'{out}/regulator-{int(dr)}.png', f'Regulator: {"drained" if dr else "before drain"}'))
    for cl in (False, True):
        g = vault(cl)
        print(f'Vault {"after the guardian" if cl else "on arrival"}\n{text(g)}\n')
        if out:
            ims.append(picture(g, f'{out}/vault-{int(cl)}.png', f'Vault (proposed): {"cleared" if cl else "on arrival"}'))
    if out:
        from PIL import Image
        W = sum(i.width for i in ims[:5]) + 40
        sheet = Image.new('RGB', (W, ims[0].height + max(i.height for i in ims[5:]) + 20), 'white')
        x = 0
        for i in ims[:5]:
            sheet.paste(i, (x, 0)); x += i.width + 10
        x = 0
        for i in ims[5:]:
            sheet.paste(i, (x, ims[0].height + 20)); x += i.width + 10
        sheet.save(f'{out}/plans.png')
