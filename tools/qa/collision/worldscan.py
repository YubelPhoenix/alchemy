"""worldscan - edgescan over every added place in one run; one ranked list. Scenes it cannot scan are listed, never passed.
Usage: worldscan.py [--root R] [--json f] [--only substring]   (STATIC evidence; confirm in the running game)"""
import argparse, glob, json, re, sys, warnings
from collections import Counter
from multiprocessing import Pool
import core, sim, edgescan; sys.path.insert(0, str(core._find_root(None)) + '/tools/qa/map_graphics')
warnings.simplefilter('ignore')
FIRST_ADDED_MAP = 0xba

def tables(root):
    """scene -> (file, array) of its entrance table, matched by the longest scene name inside the array's name"""
    rows = [(n, int(i, 16)) for n, i in re.findall(r'^\s*scene (\w+),.*?(0x[0-9a-fA-F]+)\s*$', open(f'{root}/games/tbs/src/field/scenes.s').read(), re.M)]
    arrays = []
    for f in glob.glob(f'{root}/games/tbs/src/scene/*.c') + glob.glob(f'{root}/games/tbs/src/scene/*.inc') + glob.glob(f'{root}/games/tbs/src/scene/editor_*.h'):
        for a, body in re.findall(r'struct\s+SceneEntrance\s+(\w+)\[\]\s*=\s*\{(.*?)\}\s*;', open(f, errors='replace').read(), re.S): arrays.append((a, body))
    used = {}                                                 # scenes that pick their table in code: if(X_IS(Scene))return table;
    for f in glob.glob(f'{root}/games/tbs/src/scene/*.c') + glob.glob(f'{root}/games/tbs/src/scene/*.inc'):
        for sc, t in re.findall(r'\(\s*(\w+)\s*\)\s*\)?\s*\)?\s*return\s+(\w*[eE]ntrances)\b', open(f, errors='replace').read()): used.setdefault(sc, t)
        for sc, t in re.findall(r'GAOL_SCENE\((\w+), (\w+),', open(f, errors='replace').read()): used.setdefault(sc, t)
        for sc, t in re.findall(r'\w+_IS\((\w+)\)\s*\?\s*(\w*[eE]ntrances)\b', open(f, errors='replace').read()): used.setdefault(sc, t)
    named = {'HarmelChapel': 'sHarmelChapelEntrances', 'GaolIntake': 'intakeEntrances', 'KalaySurveyCavern': 'sSurveyEntrances', 'ForsakenParish': 'parishEntrances', 'ForsakenParishHall': 'parishHallEntrances',
             'EndlessStair': 'sStairEntrances', 'Bleakwatch': 'sBleakEntrances', 'BleakwatchRooms': 'sBleakRoomEntrances', 'Weighhouse': 'sWeighEntrances', 'Mirehaven': 'sMireEntrances', 'MirehavenRooms': 'sMireRoomEntrances', 'SilentThreshold': 'sThreshEntrances',
             'ThresholdStones': 'sThreshStonesEntrances', 'LaidTable': 'sLaidEntrances', 'SaltVein': 'sSaltEntrances', 'DeepBerth': 'sBerthEntrances', 'DeepBerthRooms': 'sRoomEntrances', 'DeepBerthShip': 'sShipEntrances', 'ShoalMarket': 'sShoalEntrances',
             'ShoalMarketRooms': 'sHutEntrances', 'Lockworks': 'sLockEntrances', 'RiftScarTrench': 'sTrenchEntrances', 'LastQuays': 'sQuayEntrances', 'LastQuaysRooms': 'sHouseEntrances',
             'LowerQuays': 'sLowerEntrances', 'LowerQuaysDry': 'sLowerEntrancesDry', 'LowerRooms': 'sLowerRoomEntrances', 'UndertowCisterns': 'sUnderEntrances', 'SealedInfirmary': 'sInfirmEntrances', 'CascadeGrotto': 'sGrottoEntrances', 'RopeBridge': 'sBridgeEntrances', 'Duskwatch': 'sTownEntrances', 'DuskwatchRooms': 'sRoomEntrances', 'VioletForest': 'sForestEntrances', 'Solace': 'sSolaceEntrances', 'SolaceHut': 'sSolaceHutEntrances', 'Canyon': 'sCanyonEntrances', 'Cathedral': 'sNaveEntrances', 'SunRoom': 'sSunEntrances', 'Foundry': 'sFoundryEntrances', 'FoundryHeart': 'sHeartEntrances', 'Cinderpost': 'sCinderEntrances', 'BrokenPillar': 'sPillarEntrances', 'LavaAltar': 'sAltarEntrances', 'WarningGalleries': 'sGalleryEntrances', 'TheSeal': 'sSealEntrances', 'SunSide': 'sSideEntrances', 'CourtDay': 'sCourtEntrances', 'GateDay': 'sGateEntrances', 'ShoreDay': 'sShoreEntrances', 'KalayDay': 'sKalayEntrances', 'HighRoost': 'sRoostEntrances', 'HighRoostHuts': 'sNestEntrances', 'Reedhaven': 'sHavenEntrances', 'ReedhavenHut': 'sHavenHutEntrances'}
    out = {}
    for n, i in rows:
        if i < FIRST_ADDED_MAP: continue
        best = [b for a, b in arrays if re.fullmatch(r'[sg]?_?' + n.lower() + r'_?entrances?', a.lower())] or [b for a, b in arrays if a in (used.get(n), named.get(n))]
        out[n] = (i, best[0] if best else None)
    return out

