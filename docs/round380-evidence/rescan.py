import re, json, subprocess, pathlib, collections,csv,sys
sys.path.insert(0,'tools');from dark_story_rewrite import decode_msgstr
p=pathlib.Path('games/tbs/text/en.po')
def parse(s):return {m[2]:(m[1],decode_msgstr(b)) for b in re.split(r'\n\s*\n',s) if (m:=re.search(r'^msgctxt "([^\n]+)"\nmsgid "(\d{5})"$',b,re.M))}
cur=parse(p.read_text());van=parse(subprocess.check_output(['git','show','09c1b067e4:games/tbs/text/en.po'],text=True));base=parse(subprocess.check_output(['git','show','94823c967f:games/tbs/text/en.po'],text=True))
protected={x['id'] for x in json.load(open('tools/dark_story/heart_canon_pass14.json'))['messages'].values()}
# Dialogue candidates include numeric anonymous rows, NPC speech and Mind Read; remove obvious UI/labels.
def plain(s):return re.sub(r'\s+',' ',re.sub(r'\{[^}]+\}', ' ',s.replace('\\n',' '))).strip()
pat=re.compile(r"\b(?:cannot|can not|(?:do|does|did|is|are|was|were|has|have|had|will|would|shall|should|could|must) not|I (?:am|will|have|would)|(?:you|we|they) (?:are|will|have|would)|(?:he|she|it|that|there|what|who) (?:is|will|has|would)|let us)\b",re.I)
rows=[];counts=collections.Counter();recent=[];allchanges=[]
for i,(ctx,s) in cur.items():
 t=plain(s)
 if not re.search(r'\{(?:end_wait|end_now|page_break|line_break)\}',s) or not re.search(r'\b[a-zA-Z]{2,}\b',t):continue
 # lower ids include UI, battle text, abilities etc; retain scan separately; avoid pretending all text is speech
 scope='dialogue-range' if int(i)>=4800 else 'early/system-range'
 origin='vanilla-identical' if van.get(i)==(ctx,s) else 'modified-or-new'
 remediated=base.get(i)!=(ctx,s)
 counts['all prose entries']+=1;counts[scope]+=1;counts[scope+' '+origin]+=1
 if remediated:allchanges.append(i)
 hits=list(pat.finditer(t))
 if not hits:continue
 row={'id':i,'context':ctx,'scope':scope,'origin':origin,'changed_since_R371':remediated,'heart_canon_protected':i in protected,'matches':'; '.join(m.group() for m in hits),'dialogue':s}
 rows.append(row);counts[scope+' matched']+=1;counts[scope+' matched '+origin]+=1
 if remediated:recent.append(row)
 if i in protected:counts['protected matched']+=1
 if re.search(r'\bcannot\b',t,re.I):counts[scope+' cannot']+=1;counts[scope+' cannot '+origin]+=1
print('catalogue',len(cur),'counts',dict(counts),'allchanges',len(allchanges),'recent matches',len(recent))
for r in recent:print(r['id'],r['context'],r['origin'],r['matches'],r['dialogue'])
print('\nOTHER CANDIDATES:')
for r in rows:
 if r['scope']=='dialogue-range' and r['origin']=='modified-or-new' and 'cannot' in r['matches'].lower() and not r['heart_canon_protected']:print(r['id'],r['context'],r['dialogue'])
with open('/tmp/r380/remaining-scan.csv','w') as f:w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
json.dump({'counts':dict(counts),'catalogue':len(cur),'changed_prose':len(allchanges),'changed_matched':len(recent),'recent':recent},open('/tmp/r380/remaining-summary.json','w'),indent=2)
