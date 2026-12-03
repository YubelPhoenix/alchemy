#!/usr/bin/env python3
"""Protect Pass 14 Heart/??? and Rift catalogue text and IDs.
One documented layout-only reflow retains the original words. Reference changes
require user approval. This does not check script order or narrative quality.
"""
import json,re,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from dark_story_rewrite import decode_msgstr

def check(text,expected):
    actual={}; errors=[]
    for block in re.split(r'\n\s*\n',text):
        m=re.search(r'^msgctxt "([^"]+)"\nmsgid "(\d+)"',block,re.M)
        if not m or m[1] not in expected: continue
        if m[1] in actual: errors.append(f'{m[1]}: duplicate protected context')
        actual[m[1]]={'id':m[2],'text':decode_msgstr(block)}
    for key,value in expected.items():
        if key not in actual: errors.append(f'{key}: missing protected entry')
        elif actual[key]!=value: errors.append(f'{key}: protected text or ID changed; user review required')
    return errors

def main():
    path=Path(sys.argv[1]) if len(sys.argv)>1 else Path('games/tbs/text/en.po')
    expected=json.loads(Path(__file__).with_name('heart_canon_pass14.json').read_text())['messages']
    if not expected: raise SystemExit('Empty canon reference')
    errors=check(path.read_text(encoding='utf-8'),expected)
    print(f'Heart/??? canon guard: {len(expected)} protected messages, {len(errors)} violations')
    for error in errors: print(error,file=sys.stderr)
    return bool(errors)
if __name__=='__main__': sys.exit(main())
