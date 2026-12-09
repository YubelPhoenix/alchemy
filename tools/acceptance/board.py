#!/usr/bin/env python3
"""Acceptance board generator.

Reads the master tracker and the agreed checklist files (docs/acceptance/*.md) and writes:
  board.md     progress for all 62 assignments, owners and what each is waiting on
  review.md    Raven's review queue: every open [R] item and every approval gate
  natural.md   the natural-run plan: open [N] items in campaign order, which one chain closes
  drafts.md    draft checklists for assignments that have none, built from the tracker's free text
  board.json   the same data, machine-readable

Agreed checklists always win. Drafts are suggestions only: a person must review a draft before it becomes a
checklist. Read-only on its inputs; writes only to --out.

    python3 tools/acceptance/board.py --root . --out out/acceptance
"""
import argparse
import json
import re
from collections import Counter, OrderedDict
from pathlib import Path

TAGS = ('S', 'D', 'N', 'R')
# Campaign order for the natural chain (mandatory route; ids as in the tracker).
CAMPAIGN = ['vale', 'sol', 'vault', 'goma', 'bilibin', 'tret', 'mogall', 'mercury', 'fuchin', 'altin',
            'lamakan', 'kalay', 'tolbi', 'altmiller', 'gondowan', 'lalivero', 'babi', 'venus', 'ending']
HEAD = re.compile(r'^###\s+\d+\.\s+([\w-]+)')
ITEM = re.compile(r'^\s*-\s+(✅|⬜)(🔁)?\s*\[([SDNR])\]\s*(.+)$')
GATE = re.compile(r'^\s*-\s+\*\*Gate:\*\*\s*(.+)$')
TABLE = re.compile(r'^\|\s*\d+\s*\|\s*([\w-]+)\s*\|\s*([^|]+?)\s*\|')
RETAINED = re.compile(r'Prior outstanding next step \(retained\):\s*', re.I)
# Standing instructions and progress notes that the tracker mixes into `next`; they are not checklist items.
STANDING = re.compile(r'^(preserve|continue|maintain|rotate|retain|keep|do not|no )\b|'
                      r'\b(now (verified|passed)|already (verified|passed)|per established priorities)\b', re.I)


def clean(s):
    return re.sub(r'\s+', ' ', s.replace('**', '')).strip()


def parse_checklists(folder):
    """{id: {'file', 'owner', 'items': [{done, confirm, tag, text}], 'gates': [text]}} from agreed files."""
    out = OrderedDict()
    for path in sorted(Path(folder).glob('*.md')):
        cur, owners = None, {}
        for line in path.read_text(encoding='utf-8').splitlines():
            m = TABLE.match(line)
            if m and m.group(1) != 'Assignment':
                owners[m.group(1)] = clean(m.group(2))
                continue
            m = HEAD.match(line)
            if m:
                cur = out.setdefault(m.group(1), dict(file=path.name, owner='', items=[], gates=[]))
                continue
            if line.startswith('## '):
                cur = None
                continue
            if cur is None:
                continue
            m = ITEM.match(line)
            if m:
                cur['items'].append(dict(done=m.group(1) == '✅', confirm=bool(m.group(2)), tag=m.group(3),
                                         text=clean(m.group(4))))
                continue
            m = GATE.match(line)
            if m:
                cur['gates'].append(clean(m.group(1)))
        for k, o in owners.items():
            if k in out:
                out[k]['owner'] = o
    return out


def classify(text):
    t = text.lower()
    if re.search(r'\b(author|raven|visual review|approv|sign)', t):
        return 'R'
    if re.search(r'\bnatural|earned|continuous (natural|campaign)|playthrough|campaign route', t):
        return 'N'
    if re.search(r'\bnative|diagnostic|readback|save/continue|in game|actual', t):
        return 'D'
    return 'S'


def split_clauses(text):
    text = RETAINED.sub('; ', text or '')
    parts = re.split(r';\s+|\.\s+(?=[A-Z])', text)
    seen, out = set(), []
    for p in parts:
        p = re.sub(r'^(Round\s*\d+|Pass\s*\d+|Audit follow-up)[^:]{0,24}:\s*', '', clean(p)).rstrip('.')
        if len(p) < 12:
            continue
        key = re.sub(r'[^a-z0-9 ]', '', p.lower())[:70]
        if key in seen:
            continue
        seen.add(key)
        out.append(p)
    return out


def draft(entry):
    """Draft items from the tracker's 'next' (open) and the last evidence in 'known' (done), with duplicates
    and the ever-growing "retained" chains removed."""
    items = [dict(done=False, confirm=False, tag=classify(c), text=c) for c in split_clauses(entry.get('next'))
             if not STANDING.search(c)]
    if not any(i['tag'] == 'R' for i in items):
        items.append(dict(done=False, confirm=False, tag='R', text='Raven approves.'))
    done = []
    for c in split_clauses(entry.get('known')):
        if re.search(r'\bpass(ed|es)\b|verified|accepted', c, re.I) and not re.search(r'\b(fail|open|remain|pending|not )', c, re.I):
            done.append(dict(done=True, confirm=True, tag=classify(c), text=c[:220]))
    return done[-4:] + items[:8]


