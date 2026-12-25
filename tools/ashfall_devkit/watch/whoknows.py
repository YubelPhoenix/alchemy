#!/usr/bin/env python3
"""Nobody asks who somebody is after having met. (The author, 24 December 2026, of the Venus Lighthouse: "garet asks who she is. this is bad because this late game".)
Every line in the game which asks for a name or a face ("Who are you?", "Who is she?", "Have we met?") must be in whoknows.json: whom it is asked of, and either the flags that mean they have met, each
of which must be tested in the function that says the line, or why they cannot have met. A new line like that is reported until somebody has thought about it.     exit 1 when one is not accounted for"""
import json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; S = ROOT/'games/tbs/src'; LIST = HERE/'whoknows.json'
ASKS = re.compile(r"\b(who are you|who is (she|he|that|this)\b|who's (she|he|that|this)\b|who was (she|he|that)\b|what('s| is) your name|and you are\b|have we met|do i know you|never (seen|met) (you|him|her)|who (the \w+ )?are they|who might you be)", re.I)
def lines():
    for e in re.split(r'\n\n', (ROOT/'games/tbs/text/en.po').read_text()):
        i = re.search(r'msgid "(\d+)"', e)
        if not i: continue
        c = re.search(r'msgctxt "([^"]*)"', e); t = ''.join(re.findall(r'"(.*)"', e.split('msgstr', 1)[-1])).replace('\\n', ' '); yield int(i[1]), c[1] if c else '', re.sub(r'\{[^}]*\}', ' ', t)
def said(name, num):
    """the functions, or tables of lines, that say it"""
    out = []
    for p in [*S.rglob('*.c'), *S.rglob('*.inc')]:
        t = p.read_text(errors='replace')
        for m in re.finditer(rf'\b{name}\b' if name else r'$^', t):
            a = t.rfind('\n}', 0, m.start()); b = t.find('\n}', m.end()); out.append((p.name, t[a+2:b]))
        for m in re.finditer(rf'Event_SetMessageId(?:Far)?\({num}\)', t): a = t.rfind('\n}', 0, m.start()); b = t.find('\n}', m.end()); out.append((p.name, t[a+2:b]))
    return out
def main():
    known = json.loads(LIST.read_text()); bad = []
    for num, name, text in lines():
        if not ASKS.search(text) or num < 10000 and not name.startswith('MsgDark'): continue          # the original's own
        k = known.get(name or str(num))
        if k is None: bad.append(f'{name or num}: "{text.strip()[:70]}" - who is asked, and could they have met before?'); continue
        for f in k.get('met', []):
            where = said(name, num)
            if where and not all(f in body for _, body in where): bad.append(f'{name or num}: said in {where[0][0]} without looking at {f}')
    print('\n'.join(bad) or 'nobody asks after somebody he knows'); return bool(bad)
if __name__ == '__main__': sys.exit(main())
