"""The reused vanilla slots must be reachable in the live reunion, not dead catalogue rows."""
import json,subprocess,re
from test_pass457_xian_aftercare import ROOT,entries,validate

def test_mercury_duty_vanilla_and_live_sequence():
    p='games/tbs/text/en.po';old=entries(subprocess.check_output(['git','show','09c1b067e4:'+p],cwd=ROOT,text=True));new=entries((ROOT/p).read_text());ledger=json.loads((ROOT/'docs/ashfall-pass457-vanilla-revisions.json').read_text());rows={r['id']:r for r in ledger['replacements']}
    for i in ('05657','05659'):
        assert old[i]==(rows[i]['context'],rows[i]['original'])
        assert new[i]==(rows[i]['context'],rows[i]['revised'].replace('\n',r'\n'))
        assert old[i]!=new[i];validate(i,old[i][1],new[i][1])
    s=(ROOT/'games/tbs/src/scene/world_map.c').read_text().split('static void WorldMap_MiaRejoinsParty(void) {')[1].split('static void WorldMap_ShowEndingEvent(void)')[0]
    actual=re.findall(r'Event_SetMessageId\(([^)]+)\);|WorldMap_MiaSay\((ACTOR_\w+), 20\);',s)
    assert [a or b for a,b in actual]==['MsgDarkAerieGaretHurt','ACTOR_GARET','5657','ACTOR_MIA','MsgDarkAerieMiaTookThem','ACTOR_MIA','5659','ACTOR_MIA','MsgDarkAerieIvanTogether','ACTOR_IVAN','ACTOR_MIA','MsgWeyardMercuryReunionGaret','ACTOR_GARET','MsgWeyardMercuryReunionMia','ACTOR_MIA','MsgWeyardMercuryReunionVow','ACTOR_MIA']
    assert s.index('GameFlag_Set(FLAG_SATUROS_BEATEN_AT_MERCURY)')>s.index('Event_SetMessageId(MsgDarkAerieIvanTogether)')
    assert s.index('GameFlag_Set(FLAG_DARK_MIA_REUNITED)')>s.index('WorldMap_Unfreeze()')
    aerie=(ROOT/'games/tbs/src/scene/mercury_lighthouse_aerie.c').read_text()
    assert 'MERCURY_LIGHTHOUSE_AERIE_TO_WORLD_MAP_MIA_MENARDI' in aerie
    assert 'Import_EventSetExitRequest(WORLD_MAP_TO_MIA_REUNITES);' in (ROOT/'games/tbs/src/scene/world_map.c').read_text()
