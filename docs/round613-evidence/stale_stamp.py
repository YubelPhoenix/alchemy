#!/usr/bin/env python3
"""Synthetic stale-build diagnostic; never modifies player saves."""
import json
import sys
from pathlib import Path
sys.path.insert(0, 'tools/ashfall_devkit/runner')
import save_patch as sp
from ashfall_runner import Run
kit, source, out = map(Path, sys.argv[1:4])
out.mkdir(parents=True, exist_ok=False)
rom = Path('out/tbs-en/tbs-en.gba'); elf = Path('out/tbs-en/tbs-en.elf')
sav = sp.Sav(source.read_bytes()); b = sav.buffer(0)
stamp = sp.rom_build_stamp(rom.read_bytes(), sp.symbol(elf,'Resource_BuildStamp'))
sp.stamp_diagnostic_buffer(b, stamp ^ 1)
sav.store(0,b); fixture = out/'stale-stamp.sav'; fixture.write_bytes(sav.d)
r = Run({'name':'R613 synthetic stale build stamp'},rom,elf,Path('/tmp'),out,fixture,'headless',host=str(kit/'mgba-headless/mgba_host'))
try:
    r.start_session(fixture); r.continue_game(); r.s.run(60)
    result=r.snap([0xea0,0xea1,0xea2,0xea3,0xea4,0xe99,0xb13,0xb14,0xb15]);r.s.shot(out/'continued.png')
    (out/'result.json').write_text(json.dumps(result,indent=2))
    assert (result['scene'],result['entrance'],result['x'],result['z'])==(314,207,7912,3928),result
    assert result['flags']['0xea0']==result['flags']['0xea1']==result['flags']['0xea2']==result['flags']['0xe99']==1,result
    r.rep.update(ok=True,status='passed');r.write_report()
finally: r.s.stop()
