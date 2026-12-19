"""Source-bound mechanism snapshot for diagnostic Ashcol traversal.

Only the explicitly supported GaolDetention entry restore is modeled.
No arbitrary cell edits, live script emulation or gameplay approval.
"""
import hashlib
import re
from pathlib import Path

PROFILE = 'gaol-detention-entry'
LATCH = 'FLAG_GAOL_DETENTION_LATCH'
RESCUE = 'FLAG_GAOL_DETENTION_RESCUE'
PENDING = 'FLAG_GAOL_DETENTION_BATTLE_PENDING'
# Fail closed if the actual scene entry contract changes.
ENTRY = re.compile(
    r'if\s*\(GAOL_IS\(GaolDetention\)\)\s*\{\s*'
    r'GaolDetention_BattleReturn\(\);\s*'
    r'if\s*\(GameFlag_Get\(' + LATCH + r'\)\)\s*GaolDetention_OpenGate\(\);\s*'
    r'if\s*\(GameFlag_Get\(' + RESCUE + r'\)\)\s*\{\s*'
    r'GaolDetention_OpenRescue\(\);\s*GaolDetention_OpenReturn\(\);\s*'
    r'Actor_SetPosition\(DETENTION_PRISONER,\s*PIXELS\(584\),\s*PIXELS\(152\)\);\s*\}\s*\}'
)
COPY = re.compile(r'MapGrid_CopyMetatileCellsRect\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*\);')


def flag_number(text, name):
    matches = re.findall(r'^#define\s+' + name + r'\s+(0x[0-9a-fA-F]+|\d+)\s*$', text, re.M)
    if len(matches) != 1:
        raise ValueError('cannot read unique flag: ' + name)
    return int(matches[0], 0)


def restore_runs(text, name):
    found = re.findall(r'static\s+void\s+' + name + r'\(void\)\s*\{([^{}]*)\}', text)
    if len(found) != 1:
        raise ValueError('cannot read unique restore function: ' + name)
    runs = [tuple(map(int, r)) for r in COPY.findall(found[0])]
    if not runs or COPY.sub('', found[0]).strip():
        raise ValueError('unsupported restore function body: ' + name)
    return runs


def apply_copy(cells, runs, metatiles, shapes):
    """Apply copy rectangles in native call order, rejecting unrelated edits."""
    if len(cells) != 128 * 128:
        raise ValueError('unexpected map grid dimensions')
    out = list(cells)
    for sx, sy, w, h, dx, dy in runs:
        if not (w > 0 and h > 0 and 0 <= sx <= 128-w and 0 <= dx <= 128-w
                and 0 <= sy <= 128-h and 0 <= dy <= 128-h):
            raise ValueError('entry-state copy leaves map grid')
        if sx < dx+w and dx < sx+w and sy < dy+h and dy < sy+h:
            raise ValueError('overlapping entry-state copy is not modeled')
        donor = [out[(sy+y)*128+sx+x] for y in range(h) for x in range(w)]
        if any((p & 4095) >= metatiles or s >= shapes for p,b,s in donor):
            raise ValueError('invalid donor metatile or shape')
        for y in range(h):
            out[(dy+y)*128+dx:(dy+y)*128+dx+w] = donor[y*w:(y+1)*w]
    return out


def apply(m, plan):
    """Return identity of explicit entry state, and update only in-memory cells."""
    profile = plan.get('entry_state')
    if profile is None:
        return None
    if profile != PROFILE or m.label != 'Field_FabGaolDetention' or plan['start'].get('scene') != 'SceneId_GaolDetention':
        raise ValueError('entry_state profile does not match map and scene')
    paths = ('games/tbs/src/scene/gaol.c', 'games/tbs/src/scene/gaol_detention.inc',
             'games/tbs/include/flags.h')
    blobs = {p: (Path(m.root)/p).read_bytes() for p in paths}
    scene, functions, flags = (blobs[p].decode('utf-8') for p in paths)
    if '#include "gaol_detention.inc"' not in scene or len(ENTRY.findall(scene)) != 1:
        raise ValueError('Gaol detention restore contract changed; review source before modeling')
    ids = {name: flag_number(flags,name) for name in (LATCH, RESCUE, PENDING)}
    if len(set(ids.values())) != 3 or any(not 0 <= n <= 0xfff for n in ids.values()):
        raise ValueError('invalid or overlapping entry-state flag IDs')
    set_flags = {int(str(n),0) for n in plan['start'].get('flags',[])}
    clear_flags = {int(str(n),0) for n in plan['start'].get('clear',[])}
    if set_flags & clear_flags or not set(ids.values()) <= (set_flags | clear_flags):
        raise ValueError('entry_state needs explicit nonconflicting latch/rescue/pending flags')
    if ids[PENDING] not in clear_flags:
        raise ValueError('battle return pending must be cleared: it can change the entry state')
    expected = {hex(n): int(n in set_flags) for n in ids.values()}
    names = []
    if ids[LATCH] in set_flags:
        names.append('GaolDetention_OpenGate')
    if ids[RESCUE] in set_flags:
        names.extend(('GaolDetention_OpenRescue','GaolDetention_OpenReturn'))
    # Parse all supported bodies even in the closed state to detect source drift.
    copies = {name: restore_runs(functions,name) for name in
              ('GaolDetention_OpenGate','GaolDetention_OpenRescue','GaolDetention_OpenReturn')}
    runs = [r for name in names for r in copies[name]]
    cells = apply_copy(m.cells, runs, len(m.d['mt']), len(m.d['shapes']))
    count = sum(a != b for a,b in zip(m.cells,cells))
    m.cells = m.d['cells'] = cells
    return dict(profile=profile, flags=expected, restore_functions=names, copied_rectangles=[list(r) for r in runs],
                changed_cells=count, source_sha256={p: hashlib.sha256(b).hexdigest() for p,b in blobs.items()})


def verify_live(run, state):
    if state is None:
        return True
    flags = state['flags']
    actual = run.snap([int(n,0) for n in flags])
    return (actual['scene'] == run.scene_id('SceneId_GaolDetention')
            and actual['flags'] == flags)
