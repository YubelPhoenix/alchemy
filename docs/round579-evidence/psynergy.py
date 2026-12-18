"""Cast a native offensive Psynergy through the command menu, no writes."""
import json,os,struct,sys,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(root/'tools/ashfall_devkit/runner'),str(root/'tools/qa')]
from headless.headless_driver import HeadlessSession
from battle_controller import BattleReader
from battle_motion_capture import symbols,Reader,in_ram
from tactical_probe import menu,tap,select
out=Path('/mnt/data/r579-psynergy');out.mkdir(exist_ok=True)
rom=root/'out/tbs-en/tbs-en.gba';sym=symbols(root/'out/tbs-en/tbs-en.elf');host=os.environ.get('ASHFALL_MGBA_HOST','/mnt/data/ashfall-recovery/build-kit/mgba-headless/mgba_host');timeline=json.loads((root/'docs/round575-evidence/report.json').read_text())['timeline']
with HeadlessSession(rom,out/'session',host=host) as s:
    s.replay_until(timeline,6715);g=s.gdb();reader=BattleReader(g,sym);r=Reader(g,sym)
    for i in range(500):
        if menu(reader)['phase']=='party':break
        s._keys(1 if i%4==0 else 0);s.run(6)
    else: raise RuntimeError('party row not reached')
    s._keys(0);before=reader.snapshot();s.frame(out/'before.png');tap(s,'A',.35)
    chosen=select(s,reader,'psy:0',out,0);print('selected',chosen,flush=True)
    seen=[];trace=[]
    for i in range(500):
        s._keys(1 if i%12==0 else 0);s.run(3)
        w=r.u32(sym['gBattleWork']);obj=w+116+8*44;actor=r.u32(obj);spr=r.u32(actor+80)
        if in_ram(spr,56):
            for p in struct.unpack('<4I',g.read(spr+40,16)):
                if in_ram(p,24):
                    b=g.read(p,24)
                    if struct.unpack_from('<H',b)[0]==514 and b[22] in (6,7,8):
                        seen.append(b[22]);trace.append({'at':s.frames,'shell':b[22],'body':r.actor(obj)});s.frame(out/f'psy-{s.frames:05d}.png')
        if seen and menu(reader)['phase']=='party':break
    s._keys(0);after=reader.snapshot();s.frame(out/'after.png')
    report={'rom_sha256':hashlib.sha256(rom.read_bytes()).hexdigest(),'ordinary_inputs':True,'selected':chosen,'before':before,'after':after,'frames':sorted(set(seen)),'trace':trace,'timeline':s.timeline}
    (out/'report.json').write_text(json.dumps(report,indent=2));print('seen',sorted(set(seen)),'hp/pp before/after',before,after,flush=True)
    assert seen and after['party'][0]['pp'] < before['party'][0]['pp']
