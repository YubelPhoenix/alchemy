#!/usr/bin/env python3
"""How hard does each boss hit, at the level players have when they get there? (The author, 24 December 2026, of ???: "she needs a slight damage reduction too"; and before: "yea i dont want this to be easy.")
    balance.py [NAME ...]       a table of every named fight; exit 1 when one is outside the bounds and not in balance_known.json
The numbers come from battleforge.py levels: parties made by rule, plain attacks only, so they compare fights with each other and do not foretell one. LEVEL is when the story brings players there."""
import json, re, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import waived
HERE = Path(__file__).resolve().parent; FORGE = HERE.parent/'battleforge/battleforge.py'; KNOWN = HERE/'balance_known.json'
FIGHTS = [  # name, formation, level. Not here: those who match the party (Nereth's, Jezera, 29 December 2026); this reads enemies.c, which holds only their least
    ('Ash Jenna, Bilibin', 423, 11), ('Aja, Alderwatch', 392, 12), ('Kegare, Mogall Forest', 422, 17), ('Gaol captain', 431, 17), ('Kegare, Altin', 425, 17), ('Aja, Xian', 420, 19), ('Aja, Kalay', 424, 19),
    ('Ash Jenna, Vale (superboss)', 386, 30), ('Heart, Suhalla', 393, 27), ('Kegare, Tolbi', 384, 30), ('Ash Jenna, Suhalla', 387, 30), ('Heart, Gondowan', 426, 30), ('Kegare, Lalivero', 394, 30), ('???, the Lighthouse road', 388, 30),
    ('the Wraith', 390, 30), ('??? in the Rift', 362, 30), ('Observatory guardian', 409, 30), ('Ossuary, waked', 450, 30), ('Corvus', 446, 35), ('Saltmaw', 447, 35), ('Dresk', 451, 35), ("the king's soldiers", 461, 35), ('the lamp moth', 453, 35), ('Lethe alone', 456, 36), ('Nemesis alone', 457, 36), ('Lethe and Nemesis', 458, 36), ('Nemesis and Achlys', 459, 37), ('Vaelen and Achlys', 460, 38), ('the royal sentinel', 429, 35), ('the swordswoman', 438, 35)]
WORST, ROUND, SHORT, LONG = 75, 30, 4, 40       # the hardest blow on one hero (of his HP), what a round costs the party, fewest and most rounds
def estimate(f, level):
    t = subprocess.run([sys.executable, str(FORGE), 'levels', f'f{f}'], capture_output=True, text=True, cwd=HERE.parents[2])
    if t.returncode:
        raise ValueError(f'Battleforge exited {t.returncode}: {t.stderr.strip()[-120:]}')
    rows = [(int(a), float(b), float(c), float(d)) for a, b, c, d in re.findall(r'^\s*(\d+)\s+\d+\s+([\d.]+)\s+([\d.]+)%\s+([\d.]+)%', t.stdout, re.M)]
    if not rows: raise ValueError((t.stderr or t.stdout).strip()[-120:])
    return min(rows, key=lambda r: abs(r[0]-level))
def main(a):
    known = json.loads(KNOWN.read_text()) if KNOWN.is_file() else {}; keep = a == ['--accept']; bad = 0; print(f'{"":28s} level  rounds  a round costs  worst blow')
    failed = False
    for query in ([] if keep else a):
        if not query.strip() or not any(query.lower() in name.lower() for name, _, _ in FIGHTS):
            print(f'Unknown fight: {query!r}')
            return 1
    for name, f, level in FIGHTS:
        if a and not keep and not any(q.lower() in name.lower() for q in a): continue
        try: l, rounds, cost, worst = estimate(f, level)
        except ValueError as e: print(f'{name:28s} could not be worked out: {e}'); failed = True; continue
        say = [t for t, x in (('hits too hard', worst > WORST or cost > ROUND), ('over too soon', rounds < SHORT), ('drags on', rounds > LONG)) if x]; new = [q for q in say if q not in known.get(name, [])]; bad |= bool(new)
        if keep: known[name] = say
        print(f'{name:28s} {l:4d}  {rounds:6.1f}  {cost:12.1f}%  {worst:9.1f}%  '+', '.join(say))
    if failed: return 1
    if keep: waived.save(KNOWN, {k: v for k, v in known.items() if v}); return 0
    return bad
if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
