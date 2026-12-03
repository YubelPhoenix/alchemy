#!/usr/bin/env python3
"""Context-based crosswalk between two effective en.po catalogues (e.g. official production vs private dev).
usage: crosswalk_catalogues.py OFFICIAL_EN_PO DEV_EN_PO OUT.json
Matches by msgctxt (+ numeric id when a context repeats). Reports same / changed / only-official / only-dev / id-shifted. Static."""
import collections, json, re, sys
from pathlib import Path
def load(p):
    rows=[]
    for m in re.finditer(r'(?:msgctxt "([^"]*)"\n)?msgid "([0-9]{5})"\nmsgstr ((?:"(?:[^"\\]|\\.)*"\n?)+)',Path(p).read_text(encoding='utf-8')):
        rows.append((m.group(1) or '',m.group(2),''.join(re.findall(r'"((?:[^"\\]|\\.)*)"',m.group(3)))))
    return rows
o,d=load(sys.argv[1]),load(sys.argv[2])
key=lambda r:(r[0],r[1])
O={key(r):r[2] for r in o};D={key(r):r[2] for r in d}
oc=collections.Counter(r[0] for r in o);dc=collections.Counter(r[0] for r in d)
same=sum(1 for k in O if k in D and O[k]==D[k]);changed=[k for k in O if k in D and O[k]!=D[k]]
only_o=[k for k in O if k not in D];only_d=[k for k in D if k not in O]
shifted=[c for c in {k[0] for k in only_o} if c and c in {k[0] for k in only_d} and oc[c]==dc[c]==1]
rep=dict(official=len(O),dev=len(D),identical=same,changed=len(changed),only_official=len(only_o),only_dev=len(only_d),
         id_shifted_same_context=len(shifted),changed_examples=[list(k) for k in changed[:10]],only_official_examples=[list(k) for k in only_o[:10]],
         official_ids_contiguous=sorted(int(k[1]) for k in O)==list(range(len(O))))
Path(sys.argv[3]).write_text(json.dumps(rep,indent=1));print(json.dumps({k:v for k,v in rep.items() if 'examples' not in k}))
