import json,sys,subprocess
from pathlib import Path
runner=Path('tools/ashfall_devkit/runner');sys.path.insert(0,str(runner))
import save_patch as sp
source=(runner/'endgame_fixture.py').read_text();old='(30 <= level <= 55 and 1 <= djinn <= 7)';assert source.count(old)==1
source=source.replace(old,'(7 <= level <= 12 and 1 <= djinn <= 2)').replace('HEROES[:2] if vault else HEROES','HEROES[:2] if vault else HEROES[:3]')
ns={'__name__':'early_fixture'};exec(compile(source,str(runner/'endgame_fixture.py'),'exec'),ns)
# Modest gear, no midgame equipment, no Mia. All progression is explicitly seeded.
ns['GEAR']=((1,75,119,145),(1,75,119,145),(55,92,136,166))
ns['SUPPLIES']=((180,4),)
sav=sp.Sav(Path('/mnt/data/r555/party.sav').read_bytes());b=sav.buffer(0)
sp.flag_put(b,3,0);sp.flag_put(b,0xa05,0);sp.flag_put(b,0x881,0);sp.flag_put(b,0x889,0)
b[sp.SAVEBLOCK_OFF+0x1f8:sp.SAVEBLOCK_OFF+0x200]=bytes([0,1,2,255,255,255,255,255]);b[0x1c:0x21]=bytes([0,1,2,255,255]);sav.store(0,b)
rom=Path('out/tbs-en/tbs-en.gba').read_bytes();elf='out/tbs-en/tbs-en.elf';sym={a[2]:int(a[0],16) for l in subprocess.check_output(['nm',elf],text=True).splitlines() if len(a:=l.split())==3}
for level,djinn in ((8,1),(10,1),(11,2)):
 data,report=ns['generate'](rom,sym,bytes(sav.d),level,djinn,558)
 Path(f'/mnt/data/r558/party-{level}.sav').write_bytes(data);Path(f'/mnt/data/r558/party-{level}.json').write_text(json.dumps(report,indent=2)+'\n')
Path('/mnt/data/r558/party-weak.sav').write_bytes(bytes(sav.d))
