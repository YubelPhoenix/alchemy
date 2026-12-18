"""Native ordinary-input clip export, plus actual indexed Jenna battle-object trace."""
import json, os, struct, sys
from pathlib import Path
from PIL import Image, ImageDraw
root = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(root/'tools/ashfall_devkit/runner'), str(root/'tools/qa')]
from headless.headless_driver import HeadlessSession
from battle_motion_capture import symbols, Reader, in_ram
out=Path(os.environ.get('ASHFALL_INTRO_EVIDENCE','/mnt/data/r601-native'))
rom=root/'out/tbs-en/tbs-en.gba'
sym=symbols(root/'out/tbs-en/tbs-en.elf')
report=json.loads((out/'report.json').read_text())
trace=[]
with HeadlessSession(rom,out/'clip-session',host=os.environ['ASHFALL_MGBA_HOST']) as s:
    pos=0
    r=Reader(s.gdb(),sym)
    for name,start,end in [('vengeance',3960,4140),('physical',4285,4450),('meteor',6500,6850)]:
        images=[]
        for f in range(start,end+1):
            pos=s.replay_until(report['timeline'],f,pos)
            if f%2==0:
                images.append(s.frame().resize((480,320),Image.Resampling.NEAREST))
            w=r.u32(sym['gBattleWork'])
            if not in_ram(w,0x82c) or r.u32(w)!=428:
                continue
            indices=r.g.read(w+0x2dc,14)
            if indices[5]>=14 or indices[8]>=14:
                continue
            jenna=r.actor(w+116+44*indices[5]); wise=r.actor(w+116+44*indices[8])
            if jenna and wise:
                trace.append({'clip':name,'at':f,'jenna':jenna,'wise':wise})
        images[0].save(out/(name+'.gif'),save_all=True,append_images=images[1:],duration=33,loop=0,disposal=2,optimize=True)
        print(name,len(images),flush=True)
(out/'motion-trace.json').write_text(json.dumps(trace,indent=2))
print('motion samples',len(trace),flush=True)
