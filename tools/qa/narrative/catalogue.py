"""The effective English catalogue (games/tbs/text/en.po, materialized), the vanilla baseline, and message lookup by
symbol plus cursor offset (a named line followed by unnamed sequential lines)."""
import re
import subprocess
from pathlib import Path

PO = 'games/tbs/text/en.po'
ENTRY = re.compile(r'msgctxt "([^"]+)"\nmsgid "(\d+)"\nmsgstr ((?:"(?:[^"\\]|\\.)*"\n?)+)')


def parse_po(text):
    """Keep every numeric ID, including sequential anonymous ``message`` rows."""
    out = {}
    ids = set()
    for ctx, mid, body in ENTRY.findall(text):
        mid = int(mid)
        key = f'#{mid}' if ctx == 'message' else ctx
        if mid in ids or key in out:
            raise ValueError(f'duplicate message identity: {ctx}/{mid}')
        ids.add(mid)
        out[key] = (mid, ''.join(re.findall(r'"((?:[^"\\]|\\.)*)"', body)).replace('\\n', '\n').replace('\\"', '"'))
    expected = len(re.findall(r'^msgid "\d+"$', text, re.M))
    if len(out) != expected:
        raise ValueError(f'catalogue parse incomplete: {len(out)}/{expected}')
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


def decoded_ability_names(root, cat):
    """Evidence for non-scene, offset-indexed ability-name messages.

    Resolve only explicit bounded decoder expressions and enum constants; do not
    assume all text near a name anchor is reachable. Unknown forms stay in review.
    """
    root = Path(root)
    source = root / 'games/tbs/src/window/window/decode.c'
    header = root / 'games/tbs/include/ability_ids.h'
    if not source.is_file() or not header.is_file():
        return []
    def clean(p):
        return re.sub(r'/\*.*?\*/|//[^\n]*', '', p.read_text(), flags=re.S)
    enum = {}
    for key, value in re.findall(r'\b(ABILITY_\w+)\s*=\s*(0x[0-9a-fA-F]+|[0-9]+|ABILITY_\w+)\s*[,}]', clean(header)):
        if value in enum:
            enum[key] = enum[value]
        elif value[0].isdigit():
            enum[key] = int(value, 0)
    code = clean(source)
    pat = r'if\s*\(\s*argument\s*>=\s*(ABILITY_\w+)\s*&&\s*argument\s*<=\s*(ABILITY_\w+)\s*\)\s*Message_DecodeRaw\s*\(\s*(Msg\w+)\s*\+\s*\(\s*argument\s*-\s*\1\s*\)\s*,'
    result = []
    for low, high, anchor in sorted(set(re.findall(pat, code))):
        if low not in enum or high not in enum or anchor not in cat.entries:
            continue
        size = enum[high] - enum[low] + 1
        if not 1 <= size <= 512:
            continue
        contexts = [cat.resolve(anchor, i) for i in range(size)]
        if any(c is None for c in contexts):
            continue
        result.append(dict(anchor=anchor, minimum=low, maximum=high, ability_range=[enum[low],enum[high]],
                           messages=contexts, source=str(source.relative_to(root)), header=str(header.relative_to(root))))
    return result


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
