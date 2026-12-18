"""Campaign-owned hull entrance policy; source/host checks, not native traversal."""
import subprocess, tempfile
from pathlib import Path
from test_pass295_continuity import ROOT


def test_exact_entrance_policy():
    source=r'''
#include <assert.h>
#include "scene_exits.h"
#include "ashfall_naval_pilot.h"
int main(void){
  for(int e=-1;e<256;e++){
    int acquisition=e==NAVAL_PILOT_ENTRANCE||e==105;
    int owned=acquisition;
#if ASHFALL_NAVAL_CAMPAIGN_DRAFT
    owned=owned||e==1||(e>=3&&e<=32)||(e>=34&&e<=35)||
       (e>=38&&e<=44)||(e>=46&&e<=48)||(e>=50&&e<=61)||
       e==98||(e>=100&&e<=108)||e==109||e==110;
#endif
    /* New optional locations allow already-owned boats, not acquisition. */
    assert((!!NAVAL_PILOT_VALID_ENTRANCE(e))==acquisition);
    assert((!!NAVAL_PILOT_OWNED_ENTRANCE(e))==owned);
  }
  return 0;
}
'''
    with tempfile.TemporaryDirectory() as d:
        src=Path(d)/'policy.c';exe=Path(d)/'policy';src.write_text(source)
        for profile in (0,1):
            subprocess.run(['cc','-std=c99','-Wall','-Werror','-I',str(ROOT/'games/tbs/include'),f'-DASHFALL_NAVAL_CAMPAIGN_DRAFT={profile}',str(src),'-o',str(exe)],check=True)
            subprocess.run([str(exe)],check=True)


def test_new_optional_location_returns_are_ordinary():
    world=(ROOT/'games/tbs/src/scene/world_map.c').read_text()
    templates=world.split('const struct ActorTemplate *WorldMap_GetActorTemplates(void) {',1)[1].split('\n}',1)[0]
    for entrance in ('WORLD_MAP_FROM_MOONLIGHT_VILLAGE','WORLD_MAP_FROM_OBSERVATORY'):
        assert '{'+entrance+', CONDITION_ALWAYS,' in world
        assert 'case '+entrance+':' not in templates
    assert 'GameFlag_Set(FLAG_WORLD_MAP_ORDINARY_ACTORS);' in templates
    assert 'return gWorldMapActorTemplates;' in templates


def test_ownership_precedes_expansion_and_preserves_acquisition():
    p=(ROOT/'games/tbs/src/field/field/naval_pilot.inc').read_text()
    entry=p.split('if (!GameFlag_GetFar(FLAG_ASHFALL_NAVAL_TRIAL)',1)[1]
    unowned,owned=entry.split('  if (!NAVAL_PILOT_OWNED_ENTRANCE(gSaveBlock.entrance)) return 0;',1)
    assert unowned.index('if (!GameFlag_GetFar(FLAG_ASHFALL_NAVAL_OWNED))')<unowned.index('if (!NAVAL_PILOT_VALID_ENTRANCE(gSaveBlock.entrance)) return 0;')<unowned.index('GameFlag_ClearFar(FLAG_ASHFALL_NAVAL_EAST_DOCK)')
    assert 'GameFlag_SetFar(FLAG_ASHFALL_NAVAL_OWNED)' in unowned
    assert 'GameFlag_SetFar(FLAG_ASHFALL_NAVAL_OWNED)' not in owned
    assert 'if (!NAVAL_PILOT_OWNED_ENTRANCE(gSaveBlock.entrance) ||' in owned
    assert 'NavalPilot_Clear(NAVAL_PILOT_WATER_X * Q16_ONE,' in owned
    manager=(ROOT/'games/tbs/src/overworld/overworld/scene_manager.c').read_text()
    assert 'NAVAL_PILOT_OWNED_ENTRANCE(gSaveBlock.entrance)' in manager
    assert 'GameFlag_GetFar(FLAG_ASHFALL_NAVAL_OWNED)' in manager
    scene=(ROOT/'games/tbs/src/scene/world_map.c').read_text().split('static void WorldMap_EnterPortVeylan(void) {',1)[1].split('\n}',1)[0]
    for gate in ('FLAG_WORLD_MAP_ORDINARY_ACTORS','NAVAL_PILOT_OWNED_ENTRANCE','FLAG_ASHFALL_NAVAL_TRIAL','FLAG_ASHFALL_NAVAL_OWNED','FLAG_ASHFALL_NAVAL_EAST_DOCK'):
        assert gate in scene


def test_no_geography_or_ending_changes():
    for path in ('games/tbs/src/scene/lemurian_ship.c','games/tbs/src/scene/lalivero.c','games/tbs/src/field/naval_sailing_mask.inc','games/tbs/src/field/naval_eastern.c','games/tbs/include/save_block.h'):
        assert (ROOT/path).read_bytes()==subprocess.check_output(['git','show','40d7099502:'+path],cwd=ROOT)


def test_spring_replacements_preserve_vanilla_controls():
    import json
    from test_pass457_xian_aftercare import entries, validate
    path='games/tbs/text/en.po'
    old=entries(subprocess.check_output(['git','show','09c1b067e4:'+path],cwd=ROOT,text=True))
    new=entries((ROOT/path).read_text())
    ledger=json.loads((ROOT/'docs/ashfall-pass457-vanilla-revisions.json').read_text())
    rows={r['id']:r for r in ledger['replacements']}
    for i in ('03662','03663','03664'):
        row=rows[i]
        assert old[i]==(row['context'],row['original'])
        assert new[i]==(row['context'],row['revised'].replace('\n',r'\n'))
        assert old[i]!=new[i]
        validate(i,old[i][1],new[i][1])
