"""GPT Pass 222 review cases (run through the CLI; legacy {"flags":[...]} reservations and --reservations are accepted as aliases of the unified registry schema)."""
import json
from test_alloc_manifest import tree, reg
import subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
def run(t, *a):
    if '--registry' not in a and '--reservations' not in a:
        a = ('--registry', reg(), *a)
    return subprocess.run([sys.executable, str(HERE / "alloc_manifest.py"), "check", str(t), *a], capture_output=True, text=True)

def test_duplicate_message_id():
    t=tree('#define FLAG_X 0xa20\n')
    p=t/'games/tbs/text/en.po'
    with p.open('a') as f: f.write('msgctxt "NEW_CONTEXT"\nmsgid "00001"\nmsgstr ""\n')
    assert run(t).returncode==1

def test_overlapping_reservations(tmp_path):
    t=tree('#define FLAG_X 0xa20\n'); p=tmp_path/'r.json'
    p.write_text(json.dumps({'flags':[{'first':'0xa21','last':'0xa22','owner':'GPT','purpose':'one'},{'first':'0xa22','last':'0xa23','owner':'Claude','purpose':'two'}]}))
    assert run(t,'--reservations',str(p)).returncode==1

def test_reservation_overflow(tmp_path):
    t=tree('#define FLAG_X 0xa20\n'); p=tmp_path/'r.json'
    p.write_text(json.dumps({'flags':[{'first':'0x1000','last':'0x1001','owner':'GPT','purpose':'overflow'}]}))
    assert run(t,'--reservations',str(p)).returncode==1

def test_reservation_retired(tmp_path):
    t=tree('#define FLAG_X 0xa20\n'); p=tmp_path/'r.json'
    p.write_text(json.dumps({'flags':[{'first':'0xa03','last':'0xa03','owner':'GPT','purpose':'retired'}]}))
    assert run(t,'--reservations',str(p)).returncode==1

def test_missing_other_tree(tmp_path):
    t=tree('#define FLAG_X 0xa20\n')
    assert run(t,'--others',str(tmp_path/'not-present')).returncode==1

def test_retired_bare_call():
    t=tree('#define FLAG_X 0xa20\n'); (t/'games/tbs/src/example.c').write_text('void f(void) { Flag_Set(0xa03); }\n')
    assert run(t).returncode==1

def test_bare_overflow_call():
    t=tree('#define FLAG_X 0xa20\n'); (t/'games/tbs/src/example.c').write_text('void f(void) { Flag_Set(0x1001); }\n')
    assert run(t).returncode==1

def test_changed_bare_vs_named():
    a=tree('#define FLAG_X 0xa20\n'); b=tree('#define FLAG_Y 0xa21\n'); (a/'games/tbs/src/example.c').write_text('void f(void) { Flag_Set(0xa21); }\n')
    assert run(a,'--others',str(b)).returncode==1
