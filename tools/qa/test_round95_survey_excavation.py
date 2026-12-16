"""Round95: complete the haulage track without changing the existing puzzle."""
from round_anchor import anchored
from pathlib import Path
import subprocess, sys, json
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab
REL='games/tbs/src/map/map_editor_kalaysurveyexcavationoriginal/map.txt'
BASE='59b336fa39'
def old(rel):return subprocess.check_output(['git','show',BASE+':'+rel],cwd=ROOT)
def test_only_recorded_art_changes():
 s=mapfab.Source.get('map_editor_kalaysurveyexcavationoriginal')
 before=mapfab.viewer.grid(old(REL).decode())[1];expected=list(before)
 manifest=json.loads((ROOT/'docs/dungeon-redevelopment/survey-round95-excavation.json').read_text())
 for x,y,a,b in manifest['changes']:
  i=y*128+x;assert expected[i]==tuple(a);expected[i]=tuple(b)
 assert list(s.d['cells'])==expected
 assert sum(a!=b for a,b in zip(before,expected))==36
 assert all(a[1:]==b[1:] for a,b in zip(before,expected))
def test_haulage_track_continuous_with_native_caps():
 s=mapfab.Source.get('map_editor_kalaysurveyexcavationoriginal')
 for x in range(10,24):
  assert s.cell(0,x,24)==s.cell(0,14,24)
  assert s.cell(1,x,24)[0]==s.cell(1,14,24)[0]
 for x in (9,24):
  assert s.cell(0,x,24)==s.cell(0,9,24)
  assert s.cell(1,x,24)[0]==s.cell(1,9,24)[0]
 assert s.cell(0,25,24)[1]==255
 assert all(s.cell(0,x,24)[1]==0 for x in range(9,25))
@anchored('bb8c7fff62')  # round guard: checked at its own round
def test_quest_and_sprite_metadata_unchanged():
 for rel in ['games/tbs/src/scene/'+f for f in ['survey_cavern.c','survey_winch_event.inc','survey_excavation_scene.inc','survey_port_tables.inc','survey_sanctuary_scene.inc','survey_golem_event.inc']]+['games/tbs/text/en.po']+[f'games/tbs/src/graphics/sprite/{n}.tsv' for n in ('sprites','spriteja','spriteit')]:
  assert (ROOT/rel).read_bytes()==old(rel)
