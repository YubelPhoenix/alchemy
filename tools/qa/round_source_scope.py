"""Historical exact-delta assertions plus current-source preservation checks.

Do not compare a later growing catalogue or entire scene to an old round's
predecessor: prove the historical delta at its committed tip, then check the
relevant live function/branch or message prefix separately.
"""
import json, re, subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]

def at(rev, path):
    return subprocess.check_output(['git', 'show', f'{rev}:{path}'], cwd=ROOT, text=True)

def function(src, name):
    m = re.search(r'^static\s+\w+\s+' + re.escape(name) + r'\([^;\n]*\)\s*\{.*?^}', src, re.M | re.S)
    assert m, name
    return m[0] + '\n'

def live_function(file, name):
    return function((ROOT / 'games/tbs/src/scene' / file).read_text(), name)

def before_round373(current):
    """Reverse only exact receipt blocks; never discard unreviewed drift."""
    receipt = ROOT / 'docs/round373-evidence/dialogue-diff.json'
    for row in json.loads(receipt.read_text()):
        assert current.count(row['after_block']) == 1, row['id']
        current = current.replace(row['after_block'], row['before_block'], 1)
    return current

def before_round372(current):
    """Undo only the eight documented, exact author-directed Heart edits."""
    current = before_round373(current)
    receipt = ROOT / 'docs/round372-evidence/dialogue-diff.json'
    for row in json.loads(receipt.read_text()):
        prefix = f'msgctxt "{row["context"]}"\nmsgid "{row["id"]}"\nmsgstr "'
        after = prefix + row['after'] + '"'
        before = prefix + row['before'] + '"'
        assert current.count(after) == 1, row['id']
        current = current.replace(after, before, 1)
    return current

def catalogue_delta(base, tip, count):
    path = 'games/tbs/text/en.po'
    old, original, current = at(base, path), at(tip, path), before_round372((ROOT / path).read_text())
    assert original.startswith(old)
    historical = original
    # R367 author-directed foreknowledge edits are specific, not a blanket
    # exception for changing earlier dialogue. Require exact old/new records.
    approved = {
        '13567': (r'The tower shines again.\nDid you notice a change\nin your Psynergy?', r'The tower shines again.\nJust as I expected.'),
        '13568': (r'Why ask me? Were you\nat the lighthouse?', r'You expected this?\nWere you at the tower?'),
        '13574': (r'I see you have left\nthe north behind.', r'As expected, you have\nleft the north behind.'),
        '13594': (r'Very well. I shall see\nit for myself in time.', r'As I expected. I shall\nsee it for myself\nin time.'),
    }
    for mid, (before, after) in approved.items():
        old_record = f'msgid "{mid}"\nmsgstr "{before}{{end_wait}}"'
        new_record = f'msgid "{mid}"\nmsgstr "{after}{{end_wait}}"'
        if old_record in original:
            assert current.count(new_record) == 1, mid
            original = original.replace(old_record, new_record)
    assert current.startswith(original)
    lines = re.findall(r'msgstr "([^\n]*)"', historical[len(old):])
    assert len(lines) == count
    for line in lines:
        line = line.removesuffix('{end_wait}').split(r'\n')
        assert len(line) <= 3 and max(map(len, line)) <= 27

def changed_games(base, tip):
    return set(subprocess.check_output(['git','diff','--name-only',base,tip,'--','games'],cwd=ROOT,text=True).splitlines())
