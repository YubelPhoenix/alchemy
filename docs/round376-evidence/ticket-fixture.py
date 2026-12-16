# Existing board scenario requires a diagnostic fixture with a boat ticket.
# Copy the baseline save and add exactly one ticket to an empty leader slot.
import pathlib,struct,sys,hashlib
sys.path.insert(0,'tools/ashfall_devkit/runner');import save_patch as sp
p=pathlib.Path('/tmp/r372-base-boot/native-save-13.sav');s=sp.Sav(p.read_bytes());b=s.buffer(0);off=sp.SAVEBLOCK_OFF+0x2c0+0xd8
vals=struct.unpack_from('<15H',b,off);assert all((v&0x1ff)!=0xeb for v in vals);i=vals.index(0);struct.pack_into('<H',b,off+2*i,0xeb);s.store(0,b)
out=pathlib.Path('/tmp/r376/ticket-fixture.sav');out.write_bytes(s.d);print('Offline diagnostic fixture; original',hashlib.sha256(p.read_bytes()).hexdigest(),'ticket fixture',hashlib.sha256(out.read_bytes()).hexdigest(),'leader slot',i)
