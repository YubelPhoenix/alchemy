"""Exercise the exact caravan report event, including independent late evidence."""
import re
from test_pass295_continuity import section, run_c

def test_colosso_mind_read_vanilla_revisions():
    import json, subprocess, sys
    from pathlib import Path
    root=Path(__file__).resolve().parents[2]
    sys.path.insert(0,str(root/'tools/dark_story'))
    from verify_effective_catalogue import parse_catalogue
    from dark_story_rewrite import validate, decode_msgstr
    path='games/tbs/text/en.po'
    base=subprocess.check_output(['git','show','09c1b067e4:'+path],cwd=root,text=True)
    old={int(m[2]):(m[1],decode_msgstr(b)) for b in re.split(r'\n\s*\n',base)
         if (m:=re.search(r'^msgctxt "([^"\n]+)"\nmsgid "([0-9]{5})"$',b,re.M))}
    now=parse_catalogue((root/path).read_text())[0]
    rows=json.loads((root/'docs/ashfall-pass457-vanilla-revisions.json').read_text())['replacements']
    rows={int(r['id']):r for r in rows}
    restorations = {r['id']: r for r in json.loads(
        (root/'docs/round378-evidence/dialogue-diff.json').read_text())
        if r['kind'] == 'vanilla restoration'}
    restored_ids = {8508, 8509, 8510, 8519, 8522}
    for i in (8508,8509,8510,8511,8512,8513,8519,8521,8522):
        ctx, original = old[i]
        assert (rows[i]['context'], rows[i]['original']) == (ctx, original)
        if i in restored_ids:
            restoration = restorations[i]
            assert restoration['context'] == ctx
            assert restoration['before'] == rows[i]['revised']
            assert restoration['after'] == original
            assert now[i] == old[i]
        else:
            assert now[i] == (ctx, rows[i]['revised']) and now[i] != old[i]
        validate(str(i), original, now[i][1])
    for scene in ('azart','satrage','navampa'):
        path=f'games/tbs/src/scene/colosseum_{scene}_match.c'
        assert (root/path).read_bytes()==subprocess.check_output(['git','show','6da658c72c:'+path],cwd=root)
