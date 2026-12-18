import json,sys
from pathlib import Path
from unittest.mock import patch
sys.path[:0]=['tools/ashfall_devkit/runner','tools/qa/collision']
import battle_controller as bc
import tactical_probe as tp
from ashfall_runner import Run
p=Path(sys.argv[1]); sc=json.loads(p.read_text()); out=Path(sys.argv[2]);out.mkdir(exist_ok=False)
seed=Path(sys.argv[3]);(out/'scenario.json').write_text(json.dumps(sc,indent=2)+'\n')
r=Run(sc,'out/tbs-en/tbs-en.gba','out/tbs-en/tbs-en.elf','/tmp',out,seed,'headless',host='/mnt/data/recovery/r463/build-kit/mgba-headless/mgba_host')
with patch.object(bc,'fight',tp.fight): ok=r.go()
print(ok,r.rep.get('error'),r.rep.get('last_completed'),flush=True);raise SystemExit(not ok)
