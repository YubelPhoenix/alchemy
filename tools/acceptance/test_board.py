"""Host test for the acceptance board generator (no game build needed)."""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import board  # noqa: E402

CHECKLIST = """# Test
| # | Assignment | Owner (proposed) | Open items |
|---|---|---|---|
| 1 | alpha | GPT | 3 |
### 1. alpha (Test)
- ✅ [D] Done thing.
- ✅🔁 [N] Claimed thing.
- **Gate:** Raven approves the new scene.
- ⬜ [D] Open diagnostic.
- ⬜ [N] Natural arrival.
- ⬜ [R] Raven approves.
### 2. beta (Accepted)
- ⬜ [R] Raven approves.
"""
TRACKER = {'entries': [
    dict(id='alpha', name='Alpha', group='Mandatory campaign', status='open', known='', next=''),
    dict(id='beta', name='Beta', group='Dungeons', status='accepted', known='', next=''),
    dict(id='gamma', name='Gamma', group='Dungeons', status='open',
         known='Pass1 native diagnostic passed on exact ROM; Pass2 failed retained',
         next='Native readback of the lines; Prior outstanding next step (retained): Native readback of the lines; '
              'Preserve all prior evidence; Natural campaign arrival and exit')]}


def test_board():
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        (d / 'docs/acceptance').mkdir(parents=True)
        (d / 'docs/acceptance/one.md').write_text(CHECKLIST, encoding='utf-8')
        (d / 'docs/ashfall-master-tracker.json').write_text(json.dumps(TRACKER), encoding='utf-8')
        board.main(['--root', str(d), '--out', str(d / 'out')])
        rows = {r['id']: r for r in json.loads((d / 'out/board.json').read_text())}
        a = rows['alpha']
        assert (a['source'], a['owner'], a['done'], a['open'], a['confirm']) == ('agreed', 'GPT', 2, 3, 1)
        assert a['open_by_tag'] == {'D': 1, 'N': 1, 'R': 1} and a['gates'] == ['Raven approves the new scene.']
        assert rows['beta']['open'] == 0 and rows['beta']['waiting'] == 'accepted'
        g = rows['gamma']
        texts = [i['text'] for i in g['items'] if not i['done']]
        assert g['source'] == 'draft'
        assert texts.count('Native readback of the lines') == 1, texts          # retained chain deduplicated
        assert not any(t.startswith('Preserve') for t in texts), texts           # standing instruction dropped
        assert [i['tag'] for i in g['items'] if not i['done']] == ['D', 'N', 'R']
        assert [i['done'] for i in g['items']].count(True) == 1                  # passing clause only, not the failure
        review = (d / 'out/review.md').read_text()
        assert 'Gate:** Raven approves the new scene.' in review and '## Beta' not in review
        natural = (d / 'out/natural.md').read_text()
        assert 'Natural arrival.' in natural and '1 [D] first' in natural


if __name__ == '__main__':
    test_board()
    print('test_board: ok')
