#!/usr/bin/env python3
"""Does every place and every battle of ours have its song? Reads the game's own rules.     musiccheck.py [--list]
silent   a place whose rule names an empty row of the song table
borrowed one of our places that no rule names: it keeps whatever played where he came from
empty    a song asked for anywhere in the game whose row in the table is empty
villain  a named enemy who fights to somebody else's song"""
import re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import play; S = play.SRC; G = play.ROOT/'games/tbs'
def table(): return re.findall(r'^\tsong (\w+),', (G/'sound/song_table.s').read_text(), re.M)
def songs(): return {k: int(v, 0) for k, v in re.findall(r'^#define (MUS_\w+) (\d+|0x[0-9a-f]+)', (G/'include/songs.h').read_text(), re.M)}
def whole(q):
    try: return int(q, 0)
    except ValueError: return 0
def rules():
    t = (S/'overworld/scene_rules.s').read_text().split('gScene_MusicRules:')[1].split('gArea_NameRules')[0]; return re.findall(r'^\t(scene|area)_music (\w+), (-?\d+), (-?\w+), (\w+)', t, re.M)
def scenes(): return [(n, whole(a), whole(i)) for n, a, i in re.findall(r'^\s*scene (\w+), *\w+, *(\w+), *\w+, *(\w+)', (S/'field/scenes.s').read_text(), re.M)]
def nereth():
    """scene -> songs, from AshfallWorlds_Music"""
    t = (S/'field/ashfall_worlds.c').read_text().split('int AshfallWorlds_Music(')[1].split('\n}')[0]; order = [n for n, a, i in scenes()]; out = {}
    for cond, what in re.findall(r'if \((.*?)\) return ([^;]+);', t, re.S):
        got = re.findall(r'MUS_\w+', what)
        for a, b in re.findall(r'SCENES\((\w+), (\w+)\)', cond): [out.setdefault(n, []).extend(got) for n in order[order.index(a):order.index(b)+1]]
        for a in re.findall(r'SceneId_(\w+)', cond): out.setdefault(a, []).extend(got)
    return out
def check():
    out = []; T = table(); M = songs(); R = rules(); N = nereth(); num = lambda q: M[q] if q in M else int(q, 0); plays = {}
    for n, area, row in scenes():
        if row < 0xba: continue
        s = [num(q) for q in N.get(n, [])] or [num(c) for k, w, e, f, c in R if (w == n if k == 'scene' else whole(w) == area and whole(w))]
        plays[n] = s
        if not s: out.append(f'borrowed {n}: no rule names it')
        out += [f'silent   {n}: song {q} is an empty row' for q in s if q < len(T) and T[q].startswith('dummy')]
    used = {m for p in S.rglob('*.[ch]') for m in re.findall(r'\bMUS_\w+', p.read_text(errors='replace'))} & set(M); out += [f'empty    {m}: row {M[m]} of the song table is empty' for m in sorted(used) if M[m] < len(T) and T[M[m]].startswith('dummy') and M[m] and m != 'MUS_EMPTY']
    v = (S/'field/ashfall_worlds.c').read_text().split('int AshfallWorlds_VillainMusic')[1].split('\n}')[0]; own = {}
    for line in re.findall(r'((?:\s*case \w+:)+)\s*return (MUS_\w+);', v): [own.setdefault(line[1], []).append(c) for c in re.findall(r'case FORMATION_(\w+)', line[0])]
    for m, c in own.items():
        if len({q.split('_')[0] for q in c}) > 1: out.append(f'villain  {m} is shared by '+', '.join(c))
    return out, plays
if __name__ == '__main__':
    out, plays = check()
    if '--list' in sys.argv: names = {v: k for k, v in songs().items()}; [print(f'{n:32s} '+' or '.join(names.get(q, str(q)) for q in dict.fromkeys(s))) for n, s in plays.items()]
    print('\n'.join(out) or 'every place and every villain has a song'); sys.exit(bool(out))
