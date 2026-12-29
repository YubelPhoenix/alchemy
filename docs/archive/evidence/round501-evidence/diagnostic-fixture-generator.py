import sys,struct,json,subprocess
from pathlib import Path
import save_patch as sp, endgame_fixture as ef
base=sp.Sav(Path('../build-kit/qa/pass247/original.sav').read_bytes()); b=base.buffer(0); sb=sp.SAVEBLOCK_OFF
for j in range(8): sp.flag_put(b,j,j<4)
sp.flag_put(b,0x20,0)
b[sb+0x1f8:sb+0x200]=bytes([0,1,2,3,255,255,255,255]);base.store(0,b)
# use real source-backed fixture generator, parameterize its level range in memory only; choose legal midgame gear, no late-game relics
src=Path(ef.__file__).read_text().replace('30 <= level <= 55','10 <= level <= 55').replace('GEAR = ((0x09, 0x54, 0x7c, 0x97), (0x06, 0x52, 0x7b, 0x98),\n        (0x3f, 0x70, 0x8e, 0xaa), (0x40, 0x71, 0x8d, 0xab))','GEAR = ((0x03, 0x4d, 0x78, 0x97), (0x03, 0x4d, 0x78, 0x97),\n        (0x3d, 0x5d, 0x80, 0xa1), (0x3d, 0x5d, 0x80, 0xa1))')
ns={'__name__':'fixture_module'};exec(compile(src,ef.__file__,'exec'),ns)
elf='out/tbs-en/tbs-en.elf'; symbols={x[2]:int(x[0],16) for line in subprocess.check_output(['nm',elf],text=True).splitlines() if len(x:=line.split())==3}
raw,manifest=ns['generate'](Path('out/tbs-en/tbs-en.gba').read_bytes(),symbols,bytes(base.d),level=19,djinn=3)
Path('/tmp/r501party.sav').write_bytes(raw);Path('/tmp/r501party.json').write_text(json.dumps(manifest,indent=2)); print(json.dumps(manifest['party'],indent=2))
