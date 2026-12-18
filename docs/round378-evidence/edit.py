import re,sys,json,subprocess,pathlib
sys.path[:0]=['tools','tools/dark_story'];from dark_story_rewrite import decode_msgstr,validate,load_replacements
p=pathlib.Path('games/tbs/text/en.po'); source=p.read_text();van=subprocess.check_output(['git','show','09c1b067e4:games/tbs/text/en.po'],text=True)
def blocks(t):return {int(m[2]):(m[1],b) for b in re.split(r'\n\s*\n',t) if (m:=re.search(r'^msgctxt "([^\n]+)"\nmsgid "(\d{5})"$',b,re.M))}
cur=blocks(source);orig=blocks(van)
# Preserve local illness and loss; restore contrast after concrete resolution.
changes={
  8211:('N1,N2,N9',None),
  8306:('N1,N2,N9',None),
  8508:('N1,N2,N9',None),
  8509:('N1,N2,N9',None),
  8510:('N1,N2,N9',None),
  8515:('N1,N9',None),
  8519:('N1,N2,N9',None),
  8520:('N1,N2,N9',None),
  8522:('N1,N2,N9',None),
  8866:('N1,N2,N9',None),
  9041:('N1,N2,N9',None),
  10673:('N1,N4,N9',None),
  10674:('N1,N2,N9',None),
  10675:('N1,N2,N9',None),
  10677:('N1,N2,N9',None),
  10678:('N2,N7,N9',None),
  8975:('N2,N3,N8',r'Not one. And each voyage\ncost me more than gold.{end_wait}'),
  8979:('N2,N3,N8',r'I thought I had time.\nYou saw how wrong I was.{end_wait}'),
  9040:('N2,N3,N7',r'Had you come a year\nsooner, {actor_name:1},\nI might have sailed too.{end_wait}'),
  12874:('N2,N3,N8',r'Do you know anyone who\nlooks for missing people?{page_break}Tell them I want to go\nhome. Please, no names.\nThe guards might hear.{end_wait}'),
  12876:('N2,N3,N8',r'Thank you. Tell them\nI am still here.{end_wait}'),
  12880:('N2,N3,N8',r'Then no names.\nI can ask around without\nputting her in danger.{end_wait}'),
  12894:('N2,N3,N8',r'Then no names.\nI will start with the\npeople of Lalivero.{end_wait}'),
}
rows=[]; op=pathlib.Path('tools/dark_story/effective_catalogue.json');overrides=json.loads(op.read_text());repls=load_replacements()
for i,(issue,new) in changes.items():
 ctx,b=cur[i];before=decode_msgstr(b)
 if new is None:
  assert orig[i][0]==ctx;new=decode_msgstr(orig[i][1]);kind='vanilla restoration'
 else:kind='editorial revision'
 try:validate(f'{i:05d}',before,new)
 except SystemExit as e: print('SKIP',i,e);continue
 if before==new:continue
 nb=re.sub(r'^msgstr "[^\n]*"(?:\n"[^\n]*")*',lambda m:'msgstr "'+new+'"',b,count=1,flags=re.M)
 assert source.count(b)==1;source=source.replace(b,nb,1)
 key=f'{i:05d}';key=key if key in repls else next((k for k,(c,_) in repls.items() if k.startswith('N') and c==ctx),None)
 if key:
  c,desired=repls[key];assert c==ctx
  if new==desired:overrides['overrides'].pop(key,None)
  else:
   validate(key,desired,new);overrides['overrides'][key]={'context':ctx,'tsv':desired,'effective':new}
 rows.append({'id':i,'context':ctx,'issues':issue,'kind':kind,'before':before,'after':new,'before_block':b,'after_block':nb})
p.write_text(source);op.write_text(json.dumps(overrides,indent=2,ensure_ascii=False)+'\n');pathlib.Path('docs/round378-evidence/dialogue-diff.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False)+'\n');print('changes',len(rows))
