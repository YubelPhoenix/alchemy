"""Scope and collision proof for the optional courtyard staging change."""
import json,re,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/scene'),str(ROOT/'tools/qa/collision')]
import eventforge,core
BASE='a0858c7eb3'
SC='games/tbs/src/scene/babi_palace.c'

def parts(s):
    a=s.index('static void BabiPalace_WitnessAjaSupply(void) {');b=s.index('/// Returns the triggers for the scene',a)
    return s[:a],s[a:b],s[b:]

def test_scope_and_generated_beats():
    old=subprocess.check_output(['git','show',BASE+':'+SC],cwd=ROOT,text=True)
    a,b,c=parts(old);x,y,z=parts((ROOT/SC).read_text());assert (a,c)==(x,z)
    calls=lambda s:re.findall(r'Event_(?:SetMessageId|ShowMessageAndWait|Start|End)\([^;]*\);|GameFlag_Set\([^;]*\);',s)
    assert calls(b)==calls(y)
    ev=json.loads((ROOT/'docs/aja/palace-round168-beats.json').read_text())
    assert not eventforge.check(ev,walkable=eventforge.map_walkable(ev['map']))
    body=eventforge.to_c(ev).split('  Event_Start();\n')[1].split('  Event_End();')[0]
    actual=re.sub(r' \| SPEAKER_WINDOW_ABOVE(?: \| SPEAKER_PORTRAIT_(?:LEFT|RIGHT))?', '',y)
    actual=re.sub(r'  Actor_SetPosition\([^;]+;\n','',actual)
    assert body in actual
    assert y.count('Actor_SetPosition(')==2
    assert (ROOT/'games/tbs/text/en.po').read_bytes()==subprocess.check_output(['git','show',BASE+':games/tbs/text/en.po'],cwd=ROOT)

def test_flat_stage_and_restore_anchors():
    m=core.Map(str(ROOT),'Field_Map122')
    e=json.loads((ROOT/'docs/aja/palace-round168-beats.json').read_text())
    moves=[b['to'] for b in e['beats'] if 'walk' in b]
    assert moves==[[224,416],[248,416],[272,416],[240,384],[240,408]]
    for x,z in moves:
        c=m.cell(*m.actor_cell(x,z));assert c['behavior']==0 and c['shape_def']==(0,0,0,0)
    assert all(b[0]-a[0]>=24 for a,b in zip(moves[:2],moves[1:3]))
