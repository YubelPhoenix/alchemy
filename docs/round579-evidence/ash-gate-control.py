"""Seeded defensive fixture: native later Ash Jenna weapon and unleash, not balance acceptance."""
import sys,struct,json,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[2];sys.path[:0]=[str(root/'tools/ashfall_devkit/runner'),str(root/'tools/qa')]
from ashfall_runner import Run
from battle_readback import read_battle_snapshot
from battle_controller import BattleReader
from tactical_probe import menu,tap,select
from fixture_inventory import party_members,PARTY_OFFSET
import save_patch as sp
out=Path('/mnt/data/r579-gate-control');out.mkdir(exist_ok=True)
base=Path(sys.argv[1]);sav=sp.Sav(base.read_bytes());buf=sav.buffer(0)
for i in range(4):
 u=sp.SAVEBLOCK_OFF+0x2c0+0x14c*i
 for off,val in ((0x1a,700),(0x3e,700),(0x10,1500),(0x34,1500),(0x14,0x4000),(0x38,1500)):struct.pack_into('<H',buf,u+off,val)
for i in range(8):sp.flag_put(buf,i,i<4)
buf[sp.SAVEBLOCK_OFF+PARTY_OFFSET:sp.SAVEBLOCK_OFF+PARTY_OFFSET+8]=bytes([0,1,2,3,0,0,0,0]);assert party_members(buf)==(0,1,2,3)
sav.store(0,buf);fixture=out/'fixture.sav';fixture.write_bytes(sav.d)
sc=json.loads((root/'tools/ashfall_devkit/runner/scenarios/pass457/ash-gate-testimony-earned.json').read_text());rom=root/'out/tbs-en/tbs-en.gba';elf=root/'out/tbs-en/tbs-en.elf';host='/mnt/data/ashfall-recovery/build-kit/mgba-headless/mgba_host';r=Run(sc,rom,elf,'.',out,fixture,'headless',host=host);r.s=None
report={'fixture':'seeded defensive four-member roster; ordinary buttons, read-only memory', 'rom_sha256':hashlib.sha256(rom.read_bytes()).hexdigest(),'rounds':[],'captures':[],'ok':False}
try:
 r.make_save();r.start_session(r.save);r.boot()
 for i,step in enumerate(sc['steps']):r.step(i,step)
 reader=BattleReader(r.g,r.sym);g=r.g;w=struct.unpack('<I',g.read(r.sym['gBattleWork'],4))[0];live=read_battle_snapshot(g,r.sym);print(live['formation'],live['enemies'],flush=True);assert live['formation']==387
 # Native enemy unit is a separate array, resolved from gBattleUnits (see Unit_Get).
 # Validate exact native turn outcome by reading handler arguments, not setting them.
 def sample():
  h=struct.unpack('<I',g.read(r.sym['gHeapSlots']+39*4,4))[0]
  if not (0x02000000<=h<0x02040000 or 0x03000000<=h<0x03008000):return
  a=struct.unpack('<I',g.read(h+0x7828,4))[0]
  if not (0x02000000<=a<0x02040000 or 0x03000000<=a<0x03008000):return
  kind,side,user,first,ran,n,variant=struct.unpack('<7i',g.read(a,28))
  if kind==424:
   report['captures'].append({'frame':r.s.frames,'variant':variant,'side':side,'user':user,'target':first});r.s.frame(out/f'vengeance-{r.s.frames:05d}.png')
 def reach_party():
  for i in range(1000):
   phase=menu(reader)['phase']
   if phase=='party':r.s._keys(0);return
   if phase=='member':raise RuntimeError('overshot member menu')
   r.s._keys(1 if i%4==0 else 0);r.s.run(6);sample()
  raise RuntimeError('party menu timeout')
 reach_party()
 for rnd in range(1,11):
  tap(r.s,'A',.35)
  for i in range(8):
   if menu(reader)['phase']!='member':break
   select(r.s,reader,'defend',out,i+rnd*10)
  reach_party();report['rounds'].append(rnd);print('round',rnd,'captures',len(report['captures']),flush=True)
  if report['captures']:break
 report['ok']=bool(report['captures']);assert report['ok'],'No natural Vengeance selected'
except Exception as exc:
 report['error']=repr(exc);print(report['error'],flush=True)
finally:
 if r.s:r.s.stop()
 (out/'report.json').write_text(json.dumps(report,indent=2));r.write_report();print('OK',report['ok'],flush=True)
