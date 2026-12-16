"""Round160: preserve original dock scene gates, generate staging with Eventforge."""
from round_anchor import anchored
import json,re,subprocess,sys
from test_pass295_continuity import ROOT
sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/scene'),str(ROOT/'tools/ashfall_devkit/map_factory')]
import eventforge,mapfab
SC='games/tbs/src/scene/kalay_tolbi_docks.c'
BASE='3fa5e33f0c647b1f47be5849d51d568381cea2d4'
START='static void KalayTolbiDocks_AshLandfallDecoy(void) {'
END='// A party that chose Ash Jenna'

def parts(s):
    a=s.index(START);b=s.index(END,a);return s[:a],s[a:b],s[b:]

@anchored("4d6bc16188ad41de0fa872301d85cf5737ca53bd")
def test_original_scope_flags_and_messages():
    old=subprocess.check_output(['git','show',BASE+':'+SC],cwd=ROOT,text=True)
    a,b,c=parts(old);x,y,z=parts((ROOT/SC).read_text());assert (a,c)==(x,z)
    keep=lambda s:re.findall(r'(?:GameFlag_(?:Get|Set|Clear)|Event_SetMessageId|AshWarp_(?:In|Out)|Actor_SetPosition|FieldCamera_FollowActor)\([^;\n]*\)',s)
    assert keep(b)==keep(y)
    assert (ROOT/'games/tbs/text/en.po').read_bytes()==subprocess.check_output(['git','show',BASE+':games/tbs/text/en.po'],cwd=ROOT)
    assert y.index('FieldCamera_WaitForArrival();')<y.index('AshWarp_In(')<y.index('MsgWeyardAshDockBait')
    assert y.index('MsgWeyardAshDockThreat')<y.index('FACING_NORTH')<y.index('AshWarp_Out(')<y.index('FieldCamera_FollowActor(')
    assert 'Event_Start()' not in y and 'Event_End()' not in y
    assert re.findall(r'SPEAKER_PORTRAIT_\w+',b)==re.findall(r'SPEAKER_PORTRAIT_\w+',y)

def test_generated_beats_and_source_camera_clearance():
    ev=json.loads((ROOT/'docs/ash_jenna/landfall-round160-beats.json').read_text())
    walk=eventforge.map_walkable(ev['map']);assert not eventforge.check(ev,walkable=walk)
    _,body,_=parts((ROOT/SC).read_text());body=re.sub(r'SPEAKER_\w+\s*\|\s*','',body)
    # Generated actions are embedded in order around existing warp/voice handling.
    cursor=0
    for line in eventforge.to_c(ev).split('  Event_Start();\n')[1].split('  Event_End();')[0].splitlines():
        match=re.search(r'\s*'.join(re.escape(tok) for tok in line.strip().split()),body[cursor:]);assert match,line;cursor+=match.end()
    s=mapfab.Source.get('map_106');assert mapfab.project().rows[s.row][0]==ev['map']
    assert (s.W*16,s.H*16)==(480,1504)
    x,z=ev['beats'][0]['camera'];assert 120<=x<=s.W*16-120 and 96<=z<=s.H*16-64
    for ax,az in [(360,296),(376,296),(392,296)]:
        assert walk(ax,az)
        sx,sy=ax-(x-120),az-(z-96)
        # A conservative 32px tall sprite at the authored ground anchor fits
        # in the upper 64px of the viewport, above the planned dialogue area.
        assert 16<=sx<=224 and 32<=sy<=64
