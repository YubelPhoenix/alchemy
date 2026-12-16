#!/usr/bin/env python3
"""Pre-merge check for private vs main dark_story TSVs (static). Fails on: ID collisions with different
text/context across files, duplicate IDs inside one tree, bad row shape, and N-ids clashing.
usage: tsv_merge_check.py <main_tools/dark_story> <private_tools/dark_story>"""
import sys,re
from pathlib import Path
def rows(d):
    r={};errs=[]
    for f in sorted(Path(d).glob('*.tsv')):
        for n,l in enumerate(f.read_text(encoding='utf-8').splitlines(),1):
            if not l.strip() or l.startswith('#'):continue
            p=l.split('\t')
            if len(p)!=3 or not re.fullmatch(r'[0-9]{5}|N[0-9]{2,5}',p[0]):errs.append(f'{f.name}:{n}: bad row');continue
            if p[0] in r:errs.append(f'{f.name}:{n}: duplicate id {p[0]} (also {r[p[0]][2]})');continue
            r[p[0]]=(p[1],p[2],f'{f.name}:{n}')
    return r,errs
M,e1=rows(sys.argv[1]);P,e2=rows(sys.argv[2]);bad=[f'main: {e}' for e in e1]+[f'private: {e}' for e in e2]
for k in M.keys()&P.keys():
    if M[k][:2]!=P[k][:2]:bad.append(f'CONFLICT {k}: main {M[k][2]} vs private {P[k][2]} (differ)')
print(f'main {len(M)} ids | private {len(P)} ids | only-main {len(M.keys()-P.keys())} | only-private {len(P.keys()-M.keys())} | conflicts {sum(1 for b in bad if b.startswith("CONFLICT"))}')
print('\n'.join(bad) or 'OK');sys.exit(1 if bad else 0)
