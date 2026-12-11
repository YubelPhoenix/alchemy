"""The effective English catalogue (games/tbs/text/en.po, materialized), the vanilla baseline, and message lookup by
symbol plus cursor offset (a named line followed by unnamed sequential lines)."""
import re
import subprocess
from pathlib import Path

PO = 'games/tbs/text/en.po'
ENTRY = re.compile(r'msgctxt "([^"]+)"\nmsgid "(\d+)"\nmsgstr ((?:"(?:[^"\\]|\\.)*"\n?)+)')


def parse_po(text):
    out = {}
    for ctx, mid, body in ENTRY.findall(text):
        out[ctx] = (int(mid), ''.join(re.findall(r'"((?:[^"\\]|\\.)*)"', body)).replace('\\n', '\n').replace('\\"', '"'))
    return out


def plain(s):
    s = re.sub(r'\{page_break\}', ' / ', s)
    s = s.replace('{possessive_suffix}', "'s")
    s = re.sub(r'\{(actor_name:1|protagonist_name)\}', 'Isaac', s)
    s = re.sub(r'\{actor_name:2\}', 'Garet', s)
    s = re.sub(r'\{actor_name:3\}', 'Ivan', s)
    s = re.sub(r'\{actor_name:4\}', 'Mia', s)
    s = re.sub(r'\{actor_name:5\}', 'Felix', s)
    s = re.sub(r'\{actor_name:6\}', 'Jenna', s)
    s = re.sub(r'\{actor_name:7\}', 'Sheba', s)
    s = re.sub(r'\{[^}]*\}', '', s)
    return re.sub(r'\s+', ' ', s.replace('\n', ' ')).strip()


def git(root, *args):
    r = subprocess.run(['git', '-C', str(root), *args], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else ''


class Catalogue:
    def __init__(self, root, vanilla_rev=None, po_text=None):
        self.root = Path(root)
        self.entries = parse_po(po_text if po_text is not None else (self.root / PO).read_text(errors='replace'))
        self.by_id = {mid: ctx for ctx, (mid, _) in self.entries.items()}
        self.vanilla = parse_po(git(self.root, 'show', f'{vanilla_rev}:{PO}')) if vanilla_rev else {}
        self.vanilla_available = bool(self.vanilla)

    def resolve(self, symbol, offset=0):
        """Context of the line `offset` after `symbol`, or None when it is outside the catalogue."""
        if symbol.startswith('#'):
            return self.by_id.get(int(symbol[1:]) + offset)
        if symbol not in self.entries:
            return None
        return self.by_id.get(self.entries[symbol][0] + offset)

    def text(self, ctx):
        return self.entries[ctx][1] if ctx in self.entries else ''

    def mid(self, ctx):
        return self.entries[ctx][0] if ctx in self.entries else None

    def is_vanilla(self, ctx):
        """True when the line is unchanged from the vanilla baseline."""
        return ctx in self.vanilla and self.vanilla[ctx][1] == self.entries.get(ctx, (0, None))[1]

    def is_new(self, ctx):
        return self.vanilla_available and ctx not in self.vanilla
