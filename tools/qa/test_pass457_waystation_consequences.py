"""Waystation paths use native art and do not alter collision or event cells."""
from pathlib import Path
import sys, subprocess, json, re
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
sys.path.insert(0,str(ROOT/'tools'))
import mapfab
from dark_story_rewrite import decode_msgstr, validate
BASE='2108e804a7'
def old(p):return subprocess.check_output(['git','show',BASE+':'+p],cwd=ROOT,text=True)
def test_map_only_art_changes():
 p='games/tbs/src/map/map_editor_northroadwaystation/map.txt'; d=mapfab.Source.get('map_editor_northroadwaystation'); assert (d.W,d.H)==(30,26)
 o=mapfab.parse_grid(old(p),d.W,d.H);changed=[]
 for li in range(3):
  for y in range(d.H):
   for x in range(d.W):
    a=o[li][y*d.W+x]; b=d.cell(li,x,y)
    assert a[1:]==b[1:] and a[0]&0xf000==b[0]&0xf000
    if a!=b:changed.append([li,x,y,a[0],b[0]])
 m=json.loads((ROOT/'docs/ashfall-pass457-waystation-polish.json').read_text()); assert changed==m['visual_changes'] and len(changed)>25
 for suffix in ('map.s','metatiles.tsv','shapes.tsv'):
  path=p.rsplit('/',1)[0]+'/'+suffix;assert (ROOT/path).read_text()==old(path)
def test_complete_native_tree_stamps():
 # The December 15 yard has one great pine, kept whole in specs/waystation_pine.json; its groves and ground are checked in
 # tools/ashfall_devkit/map_factory/test_waystation_shelf.py.
 d=mapfab.Source.get('map_editor_northroadwaystation');pine=json.loads((ROOT/'tools/ashfall_devkit/map_factory/specs/waystation_pine.json').read_text())
 for li,x,y,row in pine['cells']:
  if li:assert [bool(e) for e in row]<=[bool(e) for e in d.d['mt'][d.cell(li,8+x,18+y)[0]&4095]]
 assert d.cell(0,9,22)[1]==d.cell(0,10,22)[1]==255
 _,missing,_=mapfab.project().render_detailed(d.row);assert not missing
def test_shadow_cells_not_masked_by_snow_overlay():
 d=mapfab.Source.get('map_editor_northroadwaystation');shadow=set(range(0x105,0x10a))|set(range(0x117,0x11c))|set(range(0x127,0x12c))
 for y in range(d.H):
  for x in range(d.W):
   if d.cell(0,x,y)[0] in shadow:assert d.cell(1,x,y)[0]!=0x1d
def test_reaction_priority():
 s=(ROOT/'games/tbs/src/scene/northroad_winter.inc').read_text()
 a=s.index('9, IF_FLAG_SET(FLAG_WEYARD_NORTHROAD_ROAD_PACKS), MSGNO(MsgWeyardNorthroadSupplyPacksMind)');b=s.index('9, IF_FLAG_SET(FLAG_WEYARD_NORTHROAD_DECIDED), MSGNO(MsgWeyardNorthroadSupplyReserveMind)');c=s.index('9, CONDITION_ALWAYS, MSGNO(MsgNorthroadSupplyKeeperMind)');assert a<b<c
 assert s.index('12, IF_FLAG_SET(FLAG_WEYARD_NORTHROAD_WOOD_DELIVERED), MSGNO(MsgWeyardNorthroadResidentWoodTalk)')<s.index('12, CONDITION_ALWAYS, MSGNO(MsgNorthroadResidentTalk)')
def test_exact_baseline_text_and_manifest():
 def entries(text):return {m.group(2):(m.group(1),decode_msgstr(b)) for b in re.split(r'\n\s*\n',text) if (m:=re.search(r'^msgctxt "([^"\n]+)"\nmsgid "([0-9]{5})"$',b,re.M))}
 baseline=entries(subprocess.check_output(['git','show','09c1b067e4:games/tbs/text/en.po'],cwd=ROOT,text=True));current=entries((ROOT/'games/tbs/text/en.po').read_text());m=json.loads((ROOT/'docs/ashfall-pass457-vanilla-revisions.json').read_text());rows={r['id']:r for r in m['replacements']}
 for k in ('09074','10382','08520'):
  assert baseline[k]==(rows[k]['context'],rows[k]['original']);assert current[k]==(rows[k]['context'],rows[k]['revised'].replace('\n',r'\n'));validate(k,baseline[k][1],current[k][1]);assert current[k]!=baseline[k]
 assert current['10382'][1].endswith('{end_now}') and 'Iodem' in current['10382'][1]
 for k in ('12697','12698','12699'):assert k not in baseline and k in {a['id'] for a in m['additions']}
