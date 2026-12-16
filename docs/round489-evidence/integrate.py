import pathlib,json,shutil,re,subprocess
R=pathlib.Path.cwd();O=R.parent/'round489';C=O/'candidate';P=R/'games/tbs/src/map/map_editor_mournhollow'
assert subprocess.check_output(['git','rev-parse','--short','HEAD']).decode().strip()=='9db1f22163'
assert not subprocess.check_output(['git','status','--porcelain']).strip()
for n in ('map.txt','metatiles.tsv','shapes.tsv','tiles_a.png','tiles_b.png'):shutil.copy2(C/n,P/n)
p=R/'games/tbs/src/scene/gaol.c';s=p.read_text();m=re.search(r'(static const struct SceneEntrance MournhollowEntrances\[\]=\{)(.*?)(\{SCENE_TABLE_END\}\};)',s,re.S);assert m
body=m[2]
for e in json.loads((C/'report.json').read_text())['entries']:
 i=e['id'];x,z=e['pixel'];h=e['height'];body,n=re.subn(rf'\{{{i},CONDITION_ALWAYS,\d+,\d+,\d+,',f'{{{i},CONDITION_ALWAYS,{x},{h},{z},',body,count=1);assert n==1
s=s[:m.start()]+m[1]+body+m[3]+s[m.end():];p.write_text(s)
