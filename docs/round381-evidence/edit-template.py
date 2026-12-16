import re,sys,json,subprocess,pathlib,csv
sys.path[:0]=['tools','tools/dark_story'];from dark_story_rewrite import decode_msgstr,validate,load_replacements,CONTROL_RE
p=pathlib.Path('games/tbs/text/en.po'); source=p.read_text()
def blocks(t):return {int(m[2]):(m[1],b) for b in re.split(r'\n\s*\n',t) if (m:=re.search(r'^msgctxt "([^\n]+)"\nmsgid "(\d{5})"$',b,re.M))}
cur=blocks(source)
# Contextual selection, no mass replacement. Explicit wording for each message;
# preserve page boundaries, control codes, facts, names, and intentional emphasis.
changes=json.load(open('/tmp/r381/changes.json'));changes={int(k):v for k,v in changes.items()}
protected={int(x['id']) for x in json.load(open('tools/dark_story/heart_canon_pass14.json'))['messages'].values()}
rows=[]; op=pathlib.Path('tools/dark_story/effective_catalogue.json');overrides=json.loads(op.read_text());repls=load_replacements()
for i,new in changes.items():
 ctx,b=cur[i];before=decode_msgstr(b)
 if i in protected:print('PROTECTED',i);continue
 assert CONTROL_RE.findall(before)==CONTROL_RE.findall(new),(i,CONTROL_RE.findall(before),CONTROL_RE.findall(new))
 try:validate(f'{i:05d}',before,new)
 except SystemExit as e: print('SKIP',i,e);continue
 assert before!=new
 nb=re.sub(r'^msgstr "[^\n]*"(?:\n"[^\n]*")*',lambda m:'msgstr "'+new+'"',b,count=1,flags=re.M)
 assert source.count(b)==1;source=source.replace(b,nb,1)
 key=f'{i:05d}';key=key if key in repls else next((k for k,(c,_) in repls.items() if k.startswith('N') and c==ctx),None)
 if key:
  c,desired=repls[key];assert c==ctx
  if new==desired:overrides['overrides'].pop(key,None)
  else:
   validate(key,desired,new);overrides['overrides'][key]={'context':ctx,'tsv':desired,'effective':new}
 rows.append({'id':i,'context':ctx,'issues':'N2,N3,N8','kind':'spoken cadence','before':before,'after':new,'before_block':b,'after_block':nb})
p.write_text(source);op.write_text(json.dumps(overrides,indent=2,ensure_ascii=False)+'\n');pathlib.Path('docs/round381-evidence/dialogue-diff.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False)+'\n');print('changes',len(rows))
