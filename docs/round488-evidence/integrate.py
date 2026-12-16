import json,pathlib,shutil,re,subprocess
R=pathlib.Path.cwd();O=R.parent/'round488';C=O/'candidate';P=R/'games/tbs/src/map/fab_eldermere'
assert not subprocess.check_output(['git','status','--porcelain']).strip()
for n in ('map.txt','metatiles.tsv','shapes.tsv','tiles_b.png'):shutil.copy2(C/n,P/n)
p=R/'games/tbs/src/scene/northroad_scene_tables.inc';s=p.read_text();old=s
for e in json.loads((C/'report.json').read_text())['entries']:
 i=e['id'];x,z=e['pixel'];h=e['height']
 if i not in (2,3,4):continue
 pattern=rf'(static struct SceneEntrance sNorthroadEldermereEntrances\[\] = \{{.*?\n\{{ {i}, CONDITION_ALWAYS, )\d+, \d+, \d+,'
 s,n=re.subn(pattern,lambda m:m[1]+f'{x}, {h}, {z},',s,count=1,flags=re.S);assert n==1
m=re.search(r'(static struct ActorTemplate sNorthroadEldermereActors\[\] = \{)(.*?)(\n\};)',s,re.S);body=m[2];body=body.replace('PIXELS(536), PIXELS(0), PIXELS(248)','PIXELS(536), PIXELS(0), PIXELS(264)',1).replace('PIXELS(152), PIXELS(0), PIXELS(296)','PIXELS(152), PIXELS(0), PIXELS(248)',1);assert body!=m[2];s=s[:m.start()]+m[1]+body+m[3]+s[m.end():];p.write_text(s)
