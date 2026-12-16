"""Replay recorded controller inputs and export continuous native frames (2x nearest-neighbour)."""
import sys,os,json
from pathlib import Path
from PIL import Image,ImageDraw
root=Path(__file__).resolve().parents[2];sys.path.insert(0,str(root/'tools/ashfall_devkit/runner'))
from headless.headless_driver import HeadlessSession
host=os.environ.get('ASHFALL_MGBA_HOST','/mnt/data/ashfall-recovery/build-kit/mgba-headless/mgba_host');rom=root/'out/tbs-en/tbs-en.gba'

def clips(source,windows):
    report=json.loads((source/'report.json').read_text());timeline=report['timeline'];pos=0
    with HeadlessSession(rom,source/'clip-session',host=host) as s:
        for name,start,end in windows:
            frames=[]
            for i in range(start,end+1,2):
                pos=s.replay_until(timeline,i,pos);frames.append(s.frame().resize((480,320),Image.Resampling.NEAREST))
            frames[0].save('/mnt/data/'+name+'.gif',save_all=True,append_images=frames[1:],duration=33,loop=0,disposal=2,optimize=True)
            print(name,len(frames),flush=True)
clips(Path('/mnt/data/r579-native'),[('Wise-One-R579-Vengeance',6756,6908),('Wise-One-R579-Physical',8330,8440),('Wise-One-R579-Meteor',9170,9520)])
clips(Path('/mnt/data/r579-psynergy'),[('Wise-One-R579-Psynergy',7100,7190)])
