"""Round162 source-only framing and Eventforge integration; no native visual claim."""
from round_anchor import anchored
import json,re,subprocess,sys
from test_pass295_continuity import ROOT,section
sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/scene'),str(ROOT/'tools/ashfall_devkit/map_factory')]
import eventforge,mapfab
BASE='ffaed7ba788c95bcb4ada7f1bd0d7bb049c0fef8'
SC='games/tbs/src/scene/xian.c'
START='static void Xian_TalkToReliefKegare(void) {'
END='// The witness chooses how the aid is recorded'

def parts(s):
    a=s.index(START);b=s.index(END,a);return s[:a],s[a:b],s[b:]

@anchored("0d8243358305e79e36c8e34031e9a76c88db441d")
def test_scope_and_existing_gates():
    old=subprocess.check_output(['git','show',BASE+':'+SC],cwd=ROOT,text=True)
    a,b,c=parts(old);x,y,z=parts((ROOT/SC).read_text());assert (a,c)==(x,z)
    keep=lambda s:re.findall(r'(?:GameFlag_(?:Get|Set)|Event_SetMessageId|Xian_(?:Stage|Unstage)ReliefMia|Event_(?:Start|End))\([^;\n]*\)',s)
    assert keep(b)==keep(y)
    assert (ROOT/'games/tbs/text/en.po').read_bytes()==subprocess.check_output(['git','show',BASE+':games/tbs/text/en.po'],cwd=ROOT)
    assert y.index('FieldCamera_FollowActor(')<y.index('Xian_UnstageReliefMia(staged)')<y.index('GameFlag_Set(FLAG_WEYARD_KEGARE_XIAN_RELIEF)')
    assert 'Actor_WalkTo' not in y

def test_generated_beats_and_camera_bounds():
    e=json.loads((ROOT/'docs/kegare/xian-round162-beats.json').read_text());w=eventforge.map_walkable(e['map']);assert not eventforge.check(e,walkable=w)
    _,y,_=parts((ROOT/SC).read_text())
    # Preserve the shared dialogue calls with fallback actor-only speaker; generated non-dialogue C must be exact and ordered.
    cursor=0
    for beat in e['beats']:
        lines=eventforge._c_beat(beat,eventforge.vocabulary())
        if 'say' in beat:lines=lines[:1]
        for ln in lines:
            i=y.index(ln,cursor);cursor=i+len(ln)
    p=mapfab.project();assert p.rows[74][0]==e['map']
    x0,z0,x1,z1=mapfab.terrain.bounds(p.load(74));cx,cz=e['beats'][0]['camera'];assert x0+120<=cx<=x1-120 and z0+96<=cz<=z1-64
    for ax,az in [(280,392),(300,416),*((x,z) for x in range(268,293) for z in range(402,415))]:
        sx,sy=ax-(cx-120),az-(cz-96)
        assert 16<=sx<=224 and 32<=sy<=64
    for pt in [(280,392),(300,416),(268,402),(292,414),(264,408)]:assert w(*pt)
