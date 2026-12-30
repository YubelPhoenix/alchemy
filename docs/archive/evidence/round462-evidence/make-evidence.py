import json
from PIL import Image,ImageChops,ImageDraw,ImageFont
from pathlib import Path
r=Path('/mnt/data/r462');font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15);heading=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',18)
canvas=Image.new('RGB',(1010,748),(24,30,40));d=ImageDraw.Draw(canvas);d.text((16,12),'R462 | Native roadside shrub reactions',font=heading,fill='white');d.text((16,39),'Matched mGBA captures, identical player position. No synthetic frames.',font=font,fill='#becbda')
results=[]
for j,(cand,ctl) in enumerate([('shrub0-final','control0'),('shrub1-final','control1-night')]):
 a=json.loads((r/cand/'trace.json').read_text());b=json.loads((r/ctl/'trace.json').read_text());assert len(a)==len(b) and all((i['x'],i['z'],i['label'],i['scene'])==(k['x'],k['z'],k['label'],k['scene']) for i,k in zip(a,b));picks=[];delta=[]
 for q in a:
  name=q['label']+'.png'
  if not (r/cand/name).exists() or not (r/ctl/name).exists():continue
  ca=Image.open(r/cand/name).convert('RGB');co=Image.open(r/ctl/name).convert('RGB');diff=ImageChops.difference(ca,co);delta.append(dict(label=q['label'],phase=q['index'],bbox=diff.getbbox(),pixels=sum(v!=(0,0,0) for v in diff.getdata())))
 for state in [3,0]:
  p=next(i for i in a if i['index']==state and (r/cand/f"{i['label']}.png").exists());picks.append(p)
 y=65+j*335;d.text((16,y),('First shrub • day' if j==0 else 'Second shrub • night'),font=heading,fill='white')
 for k,(p,case) in enumerate([(picks[0],ctl),(picks[0],cand),(picks[1],ctl),(picks[1],cand)]):
  im=Image.open(r/case/f"{p['label']}.png").convert('RGB');x=16+(k%2)*496;yy=y+32+(k//2)*146
  canvas.paste(im.resize((216,144),Image.Resampling.NEAREST),(x,yy))
  d.text((x+227,yy+8),('R461 control' if case==ctl else 'R462 candidate'),font=font,fill='white');d.text((x+227,yy+33),('Eastward pass' if k<2 else 'Westward pass'),font=font,fill='#d8e0ec')
  ca=Image.open(r/cand/f"{p['label']}.png").convert('RGB');co=Image.open(r/ctl/f"{p['label']}.png").convert('RGB');bb=ImageChops.difference(ca,co).getbbox();print(cand,p['label'],bb)
  if bb:
   x0,y0,x1,y1=bb;cx=(x0+x1)//2;cy=(y0+y1)//2;canvas.paste(im.crop((cx-24,cy-16,cx+24,cy+16)).resize((144,96),Image.Resampling.NEAREST),(x+227,yy+48))
 results.append(dict(candidate=cand,control=ctl,matched_route_samples=len(a),screens=len(delta),neutral_exact=sum(q['phase']==2 and q['pixels']==0 for q in delta),neutral_total=sum(q['phase']==2 for q in delta),max_changed_pixels=max(q['pixels'] for q in delta),delta=delta))
canvas.save('/mnt/data/R462-native-shrub-comparison.png')
frames=[Image.open(f).convert('RGB').resize((480,320),Image.Resampling.NEAREST) for f in sorted((r/'shrub0-final').glob('east-*.png'))+sorted((r/'shrub0-final').glob('west-*.png'))];frames[0].save('/mnt/data/R462-native-shrub-reaction.gif',save_all=True,append_images=frames[1:],duration=45,loop=0)
(r/'comparison.json').write_text(json.dumps(results,indent=2));print([{k:v for k,v in x.items() if k!='delta'} for x in results])
