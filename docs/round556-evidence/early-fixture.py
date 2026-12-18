"""Reproduce the two synthetic early-game parties for R556, never a natural save.
Reuse the native-stat fixture's exact growth model, with the early Imil/Bilibin gear profile.
Usage: run from repository root with BASE (four-member diagnostic cartridge) and output directory.
"""
import json,sys,subprocess
from pathlib import Path
runner=Path('tools/ashfall_devkit/runner');sys.path.insert(0,str(runner))
source=(runner/'endgame_fixture.py').read_text()
old='(30 <= level <= 55 and 1 <= djinn <= 7)'
assert source.count(old)==1
ns={'__name__':'early_fixture'}
exec(compile(source.replace(old,'(11 <= level <= 15 and 1 <= djinn <= 2)'),str(runner/'endgame_fixture.py'),'exec'),ns)
# Ordinary early-shop gear; Mia retains the available witch's wand. These are synthetic inputs.
ns['GEAR']=((2,75,119,145),(2,75,119,145),(55,92,136,166),(57,92,136,166))
ns['SUPPLIES']=((180,4),)
base,out=map(Path,sys.argv[1:]);out.mkdir(parents=True,exist_ok=True)
rom=Path('out/tbs-en/tbs-en.gba').read_bytes();elf='out/tbs-en/tbs-en.elf'
sym={a[2]:int(a[0],16) for l in subprocess.check_output(['nm',elf],text=True).splitlines() if len(a:=l.split())==3}
for level,djinn in ((12,1),(14,2)):
    data,report=ns['generate'](rom,sym,base.read_bytes(),level,djinn,556)
    (out/f'party-{level}.sav').write_bytes(data)
    (out/f'party-{level}.json').write_text(json.dumps(report,indent=2)+'\n')
