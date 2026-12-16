"""Round167: preserve Eventforge choreography; change only seven speaker placements."""
import json,re,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/scene'),str(ROOT/'tools/ashfall_devkit/map_factory')]
import eventforge
from round_anchor import anchored
BASE='2ae10e17f98e94157eff96626586509880e0d611'
SC='games/tbs/src/scene/babi_palace.c'
START='static void BabiPalace_WitnessAjaSupply(void) {'
END='/// Returns the triggers for the scene'
def parts(s):
 a=s.index(START);b=s.index(END,a);return s[:a],s[a:b],s[b:]
@anchored("0e013f294e823cc4cb3df4ea769ad3a9959ddf33")
def test_only_seven_speaker_flags_changed():
 old=subprocess.check_output(['git','show',BASE+':'+SC],cwd=ROOT,text=True)
 a,b,c=parts(old);x,y,z=parts((ROOT/SC).read_text());assert (a,c)==(x,z)
 assert len(re.findall(r'Event_ShowMessageAndWait\([^;]+SPEAKER_WINDOW_ABOVE',y))==7
 assert y.count('SPEAKER_PORTRAIT_LEFT')==3 and y.count('SPEAKER_PORTRAIT_RIGHT')==1
 stripped=re.sub(r' \| SPEAKER_WINDOW_ABOVE(?: \| SPEAKER_PORTRAIT_(?:LEFT|RIGHT))?', '',y)
 stripped=stripped.replace('  // The courtyard lies against the southern camera clamp: place dialogue above the actors.\n','')
 assert stripped==b
 ev=json.loads((ROOT/'docs/aja/palace-round158-beats.json').read_text());assert not eventforge.check(ev,walkable=eventforge.map_walkable(ev['map']))
 generated=eventforge.to_c(ev).split('  Event_Start();\n')[1].split('  Event_End();')[0]
 assert generated in stripped
 assert (ROOT/'games/tbs/text/en.po').read_bytes()==subprocess.check_output(['git','show',BASE+':games/tbs/text/en.po'],cwd=ROOT)
def test_corrected_diagnostic_fixtures():
 p=ROOT/'tools/ashfall_devkit/runner/scenarios'
 a=json.loads((p/'round167-aja-palace-supply.json').read_text());x=json.loads((p/'round167-xian-identity.json').read_text())
 assert a['start']['xz']==[264,408] and a['start']['mode']=='diagnostic' and '0xa1a' in a['start']['clear']
 assert '0x3' in x['start']['flags'] and x['start']['mode']=='diagnostic'
 for s in (a,x):assert any('native_save' in k for k in s['steps']) and any('reload' in k for k in s['steps'])
