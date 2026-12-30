#!/usr/bin/env python3
"""Generate synthetic flash test records outside the checkout; never use a player save."""
import json
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit'))
sys.path.insert(0,str(ROOT))
from test_saveforge import buffer, flash


def main(out):
    out=Path(out).resolve()
    if out.is_relative_to(ROOT): raise ValueError('fixtures must be outside checkout')
    out.mkdir(parents=True,exist_ok=False)
    def dump(name,value):
        p=out/name; p.write_text(json.dumps(value,indent=2)+'\n'); return str(p)
    before=out/'before.sav'; before.write_bytes(flash(buffer(flags=[0xbac])))
    after=out/'after.sav'; after.write_bytes(flash(buffer(flags=[0xbac],time=4444),[(2,0,1,buffer(coins=99)[:0xff0])]))
    broken=out/'broken.sav'; broken.write_bytes(flash(buffer(flags=[],item=1,time=4444)))
    torn=out/'torn.sav'; torn.write_bytes(flash(buffer(flags=[0xbac]),[(2,0,2,buffer(flags=[0xbac],time=4444)[:0xff0])]))
    base=dict(schema=1,name='synthetic Sepulcher persistence',before=str(before),slot=0,contract={'preserve_flags':['FLAG_SEPULCHER_PROOF'],'require_flags':{'FLAG_SEPULCHER_REWARDED':False},'preserve_inventory':True,'preserve_coins':True,'preserve_restart':True})
    stages=[]
    for key,p in [('intact',after),('lost_progress',broken),('torn_write',torn)]:
        manifest=dump(key+'.json',dict(base,after=str(p)))
        stages.append(dict(id=key,depends_on=[],check=dict(kind='save',plan=manifest)))
    stages.extend([dict(id='native',depends_on=[s['id'] for s in stages],gate='native'),dict(id='visual',depends_on=['native'],gate='visual'),dict(id='author',depends_on=['visual'],gate='author')])
    dump('Director-Manifest.json',dict(schema=1,name='Round 288 synthetic persistence controls',stages=stages))

if __name__=='__main__': main(sys.argv[1])
