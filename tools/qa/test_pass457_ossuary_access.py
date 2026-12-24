"""Native terrain-model traversal, not emulator acceptance."""
import json,sys,subprocess
from test_pass457_xian_aftercare import ROOT,entries,validate
sys.path[:0]=[str(ROOT/'tools/qa/collision'),str(ROOT/'tools/qa/map_graphics')]
import core,sim

def test_registered_vanilla_trial_reactions():
    p='games/tbs/text/en.po';old=entries(subprocess.check_output(['git','show','09c1b067e4:'+p],cwd=ROOT,text=True));new=entries((ROOT/p).read_text());ledger=json.loads((ROOT/'docs/ashfall-pass457-vanilla-revisions.json').read_text());rows={r['id']:r for r in ledger['replacements']}
    for i in ('06266','06275'):
        r=rows[i];assert old[i]==(r['context'],r['original']);assert new[i]==(r['context'],r['revised']);validate(i,old[i][1],new[i][1])
