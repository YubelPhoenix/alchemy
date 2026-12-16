"""Native terrain-model traversal, not emulator acceptance."""
import json,sys,subprocess
from test_pass457_xian_aftercare import ROOT,entries,validate
sys.path[:0]=[str(ROOT/'tools/qa/collision'),str(ROOT/'tools/qa/map_graphics')]
import core,sim

def test_vault_openings_preserve_every_event_and_entrance():
    p='games/tbs/src/map/map_editor_ossuaryvault/map.txt'
    prior=subprocess.check_output(['git','show','b9d0308704:'+p],cwd=ROOT,text=True).splitlines()
    # Verify the historical terrain-only change at its original revision,
    # then verify the same routes remain accessible in the expanded vault.
    current=subprocess.check_output(['git','show','4b73097b48:'+p],cwd=ROOT,text=True).splitlines()
    assert prior[0]==current[0] and len(prior)==len(current)
    cells=lambda lines:[v for l in lines[1:] for v in l.split()]
    a,b=cells(prior),cells(current);assert len(a)==len(b)==16384
    for old,new in zip(a,b):
        if old!=new: assert old.split(':')[1] in ('0','ff') and new.split(':')[1]=='0' and old.split(':')[2]=='0'
    m=core.Map(ROOT,'Field_EditorOssuaryVault');r,_=sim.reach(m,[(6,18)])
    assert len(r)>=190
    # Independent connections between western, central and eastern courts.
    assert {(9,8),(9,9),(9,10),(15,8),(15,9),(15,10),(7,12),(8,13),(19,11)}<=r
    assert all((x,19) in r for x in range(5,9))
    assert sim.reach(m,[(19,11)])[0]==r
    assert all(any((x+dx,y+dy) in r for _,dx,dy in sim.CARD.values()) for x,y in [(12,16),(18,11),(6,9)])
    p='games/tbs/src/scene/gaol.c'
    # Unrelated additions to this shared scene must not invalidate the
    # original battle-return, reward or entrance/exit contracts.
    old=subprocess.check_output(['git','show','b9d0308704:'+p],cwd=ROOT,text=True)
    new=(ROOT/p).read_text()
    for first,last in [('static const struct SceneEntrance ossuaryVaultEntrances[]=', 'static void OssuaryWest(void)'),('static void OssuaryGuardianReturn(void)', 'static void OssuaryRegister(void)'),('static void OssuaryGuardian(void)', '\n}')]:
        assert old.split(first,1)[1].split(last,1)[0]==new.split(first,1)[1].split(last,1)[0]

def test_registered_vanilla_trial_reactions():
    p='games/tbs/text/en.po';old=entries(subprocess.check_output(['git','show','09c1b067e4:'+p],cwd=ROOT,text=True));new=entries((ROOT/p).read_text());ledger=json.loads((ROOT/'docs/ashfall-pass457-vanilla-revisions.json').read_text());rows={r['id']:r for r in ledger['replacements']}
    for i in ('06266','06275'):
        r=rows[i];assert old[i]==(r['context'],r['original']);assert new[i]==(r['context'],r['revised']);validate(i,old[i][1],new[i][1])