def one(job):
    root, n, i, body = job
    if body is None: return dict(scene=n, skipped='no entrance table found by name')
    body = re.sub(r'SQUARE\((\d+)\) >> 16', lambda m: str(int(m[1]) * 16 + 8), body)
    pts = [(int(x), int(z)) for x, z in re.findall(r'\{\s*\w+,\s*\w+,\s*(-?\d+),\s*-?\d+,\s*(-?\d+),', body)]
    pts = pts or [(int(x), int(z)) for x, z in re.findall(r'\b[A-Z_]+\(\s*\w+,\s*(-?\d+),\s*(-?\d+),', body)]      # written with a macro: name, x, z
    if not pts: return dict(scene=n, skipped='entrances are not plain numbers')
    try:
        import viewer; m = core.Map(root, viewer.Project(root).rows[i][0]); starts = [(x // 16, z // 16) for x, z in pts]
        ok = [s for s in starts if m.in_bounds(*s)]; r = edgescan.scan(m, ok); seen = edgescan.reach(m, ok)
        bad = [s for s in starts if not m.in_bounds(*s) or m.kind(m.cell(*s)) == 'blocked']
        x1, z1 = m.gx1, m.gz1
        edge = [c for c in seen if (c[0] <= m.gx0 or c[1] <= m.gz0 or c[0] >= x1 - 1 or c[1] >= z1 - 1) and m.kind(m.cell(*c)) != 'event']
        wall = [q for q in r['barrier'] if q['heights'][0] == q['heights'][1]]
        doors = {m.cell(x, z)['behavior'] for x in range(m.gx0, x1) for z in range(m.gz0, z1) if m.kind(m.cell(x, z)) == 'event'}
        got = {m.cell(*c)['behavior'] for c in seen if m.kind(m.cell(*c)) == 'event'}
        return dict(scene=n, map=m.label, reach=len(seen), blocked_entrance=bad, walk_off_edge=sorted(edge), same_level_wall=wall, one_way=r['oneway'],
                    hidden_slope=r['slope'], phantom=[q for q in r['phantom'] if q['open'] >= .9], unreached_events=sorted(doors - got))
    except (Exception, SystemExit) as e: return dict(scene=n, skipped=f'{type(e).__name__}: {str(e)[:120]}')

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--root', default='.'); ap.add_argument('--json'); ap.add_argument('--only', default=''); a = ap.parse_args()
    jobs = [(a.root, n, i, b) for n, (i, b) in tables(a.root).items() if a.only.lower() in n.lower()]
    with Pool(2) as p: res = p.map(one, jobs, 1)
    done = [r for r in res if 'skipped' not in r]; K = ('blocked_entrance', 'walk_off_edge', 'unreached_events', 'same_level_wall', 'hidden_slope', 'phantom', 'one_way')
    W = dict(zip(K, (50, 20, 10, 5, 3, 1, .5))); done.sort(key=lambda r: -sum(W[k] * len(r[k]) for k in K))
    print(f"{'scene':34}{'reach':>6} " + ' '.join(f'{k[:9]:>9}' for k in K))
    for r in done: print(f"{r['scene']:34}{r['reach']:6} " + ' '.join(f'{len(r[k]):9}' for k in K))
    for r in res:
        if 'skipped' in r: print('NOT SCANNED', r['scene'], r['skipped'])
    if a.json: open(a.json, 'w').write(json.dumps(res, indent=1, default=list))
