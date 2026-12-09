"""Static source/route checks; not native emulator evidence."""
from pathlib import Path
import sys, json, re, subprocess
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/map_factory'),str(ROOT/'tools/qa/collision'),str(ROOT/'tools')]
import mapfab,core,sim
from dark_story_rewrite import decode_msgstr, validate

def test_expansion_and_access():
 s=mapfab.Source.get('map_editor_mournhollowrecords');assert (s.W,s.H)==(24,14)
 seen,_=sim.reach(core.Map(ROOT,'Field_EditorMournhollowRecords'),[(5,11)])
 assert len(seen)==121
 assert {(11,9),(17,7),(5,12),(6,12),(19,7)}<=seen
 assert all((x,y) in seen for y in range(s.H) for x in range(s.W) if s.cell(0,x,y)[1]==0)
 assert {(x,y):s.cell(0,x,y)[1] for y in range(s.H) for x in range(s.W) if s.cell(0,x,y)[1] not in (0,255)}=={(5,13):1,(6,13):1,(11,8):50,(17,6):51}
 assert not mapfab.project().render(s.row)[1]

def test_inspection_does_not_change_investigation():
 t=(ROOT/'games/tbs/src/scene/gaol.c').read_text();body=t.split('static void MournhollowCopyDesk(void) {',1)[1].split('}',1)[0]
 assert 'FLAG_MOURNHOLLOW_RECONSTRUCTED' in body and 'GameFlag_Set' not in body and 'PartyInventory' not in body
 assert 'EVENT(ReadMournhollowRecords)' in t and 'EXAMINE_TRIGGER(EXAMINE_SILENT),51,CONDITION_ALWAYS,EVENT(MournhollowCopyDesk)' in t
 assert 'Read(FLAG_MOURNHOLLOW_RECORDS_READ,MsgWeyardMournhollowRecords)' in t

def test_message_registration_and_layout():
 t=(ROOT/'games/tbs/text/en.po').read_text();j=json.loads((ROOT/'docs/ashfall-pass457-vanilla-revisions.json').read_text())
 for ctx in ['MsgWeyardMournhollowCopyDesk','MsgWeyardMournhollowCopyDeskAfter']:
  r=next(r for r in j['additions'] if r['context']==ctx); block=re.search(r'msgctxt "'+ctx+r'"\nmsgid "'+r['id']+r'"\n.*?(?=\n\n|\Z)',t,re.S)[0]
  text=decode_msgstr(block);assert text==r['text'].replace('\n',r'\n');validate(r['id'],text,text)
 r=next(r for r in j['replacements'] if r['id']=='05813');old=subprocess.check_output(['git','show','09c1b067e4:games/tbs/text/en.po'],cwd=ROOT,text=True);pat=r'msgctxt "message"\nmsgid "05813"\n.*?(?=\n\n|\Z)';assert decode_msgstr(re.search(pat,old,re.S)[0])==r['original'];assert decode_msgstr(re.search(pat,t,re.S)[0])==r['revised'].replace('\n',r'\n')
 validate('05813',r['original'],r['revised'].replace('\n',r'\n'))
