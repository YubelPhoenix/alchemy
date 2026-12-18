"""Campaignforge current-ROM boot matrix. Run from the restored source root."""
import hashlib,json,sys,struct
from pathlib import Path
sys.path.insert(0,'tools/ashfall_devkit/runner')
from headless.headless_driver import HeadlessSession

rom=Path('out/tbs-en/tbs-en.gba')
save,out=map(Path,sys.argv[1:])
out.mkdir(exist_ok=False)
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
report=dict(rom=digest(rom),save=digest(save),cases={})
assert report['rom']=='6daf059d4df6a7a6a3469fe68091ca9a7725e7b5d2a92ddc8ec969676803499c'

def scene():
    return struct.unpack('<Hh',bus.read(0x02000240+448,4))
def snap(name):
    print(label,name,s.frames,scene(),flush=True)
    trace.append([name,s.frames,*scene()])
    s.frame(out/(label+'-'+name+'.png'))
def flash():
    s.sync_save()
    h=digest(s.work/'qa.sav')
    assert h==report['save'],h
    checks.append(s.frames)
def press(key,n=1):
    for _ in range(n):
        s.hold([key],4)
        s.run(16)
def touch(mask):
    press('A')
    s.run(42)
    state=bus.read(0x0200b708,9)
    assert state[8]==mask and state[4]==int(mask!=63) and state[:2]==bytes(2),state.hex()
def menu():
    for _ in range(120):
        s.run(60)
        assert scene()[0] in (0,1)
    snap('idle')
    for _ in range(5):
        if scene()[0]==1:break
        s.press('START',1)
    s.run(120)
    snap('menu')
def explore():
    for _ in range(5):
        s.press('A',.5)
        if scene()[0]==313:break
    assert scene()==(313,1)
    snap('opening')
    for _ in range(180):
        press('A')
        if scene()==(313,3) and bus.read(0x0200b70c,1)==b'\x01':break
    s.run(60)
    snap('field')
    assert scene()==(313,3) and bus.read(0x0200b70c,1)==b'\x01'
    flash()

for label in ['continue','cancel','field-skip','replay']:
    with HeadlessSession(rom,out/label,save=save) as s:
        bus=s.gdb()
        trace=[];checks=[]
        menu()
        if label=='continue':
            for _ in range(10):
                s.press('A',.5)
                assert scene()[0]!=313
                if scene()[0] not in (0,1):break
            s.run(180)
            snap('resumed')
            assert scene()==(3,15)
        else:
            s.press('LEFT',.3)
            s.press('A',.5)
            snap('name')
            if label=='cancel':
                s.hold(['B'],120)
                s.run(660)
                snap('back')
                assert scene()[0] in (0,1)
            else:
                explore()
                if label=='field-skip':
                    press('START');s.run(60);snap('prompt')
                    press('B');s.run(60)
                    s.hold(['LEFT'],15);touch(1);snap('cancelled')
                    press('START');s.run(60);snap('prompt2')
                    press('A');s.run(1020)
                else:
                    s.hold(['LEFT'],15);touch(1)
                    s.hold(['DOWN'],18);touch(3)
                    s.hold(['RIGHT'],40);s.hold(['DOWN'],12);s.hold(['RIGHT'],6);touch(7)
                    s.hold(['RIGHT'],22);s.hold(['UP'],25);touch(15)
                    s.hold(['RIGHT'],48);s.hold(['UP'],31);touch(31)
                    s.hold(['RIGHT'],32);s.hold(['UP'],18);touch(63)
                    s.run(180);snap('pond');flash()
                    seen=[]
                    for i in range(600):
                        press('A')
                        if not seen or scene()!=seen[-1]:
                            seen.append(scene());snap('stage'+str(len(seen)));flash()
                        if scene()==(8,20):break
                    assert (510,428) in seen and (313,7) in seen,seen
                    s.run(170)
                snap('bedroom')
                assert scene()==(8,20)
        flash()
        report['cases'][label]=dict(trace=trace,unchanged_flash_frames=checks,inputs=s.timeline)
        (out/'report.json').write_text(json.dumps(report,indent=2))
assert digest(save)==report['save']
