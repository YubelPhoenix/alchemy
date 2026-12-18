import re,sys,json,subprocess,pathlib
sys.path[:0]=['tools','tools/dark_story'];from dark_story_rewrite import decode_msgstr,validate,load_replacements
p=pathlib.Path('games/tbs/text/en.po'); source=p.read_text();van=subprocess.check_output(['git','show','09c1b067e4:games/tbs/text/en.po'],text=True)
def blocks(t):return {int(m[2]):(m[1],b) for b in re.split(r'\n\s*\n',t) if (m:=re.search(r'^msgctxt "([^\n]+)"\nmsgid "(\d{5})"$',b,re.M))}
cur=blocks(source);orig=blocks(van)
# Preserve local illness and loss; restore contrast after concrete resolution.
changes={
  6487:('N1,N2,N9',None),
  6669:('N1,N2,N9',None),
  6671:('N7,N9',None),
  6688:('N1,N8,N9',None),
  3614:('N1,N2,N9',None),
  3639:('N1,N7,N9',None),
  3648:('N1,N2,N9',None),
  3649:('N1,N2,N9',None),
  9142:('N1,N2,N9',None),
  9148:('N1,N2,N9',None),
  12189:('N3,N4,N8',r'Look at these tracks.\nThey lead toward Kalay.\nReveal the upper passage.{end_wait}'),
  12186:('N3,N4,N8',r'We have seen enough.\nWe follow the trail\ntoward Kalay.{end_wait}'),
  12884:('N2,N3,N8',r'Would you follow me\nif I said yes, Isaac?\nEven now?{end_wait}'),
  12885:('N2,N8',r'Not without proof.{end_wait}'),
  12916:('N2,N3,N8',r'Just like him.\nOne word from me, and\noff you go.{end_wait}'),
  12917:('N2,N3,N8',r'Go on, then.\nI hope you can sleep\nwithout knowing.{end_wait}'),
  12184:('N3,N8',r'We should check the far exit\nwith Reveal. We can\nfollow a real trail.{end_wait}'),
  11808:('N2,N3,N8',r'A man offered me a list.\nHe swore my sketch\nmatched a passenger.{page_break}I nearly paid him.\nI will not be fooled again.{end_wait}'),
  11809:('N2,N4,N8',r'Ask the sailor with the\ngreen bandana. Would he\nknow if it is real?{end_wait}'),
  11581:('N2,N3,N8',r'He was so eager to help!\nNow even good news will\nmake you flinch.{end_wait}'),
  12287:('N4,N5,N8',r'One guard to spare.\nThe caravans are north;\nthe outpost is south.{end_wait}'),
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
p.write_text(source);op.write_text(json.dumps(overrides,indent=2,ensure_ascii=False)+'\n');pathlib.Path('docs/round377-evidence/dialogue-diff.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False)+'\n');print('changes',len(rows))
