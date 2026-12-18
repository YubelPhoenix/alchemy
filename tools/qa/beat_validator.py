#!/usr/bin/env python3
"""Validate the narrative beat ledger, docs/narrative/beats.json. It checks structure and evidence only; every
creative decision (what a beat says, whether and when anything is revealed) stays with the narrative owner and
the author. It never rewrites text.

    beat_validator.py [--base REV] [--github]

Ledger shape:
  protected    [{"path", "sha256"}]       files of approved dialogue; any change fails until the author approves
                                         it and the hash here is updated in the same change
  concealed    [{"subject", "terms", "reveal_beat": null | beat id, "approved_by": null | "Author"}]
                                         identities and mysteries the ledger must not force into the open
  invariants   [{"id", "text"}]           standing narrative facts reviewers check by hand (for example the
                                         pursuit gap); listed so they cannot silently disappear
  threads      [{"id", "name", "beats": [beat]}]
  beat         {"id", "status": proposed | approved | implemented | verified,
                "route": mandatory | optional | conditional, "condition": text (conditional only),
                "summary", "reveals": [subject], "fires_on": {"scene": file, "flag": "0x..."},
                "messages": [message id], "requires": [beat id], "must_precede": [beat id],
                "evidence": [text], "regressions": [{"date", "commit", "symptom", "evidence"}]}

Rules:
  - ids are unique; requires and must_precede name existing beats and contain no cycle;
  - a mandatory beat never requires an optional or conditional beat: optional discoveries are not knowledge
    every player has; a conditional beat states its condition;
  - implemented and verified beats name messages that exist in games/tbs/text/en.po (and a scene file that
    exists, when given); verified beats carry native evidence;
  - a beat may reveal a concealed subject only when that subject's entry names the beat as reveal_beat with
    approved_by "Author"; a beat whose messages contain a concealed term is flagged the same way;
  - protected files keep their hashes, and the Heart/??? catalogue guard (check_heart_canon.py) passes;
  - against --base: no beat, thread, concealed subject or invariant disappears, regressions are append-only,
    and a beat only moves back from implemented or verified with a new regression.
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LEDGER = 'docs/narrative/beats.json'
PO = ROOT / 'games/tbs/text/en.po'
SCENES = ROOT / 'games/tbs/src/scene'
STATES = ['proposed', 'approved', 'implemented', 'verified']
RETIRED = 'retired'
ROUTES = {'mandatory', 'optional', 'conditional'}


def beats_of(led):
    return {b.get('id'): b for t in led.get('threads', []) for b in t.get('beats', [])}


def po_messages(text):
    out = {}
    for block in re.split(r'\n\s*\n', text):
        m = re.search(r'^msgid "(\d+)"\nmsgstr ((?:"(?:[^"\\]|\\.)*"\n?)+)', block, re.M)
        if m:
            out[int(m[1])] = ''.join(re.findall(r'"((?:[^"\\]|\\.)*)"', m[2])).replace('\\n', ' ')
    return out


def _cycle(beats):
    after = {i: set(b.get('requires', [])) for i, b in beats.items()}
    for i, b in beats.items():
        for j in b.get('must_precede', []):
            after.setdefault(j, set()).add(i)
    seen, stack = set(), set()

    def visit(n):
        if n in stack:
            return n
        if n in seen:
            return None
        seen.add(n)
        stack.add(n)
        for m in after.get(n, ()):
            hit = visit(m)
            if hit:
                return hit
        stack.discard(n)
        return None
    for n in list(after):
        hit = visit(n)
        if hit:
            return hit
    return None


def audit(led, messages=None, root=ROOT):
    errors, ids = [], []
    for t in led.get('threads', []):
        for b in t.get('beats', []):
            ids.append(b.get('id'))
    dup = {i for i in ids if ids.count(i) > 1}
    if dup:
        errors.append(f'duplicate beat ids: {sorted(map(str, dup))}')
    beats = beats_of(led)
    concealed = {c['subject']: c for c in led.get('concealed', [])}
    for i, b in beats.items():
        if b.get('status') not in (*STATES, RETIRED) or b.get('route') not in ROUTES or not str(b.get('summary', '')).strip():
            errors.append(f'{i}: needs status {[*STATES, RETIRED]}, route {sorted(ROUTES)} and a summary')
            continue
        if b['status'] == RETIRED:
            decision = b.get('retirement', {})
            if not isinstance(decision, dict) or not decision.get('reason') or not decision.get('decision'):
                errors.append(f'{i}: retired beat requires a documented decision and reason')
            elif not (root / decision['decision']).is_file():
                errors.append(f'{i}: retirement decision does not exist')
            continue
        if b['route'] == 'conditional' and not str(b.get('condition', '')).strip():
            errors.append(f'{i}: a conditional beat states its condition')
        for key in ('requires', 'must_precede'):
            for j in b.get(key, []):
                if j not in beats:
                    errors.append(f'{i}: {key} names unknown beat {j}')
                elif beats[j]['status'] == RETIRED:
                    errors.append(f'{i}: active beat {key} references retired beat {j}')
        if b['route'] == 'mandatory':
            for j in b.get('requires', []):
                if j in beats and beats[j].get('route') != 'mandatory':
                    errors.append(f'{i}: mandatory beat requires {beats[j].get("route")} beat {j}; '
                                  'optional discoveries are not knowledge every player has')
        for s in b.get('reveals', []):
            c = concealed.get(s)
            if c and not (c.get('reveal_beat') == i and c.get('approved_by') == 'Author'):
                errors.append(f'{i}: reveals concealed subject {s!r} without the author\'s approved reveal_beat')
        if STATES.index(b['status']) >= 2:
            if not b.get('messages') and not b.get('fires_on'):
                errors.append(f'{i}: {b["status"]} beat names no messages or trigger')
            if messages is not None:
                for m in b.get('messages', []):
                    if m not in messages:
                        errors.append(f'{i}: message {m} is not in games/tbs/text/en.po')
            scene = b.get('fires_on', {}).get('scene')
            if scene and not (root / 'games/tbs/src/scene' / scene).exists():
                errors.append(f'{i}: scene {scene} does not exist')
            flag = b.get('fires_on', {}).get('flag')
            if flag is not None and not re.fullmatch(r'0x[0-9a-fA-F]+', str(flag)):
                errors.append(f'{i}: flag {flag!r} must be hexadecimal')
        if b['status'] == 'verified' and not b.get('evidence'):
            errors.append(f'{i}: verified needs native evidence')
        if messages is not None:
            text = ' '.join(messages.get(m, '') for m in b.get('messages', []))
            for s, c in concealed.items():
                if s in b.get('reveals', []):
                    continue
                for term in c.get('terms', []):
                    if re.search(rf'\b{re.escape(term)}\b', text) and not (
                            c.get('reveal_beat') == i and c.get('approved_by') == 'Author'):
                        errors.append(f'{i}: its messages name concealed term {term!r} ({s}); '
                                      'mark the reveal for the author or change the beat')
    hit = _cycle(beats)
    if hit:
        errors.append(f'requires/must_precede order has a cycle through {hit}')
    for c in led.get('concealed', []):
        if c.get('reveal_beat') and c['reveal_beat'] not in beats:
            errors.append(f'concealed {c["subject"]}: reveal_beat {c["reveal_beat"]} does not exist')
    for p in led.get('protected', []):
        f = root / p['path']
        if not f.exists():
            errors.append(f'protected {p["path"]} is missing')
        elif hashlib.sha256(f.read_bytes()).hexdigest() != p['sha256']:
            errors.append(f'protected {p["path"]} changed; author review required')
    return errors


def change_errors(old, new):
    errors = []
    for key, k in (('concealed', 'subject'), ('invariants', 'id'), ('threads', 'id'), ('protected', 'path')):
        gone = {x[k] for x in old.get(key, [])} - {x[k] for x in new.get(key, [])}
        if gone:
            errors.append(f'{key} removed: {sorted(gone)}')
    ob, nb = beats_of(old), beats_of(new)
    for i, b in ob.items():
        if i not in nb:
            errors.append(f'{i}: beat removed')
            continue
        o_reg, n_reg = b.get('regressions', []), nb[i].get('regressions', [])
        if n_reg[:len(o_reg)] != o_reg:
            errors.append(f'{i}: regressions are append-only')
        if nb[i].get('status') == RETIRED:
            if b.get('status') == RETIRED and nb[i].get('retirement') != b.get('retirement'):
                errors.append(f'{i}: retirement decision changed')
            continue
        if b.get('status') == RETIRED:
            errors.append(f'{i}: retired beat cannot silently return to active status')
            continue
        try:
            back = STATES.index(nb[i]['status']) < STATES.index(b['status'])
        except (KeyError, ValueError):
            continue
        if back and STATES.index(b['status']) >= 2 and len(n_reg) <= len(o_reg):
            errors.append(f'{i}: moved from {b["status"]} to {nb[i]["status"]} without a new regression')
    return errors


def heart_guard():
    sys.path.insert(0, str(ROOT / 'tools/dark_story'))
    import check_heart_canon as hc
    expected = json.loads((ROOT / 'tools/dark_story/heart_canon_pass14.json').read_text())['messages']
    return hc.check(PO.read_text(encoding='utf-8'), expected)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--base', default=None, help='git revision to compare against')
    p.add_argument('--github', action='store_true')
    a = p.parse_args(argv)
    led = json.loads((ROOT / LEDGER).read_text())
    errors = audit(led, po_messages(PO.read_text(encoding='utf-8')))
    errors += [f'heart canon: {e}' for e in heart_guard()]
    if a.base:
        r = subprocess.run(['git', 'show', f'{a.base}:{LEDGER}'], cwd=ROOT, capture_output=True, text=True)
        if r.returncode == 0:
            errors += change_errors(json.loads(r.stdout), led)
    n = len(beats_of(led))
    print(f'beat ledger: {len(led.get("threads", []))} threads, {n} beats, {len(led.get("concealed", []))} concealed '
          f'subjects, {len(led.get("protected", []))} protected files; {len(errors)} errors')
    for e in errors:
        print(('::error::' if a.github else 'ERROR: ') + e)
    return 1 if errors else 0


if __name__ == '__main__':
    raise SystemExit(main())
