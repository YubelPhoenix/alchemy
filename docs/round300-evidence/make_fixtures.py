#!/usr/bin/env python3
"""Synthetic migration controls; no real save, no native migration claim."""
import json
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/'tools/ashfall_devkit'), str(ROOT)]
from test_saveforge import migrated_buffer, flash, set_counter

OLD = '2f146f31140e8791623afd4c0117508ec9dc2b3b'
NEW = 'f507768da518a20691df4e79c9b673fb18df5911'


def main(path):
    import subprocess
    out = Path(path).resolve()
    if out.is_relative_to(ROOT): raise ValueError('fixtures must be outside checkout')
    out.mkdir(parents=True, exist_ok=False)
    target = subprocess.check_output(['git','rev-parse',NEW+'^{commit}'],cwd=ROOT,text=True).strip()
    def save(name, b, counters=(1,1)):
        p=out/(name+'.sav'); p.write_bytes(set_counter(set_counter(flash(b),0,counters[0]),1,counters[1])); return str(p)
    def dump(name, v):
        p=out/(name+'.json'); p.write_text(json.dumps(v,indent=2)+'\n'); return str(p)
    before=save('before', migrated_buffer(0x7b04,4,2,9,3))
    after=save('after',migrated_buffer(0x7b05,9,3,9,3),(2,2))
    bad=save('wrong_destination',migrated_buffer(0x7b05,4,2,9,3),(2,2))
    plan=dict(schema=2,name='synthetic cross-source Continue',before=before,slot=0,
              contract={'preserve_flags':['FLAG_SEPULCHER_PROOF'],'preserve_inventory':True,'preserve_coins':True,'preserve_restart':True},
              migration=dict(old_commit=OLD,new_commit=target,target_stamp=0x7b05,save_at_resume=True))
    stages=[]
    for key,p in [('compatible_source',after),('stale_stamp',before),('wrong_destination',bad)]:
        manifest=dump(key,dict(plan,after=p)); stages.append(dict(id=key,depends_on=[],check=dict(kind='save',plan=manifest)))
    stages.extend([dict(id='native',depends_on=[s['id'] for s in stages],gate='native'),dict(id='visual',depends_on=['native'],gate='visual'),dict(id='author',depends_on=['visual'],gate='author')])
    dump('Director-Manifest',dict(schema=1,name='Round 300 source migration controls',stages=stages))

if __name__=='__main__': main(sys.argv[1])