def build(tracker, checklists):
    rows = []
    for e in tracker['entries']:
        cl = checklists.get(e['id'])
        items = cl['items'] if cl else draft(e)
        open_ = [i for i in items if not i['done']]
        waiting = []
        if any(i['tag'] == 'R' for i in open_) or (cl and cl['gates']):
            waiting.append('Raven')
        if any(i['tag'] in 'DNS' for i in open_):
            waiting.append((cl or {}).get('owner') or 'GPT')
        if e['status'] == 'accepted':
            open_ = []
        rows.append(dict(id=e['id'], name=e['name'], group=e['group'], status=e['status'],
                         source='agreed' if cl else 'draft', file=cl['file'] if cl else None,
                         owner=(cl or {}).get('owner', ''), gates=(cl or {}).get('gates', []),
                         done=len(items) - len(open_), open=len(open_),
                         open_by_tag=dict(Counter(i['tag'] for i in open_)),
                         confirm=sum(i['confirm'] for i in items if i['done']),
                         waiting=('accepted' if e['status'] == 'accepted' else ', '.join(waiting) or 'nothing'),
                         items=items))
    return rows


def tagline(d):
    return ' '.join(f'{d[t]}{t}' for t in TAGS if d.get(t)) or '-'


def write(rows, out):
    out.mkdir(parents=True, exist_ok=True)
    acc = sum(r['status'] == 'accepted' for r in rows)
    agreed = [r for r in rows if r['source'] == 'agreed']
    tot = Counter()
    for r in agreed:
        tot.update(r['open_by_tag'])
    L = ['# Acceptance board', '',
         f'**{acc}/{len(rows)} accepted.** Agreed checklists: {len(agreed)}; drafts: {len(rows) - len(agreed)}. '
         f'Open agreed items: {sum(r["open"] for r in agreed)} ({tagline(tot)}).', '',
         '| # | Assignment | Group | Status | Checklist | Done | Open | Open by tag | Waiting on |',
         '|---|---|---|---|---|---|---|---|---|']
    for n, r in enumerate(rows, 1):
        st = '✅ accepted' if r['status'] == 'accepted' else r['status']
        L.append(f"| {n} | {r['name']} | {r['group']} | {st} | {r['source']} | {r['done']} | {r['open']} | "
                 f"{tagline(r['open_by_tag'])} | {r['waiting']} |")
    L += ['', 'Drafts are generated from tracker text and are not agreed. Counts for drafts are indicative only.']
    (out / 'board.md').write_text('\n'.join(L) + '\n', encoding='utf-8')

    R = ['# Raven review queue', '', 'Every open [R] item and approval gate in the agreed checklists.', '']
    for r in agreed:
        if r['status'] == 'accepted':
            continue
        its = [i for i in r['items'] if not i['done'] and i['tag'] == 'R']
        if not its and not r['gates']:
            continue
        R.append(f"## {r['name']} ({r['id']})")
        R += [f'- [ ] **Gate:** {g}' for g in r['gates']]
        R += [f"- [ ] {i['text']}" for i in its]
        R.append('')
    conf = [(r, i) for r in agreed if r['status'] != 'accepted' for i in r['items'] if i['done'] and i['confirm']]
    if conf:
        R += ['## To confirm on GPT\'s tracker (🔁)', '']
        R += [f"- {r['id']}: {i['text']}" for r, i in conf]
    (out / 'review.md').write_text('\n'.join(R) + '\n', encoding='utf-8')

    by = {r['id']: r for r in rows}
    N = ['# Natural-run plan', '', 'One recorded natural chain in campaign order closes these [N] items '
         '(rule 3: one natural arrival per location). Record a segment only after that location\'s open [D] items '
         'are green, so it is not re-recorded.', '']
    def segment(r):
        ns = [i for i in r['items'] if not i['done'] and i['tag'] == 'N']
        ds = sum(1 for i in r['items'] if not i['done'] and i['tag'] == 'D')
        ready = 'ready' if ds == 0 else f'{ds} [D] first'
        src = '' if r['source'] == 'agreed' else ' (draft)'
        return [f"- **{r['name']}**{src}, {ready}: {i['text']}" for i in ns]
    for k in CAMPAIGN:
        r = by.get(k)
        if r and r['status'] != 'accepted':
            N += segment(r)
    side = [x for r in rows if r['id'] not in CAMPAIGN and r['status'] != 'accepted' for x in segment(r)]
    if side:
        N += ['', '## Off the main road (branch from the nearest chain checkpoint)', ''] + side
    (out / 'natural.md').write_text('\n'.join(N) + '\n', encoding='utf-8')

    D = ['# Draft checklists (generated, not agreed)', '',
         'Built from each tracker entry: open items from `next`, with the "Prior outstanding next step (retained)" '
         'chains and duplicates removed; evidence from the latest passing clauses of `known` (✅🔁, to confirm). '
         'Tags are guessed from keywords. Review, trim to a finite list, then move it into an agreed checklist '
         'file.', '']
    for r in rows:
        if r['source'] != 'draft' or r['status'] == 'accepted':
            continue
        D.append(f"### {r['id']} ({r['name']}, {r['group']})")
        for i in r['items']:
            D.append(f"- {'✅🔁' if i['done'] else '⬜'} [{i['tag']}] {i['text']}")
        D.append('')
    (out / 'drafts.md').write_text('\n'.join(D) + '\n', encoding='utf-8')
    (out / 'board.json').write_text(json.dumps(rows, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--root', default='.')
    ap.add_argument('--tracker', default='docs/ashfall-master-tracker.json')
    ap.add_argument('--checklists', default='docs/acceptance')
    ap.add_argument('--out', default='out/acceptance')
    a = ap.parse_args(argv)
    root = Path(a.root)
    tracker = json.loads((root / a.tracker).read_text(encoding='utf-8'))
    rows = build(tracker, parse_checklists(root / a.checklists))
    write(rows, Path(a.out))
    acc = sum(r['status'] == 'accepted' for r in rows)
    print(f'acceptance board: {len(rows)} assignments, {acc} accepted, '
          f"{sum(r['source'] == 'agreed' for r in rows)} agreed checklists -> {a.out}")


if __name__ == '__main__':
    main()
