#!/usr/bin/env python3
"""Build the *shipped* English catalogue (en.po + dark_story TSVs) in a scratch dir and report.
usage: effective_catalogue.py <repo-root> [--baseline base_en.po] [--out DIR] [--names Mia,Kegare,...]
Never modifies the repo. Evidence: static."""
import argparse,collections,difflib,json,re,shutil,subprocess,sys,tempfile
from pathlib import Path
def load(p):
    d={}
    for m in re.finditer(r'(?:msgctxt "([^"]*)"\n)?msgid "([^"]*)"\nmsgstr ((?:"(?:[^"\\]|\\.)*"\n?)+)',Path(p).read_text(encoding='utf-8')):
        d[m.group(2)]=(m.group(1) or '',''.join(re.findall(r'"((?:[^"\\]|\\.)*)"',m.group(3))))
    return d
W=lambda s:re.findall(r"[a-z0-9']+",re.sub(r'\{[^}]*\}|\\n',' ',s).lower())
ap=argparse.ArgumentParser();ap.add_argument('root');ap.add_argument('--baseline');ap.add_argument('--out',default='effective_out')
ap.add_argument('--names',default='Mia,Kegare,Sarah,Ash Jenna,Wraith,Mystery,Umbral,Rift,Aja')
a=ap.parse_args();root=Path(a.root);out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
with tempfile.TemporaryDirectory() as t:
    t=Path(t)
    for rel in('games/tbs/text','tools','games/tbs/src','games/tbs/include'):
        s=root/rel
        if s.exists(): shutil.copytree(s,t/rel,ignore=shutil.ignore_patterns('*.o','*.gba'))
    r=subprocess.run([sys.executable,'tools/dark_story_rewrite.py'],cwd=t,capture_output=True,text=True)
    if r.returncode: sys.exit('REWRITE PIPELINE FAILED (fail closed):\n'+r.stdout+r.stderr)
    shutil.copy(t/'games/tbs/text/en.po',out/'effective_en.po')
E=load(out/'effective_en.po');rep={'messages':len(E),'pipeline':r.stdout.strip()}
if a.baseline:
    B=load(a.baseline);c={}
    for k,(_,s) in E.items():
        if k not in B:c[k]='new'
        elif B[k][1]==s:c[k]='identical'
        elif W(B[k][1])==W(s):c[k]='format_only'
        else:c[k]='minor' if difflib.SequenceMatcher(None,W(B[k][1]),W(s)).ratio()>=.6 else 'substantial'
    rep['classes']=dict(collections.Counter(c.values()));json.dump(c,open(out/'classes.json','w'))
town=[k for k,(x,_) in E.items() if re.match(r'Msg(Tolbi|Bilibin|Vault|Kalay|Lunpa|Lalivero|Babi|Altin|Kolima|Suhalla|Vale|Imil|Fuchin|Xian)',x)]
hits={n:sum(1 for k in town if re.search(r'\b'+re.escape(n.lower())+r'\b',E[k][1].lower())) for n in a.names.split(',')}
rep['town_msgs']=len(town);rep['ashfall_name_mentions_in_town_msgs']=hits
json.dump(rep,open(out/'report.json','w'),indent=1);print(json.dumps(rep,indent=1))
