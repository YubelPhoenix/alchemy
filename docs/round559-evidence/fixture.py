import json,sys,subprocess,struct
from pathlib import Path
runner=Path('tools/ashfall_devkit/runner');sys.path.insert(0,str(runner));import save_patch as sp
source=(runner/'endgame_fixture.py').read_text();old='(30 <= level <= 55 and 1 <= djinn <= 7)';assert source.count(old)==1
source=source.replace(old,'(16 <= level <= 22 and 2 <= djinn <= 3)')
ns={'__name__':'mid_fixture'};exec(compile(source,str(runner/'endgame_fixture.py'),'exec'),ns)
# Conservative gear shared with early Mogall diagnostic; no later equipment assumed.
ns['GEAR']=((2,75,119,145),(2,75,119,145),(55,92,136,166),(57,92,136,166));ns['SUPPLIES']=((180,4),)
rom=Path('/mnt/data/r559/tbs-en.gba').read_bytes();elf='/mnt/data/r559/tbs-en.elf';sym={a[2]:int(a[0],16) for l in subprocess.check_output(['nm',elf],text=True).splitlines() if len(a:=l.split())==3}
raw=Path('/mnt/data/r555/party.sav').read_bytes()
for level,djinn in ((17,2),(19,3),(21,3)):
 data,report=ns['generate'](rom,sym,raw,level,djinn,559)
 sav=sp.Sav(data);b=sav.buffer(0);off=sp.SAVEBLOCK_OFF+0x2c0+0xd8
 inv=list(struct.unpack_from('<15H',b,off));inv[inv.index(0)]=0xeb;struct.pack_into('<15H',b,off,*inv);sav.store(0,b)
 Path(f'/mnt/data/r559/party-{level}.sav').write_bytes(bytes(sav.d));Path(f'/mnt/data/r559/party-{level}.json').write_text(json.dumps(report,indent=2)+'\n')
 if level==19:
  party={'members':[dict(name=p['name'],level=p['level'],hp=p['derived_stats']['hp'],atk=p['derived_stats']['attack'],defense=p['derived_stats']['defense'],agi=p['derived_stats']['agility'],**{'def':p['derived_stats']['defense']}) for p in report['party']]};Path('/mnt/data/r559/battleforge-party19.json').write_text(json.dumps(party,indent=2)+'\n')
