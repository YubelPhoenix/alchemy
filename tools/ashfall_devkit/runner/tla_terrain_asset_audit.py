from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np,json,argparse
p=argparse.ArgumentParser(description='Compare TLA and TBS source terrain tile patterns and render a reference atlas');p.add_argument('--out',type=Path,required=True);args=p.parse_args(); root=Path(__file__).resolve().parents[3]/'games'; out=args.out;out.mkdir(parents=True,exist_ok=True); groups={}
def tiles(im):
 a=np.asarray(im);return a.reshape(a.shape[0]//8,8,a.shape[1]//8,8).transpose(0,2,1,3).reshape(-1,8,8)
for g in ['tbs','tla']:
 p=root/g/'src/graphics/world_map'
 groups[g]={x.stem:tiles(Image.open(x)) for x in sorted(p.glob('tiles*.png'))}
base=groups['tbs']; orig={t.tobytes() for a in base.values() for t in a}; matches={}
for k,a in groups['tla'].items():
 matches[k]={'tiles':len(a),'exact_indexed_matches':sum(t.tobytes() in orig for t in a),'distinct_unmatched_nonblank':len({t.tobytes() for t in a if t.any() and t.tobytes() not in orig})}
print(json.dumps(matches,indent=2)); report={'tbs_bank_count':len(base),'tla_bank_count':len(groups['tla']),'tbs_tiles':sum(map(len,base.values())),'tla_tiles':sum(map(len,groups['tla'].values())),'banks':matches,'note':'Exact indexed 8x8 pattern matches only. Palette, metatile, collision and animation compatibility not established.'}; (out/'tla-asset-audit.json').write_text(json.dumps(report,indent=2)+'\n')
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',13)
im=Image.new('RGB',(3*276+32,9*160+74),(23,29,39));d=ImageDraw.Draw(im);d.text((16,12),'The Lost Age — actual world-map terrain banks',font=font,fill='white');d.text((16,35),'Source graphics, original palettes; 2× scale. Not a playable Ashfall map.',font=small,fill='#d0d6df')
p=root/'tla/src/graphics/world_map'
for i,(k,a) in enumerate(groups['tla'].items()):
 x=16+(i%3)*276;y=64+(i//3)*160
 tile=Image.open(p/(k+'.png')).convert('RGB').resize((256,128),Image.Resampling.NEAREST); im.paste(tile,(x,y+21));d.text((x,y),k+f"  •  {matches[k]['exact_indexed_matches']}/128 exact TBS pattern matches",font=small,fill='white')
im.crop((0,0,im.width,64+8*160)).save(out/'tla-terrain-atlas.png')
print(report['tbs_tiles'],report['tla_tiles'],sum(v['exact_indexed_matches'] for v in matches.values()))
