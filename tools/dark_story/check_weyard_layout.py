#!/usr/bin/env python3
"""Enforce the 27-column / three-row rule on the native Weyard, Alderwatch and Umbral Rift throne dialogue catalogues.
All standard plain paginated prose is checked for short continuation pages.
Nonstandard and special-control messages require separate presentation review.
Fail closed on unknown controls so future runtime substitutions are not ignored.
"""
import re
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dark_story_rewrite import decode_msgstr
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ashfall_devkit" / "quest"))
from dialogue_pagination import END, issues, named_dialogue_issues

CONTEXT = re.compile(r'^msgctxt "(MsgWeyard\w+|MsgAlderwatch\w+|MsgDarkRift(?:Pre|Post)\d+|MsgRift(?:Nexus|Fractured|Archive)\w+)"\nmsgid "(\d+)"', re.M)
ANY_CONTEXT = re.compile(r'^msgctxt "([^"\n]+)"\nmsgid "(\d+)"', re.M)
CONTROL = re.compile(r'\{[^{}]+\}')
KNOWN = re.compile(r'\{(?:end_wait|end_now|end_keep|actor_name:\d+|protagonist_name|argument_actor_name(?::\d+)?|text_effect:\d+|reset_text_style)\}')
NAMES = re.compile(r'\{(?:actor_name:\d+|protagonist_name|argument_actor_name(?::\d+)?)\}')

def audit(catalogue):
    errors=[]; count=0; pages=0; max_width=0
    for entry in re.split(r'\n\s*\n', catalogue):
        any_match=ANY_CONTEXT.search(entry)
        if not any_match: continue
        ctx, msgid=any_match.groups()
        body=decode_msgstr(entry)
        if END.search(body):
            for page_no, kind in issues(body) + named_dialogue_issues(body):
                if kind in ("short_continuation", "short_named_continuation"):
                    errors.append(f"{ctx} ({msgid}) page {page_no}: short continuation page; reflow at a sentence or clause boundary")
        # Nobody's box is more than three lines high (the author, 29 December 2026: "too many words in a textbox that makes it huge").
        if '{end_wait}' in body:
            for pn, page in enumerate(body.split('{page_break}'), 1):
                if page.count(r'\n')>2 and not CONTEXT.search(entry): errors.append(f'{ctx} ({msgid}) page {pn}: {page.count(chr(92)+"n")+1} rows > 3')
        if not CONTEXT.search(entry): continue
        count+=1
        for pn, page in enumerate(body.split('{page_break}'), 1):
            pages+=1
            lines=page.split(r'\n')
            if len(lines)>3: errors.append(f'{ctx} ({msgid}) page {pn}: {len(lines)} rows > 3')
            for ln, line in enumerate(lines,1):
                unknown=[t for t in CONTROL.findall(line) if not KNOWN.fullmatch(t)]
                if unknown: errors.append(f'{ctx} ({msgid}) page {pn} line {ln}: unsupported controls {unknown}')
                # PO escapes for quotes and backslashes are single visible glyphs.
                visible=CONTROL.sub('',NAMES.sub('XXXXXXXX',line)).replace(r'\"','"').replace(r'\\','\\')
                width=len(visible); max_width=max(max_width,width)
                if width>27: errors.append(f'{ctx} ({msgid}) page {pn} line {ln}: {width} columns > 27: {visible}')
    if not count: errors.append('No covered dialogue entries found')
    return count,pages,max_width,errors

def main():
    path=Path(sys.argv[1]) if len(sys.argv)>1 else Path('games/tbs/text/en.po')
    count,pages,width,errors=audit(path.read_text(encoding='utf-8'))
    print(f'Weyard/Rift/Alderwatch layout: {count} messages, {pages} pages, maximum width {width}; {len(errors)} violations')
    for error in errors: print(error,file=sys.stderr)
    return bool(errors)

if __name__=='__main__': sys.exit(main())
