"""Every item the game can use must have a readable name and description (R664: Mia's duel sword showed as "?")."""
import re
from pathlib import Path
G = Path(__file__).resolve().parents[2]/'games/tbs'
PO = dict((int(k), v) for k, v in re.findall(r'msgid "(\d+)"\nmsgstr ((?:"[^\n]*"\n?)+)', (G/'text/en.po').read_text()))
def text(i): return re.sub(r'\{[^}]*\}', '', ''.join(re.findall(r'"([^\n]*)"', PO[i])))
def test_items_named_in_code_have_names():
    ids = {n: int(v, 16) for n, v in re.findall(r'(ITEM_\w+) = (0x[0-9a-f]+)', (G/'include/item_ids.h').read_text())}
    used = set(re.findall(r'\bITEM_\w+', '\n'.join(p.read_text(errors='ignore') for p in (G/'src').rglob('*') if p.suffix in ('.c', '.inc') and 'debug' not in p.parts)))
    bad = sorted(n for n in used & set(ids) if 0 < ids[n] < 324 and (text(386+ids[n]).strip() in ('', '?', '???') or text(117+ids[n]).strip() in ('', '?', '???')))
    assert 'ITEM_FROST_BLADE' in used and not bad, bad
