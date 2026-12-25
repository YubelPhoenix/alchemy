#!/usr/bin/env python3
"""What the tools found and we let stand. 169 cut pictures on the Endless Stair were once filed as "known" and nobody was told (24 December 2026). So a
known-list grows only with a reason, written down with its date, and all of it can be read in docs/known-problems.md, worst first.
  TOOL.py --accept --why "a tree trunk: it should stop you"     the only way to add to a list; without --why it is refused
  waived.py            writes docs/known-problems.md            waived.py --check   says which list was changed by hand (prebuild and the tests run it)"""
import datetime, hashlib, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; LOG = HERE/'known_reasons.json'; PAGE = HERE.parents[2]/'docs/known-problems.md'
WHY = None
if '--why' in sys.argv[1:]:
    _i = sys.argv.index('--why'); WHY = ' '.join(sys.argv[_i+1:_i+2]).strip(); del sys.argv[_i:_i+2]
# the player meets the first ones first
LISTS = [('walktest_known.json', 'Ground that looks open and is not, or the other way round'), ('cutpictures_known.json', 'Pieces of scenery that look cut off'), ('sweep_known.json', 'Places walked through: people and doors'),
         ('places_known.json', 'Places on the world map that stand on a road'), ('balance_known.json', 'Fights that are too hard, too long or over too soon'), ('battlepictures_known.json', 'Enemy pictures: cut off or jumping'),
         ('copycats_known.json', 'People who look alike in one room, and rooms that are copies')]
def items(d):
    if isinstance(d, list): return [str(x) for x in d]
    return [f'{k}: {x}' for k, v in d.items() for x in (v if isinstance(v, list) else [f'{v} found' if isinstance(v, int) else v])]
def sha(p): return hashlib.sha1(Path(p).read_bytes()).hexdigest()
def log(): return json.loads(LOG.read_text()) if LOG.is_file() else {}
def save(path, data):
    path = Path(path); was = json.loads(path.read_text()) if path.is_file() else {}; old = set(items(was)); new = [x for x in items(data) if x not in old]
    if isinstance(data, dict): new = [x for x in new if not (isinstance(data.get(x.rsplit(': ', 1)[0]), int) and data[x.rsplit(': ', 1)[0]] <= (was or {}).get(x.rsplit(': ', 1)[0], 0))]   # fewer than before needs no excuse
    if new and len(WHY or '') < 15:
        print(f'REFUSED: {len(new)} new. Say why they may stand: --accept --why "..." (fifteen letters or more). They are:'); print('\n'.join('  '+x for x in new[:40])); sys.exit(2)
    path.write_text(json.dumps(data, indent=1, ensure_ascii=False)); l = log(); e = l.setdefault(path.name, {'accepted': []}); e['sha'] = sha(path)
    if new: e['accepted'].append({'date': datetime.date.today().isoformat(), 'why': WHY, 'items': new})
    LOG.write_text(json.dumps(l, indent=1, ensure_ascii=False)+'\n'); page()
def check():
    l = log(); return [f'{n}: changed without a reason (use its tool\'s --accept --why)' for n, _ in LISTS if (HERE/n).is_file() and l.get(n, {}).get('sha') != sha(HERE/n)]
def page():
    out = ['# Known problems', '', 'Everything the tools found that was let stand, in the order a player would meet it. Written by `tools/ashfall_devkit/watch/waived.py`; do not edit.', '']; l = log()
    for n, title in LISTS:
        if not (HERE/n).is_file(): continue
        d = json.loads((HERE/n).read_text()); why = {x: (a['date'], a['why']) for a in l.get(n, {}).get('accepted', []) for x in a['items']}
        num = sum(v if isinstance(v, int) else len(v) if isinstance(v, list) else 1 for v in d.values()) if isinstance(d, dict) else len(d); bare = sum(x not in why for x in items(d))
        out += [f'## {title}: {num}', '', f'{bare} of {len(items(d))} entries were let stand before 25 December 2026 without a reason, and are still to be looked at.' if bare else 'Each has a reason.', '']
        if isinstance(d, dict):
            for k, v in sorted(d.items(), key=lambda q: -(q[1] if isinstance(q[1], int) else len(q[1]))): out.append(f'- {k.replace("Field_", "")}: '+(str(v) if isinstance(v, int) else f'{len(v)}' if len(v) > 4 else ', '.join(v)))
        else: out += [f'- {x}' for x in d]
        for a in l.get(n, {}).get('accepted', []): out += ['', f'{a["date"]}, {len(a["items"])}: {a["why"]}']
        out.append('')
    PAGE.write_text('\n'.join(out).rstrip()+'\n')
if __name__ == '__main__':
    if '--check' in sys.argv: bad = check(); print('\n'.join(bad)) if bad else None; sys.exit(bool(bad))
    page(); print('wrote', PAGE.name)
