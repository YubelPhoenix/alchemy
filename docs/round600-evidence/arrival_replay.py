"""Read-only field actor probes and native frame capture on fresh cartridge."""
import hashlib,json,os,struct,sys
from pathlib import Path
root=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(root/'tools/ashfall_devkit/runner'),str(root/'tools/qa'),str(root/'tools/ashfall_devkit/scene')]
from headless.headless_driver import HeadlessSession
from battle_motion_capture import symbols,in_ram
from native_cinematic import sample
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
rom=Path(sys.argv[2]);elf=Path(sys.argv[3]);sym=symbols(elf)
host='/mnt/data/ashfall-recovery/build-kit/mgba-headless/mgba_host'
timeline=json.load(open(root/'docs/round575-evidence/report.json'))['timeline']
rows=[]; first=None
with HeadlessSession(rom,out/'session',host=host) as s:
    s.replay_until(timeline,1800);s._keys(0);g=s.gdb()
    for i in range(600):
        sc=struct.unpack('<Hh',g.read(sym['gSaveBlock']+448,4))
        if sc==(510,428):break
        if sc[0]==313:
            fw=int.from_bytes(g.read(sym['gFieldWork'],4),'little')
            if in_ram(fw,0x200):
                p=int.from_bytes(g.read(fw+0x14+4*8,4),'little')
                if in_ram(p,84):
                    x,y,z=[v/65536 for v in struct.unpack('<iii',g.read(p+8,12))]
                    if 140<x<250 and 680<z<750:
                        if first is None:first=s.frames
                        row=sample(s,sym,{'wise_one':8,'jenna':5});rows.append(row)
                        if (s.frames-first)%12==0:s.frame(out/f'{s.frames:05d}.png')
        s.run(6)
    assert sc==(510,428),sc
    assert len(rows)>20,len(rows)
    data={'rom_sha256':hashlib.sha256(rom.read_bytes()).hexdigest(),'elf_sha256':hashlib.sha256(elf.read_bytes()).hexdigest(),'first':first,'battle_entry':s.frames,'ordinary_inputs':True,'samples':rows,'timeline':s.timeline}
    (out/'arrival.json').write_text(json.dumps(data,indent=2));print('first',first,'battle',s.frames,'samples',len(rows))
