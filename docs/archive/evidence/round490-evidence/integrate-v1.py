import pathlib,json,shutil,re,subprocess
R=pathlib.Path.cwd();O=R.parent/'round490';C=O/'candidate';P=R/'games/tbs/src/map/map_editor_veilrestexterior'
assert subprocess.check_output(['git','rev-parse','--short','HEAD']).decode().strip()=='c98064eb17'
assert not subprocess.check_output(['git','status','--porcelain']).strip()
for n in ('map.txt','metatiles.tsv','shapes.tsv'):shutil.copy2(C/n,P/n)
p=R/'games/tbs/src/scene/gaol.c';s=p.read_text();m=re.search(r'(static const struct SceneEntrance veilrestEntrances\[\]=\{)(.*?)(\{SCENE_TABLE_END\}\};)',s,re.S);assert m
body=m[2]
for e in json.loads((C/'report.json').read_text())['entries']:
 i=e['id'];x,z=e['pixel'];h=e['height'];body,n=re.subn(rf'\{{{i},CONDITION_ALWAYS,\d+,\d+,\d+,',f'{{{i},CONDITION_ALWAYS,{x},{h},{z},',body,count=1);assert n==1
s=s[:m.start()]+m[1]+body+m[3]+s[m.end():];a=s.index('static const struct ActorTemplate veilrestActors[]');b=s.index('static const struct ActorTemplate veilrestInfirmaryActors[]',a);body=s[a:b]
assert 'PIXELS(200),0,PIXELS(232)' in body and 'PIXELS(344),0,PIXELS(184)' in body
body=body.replace('PIXELS(200),0,PIXELS(232)','PIXELS(200),PIXELS(32),PIXELS(216)').replace('PIXELS(344),0,PIXELS(184)','PIXELS(344),PIXELS(32),PIXELS(216)')
s=s[:a]+body+s[b:];p.write_text(s)
