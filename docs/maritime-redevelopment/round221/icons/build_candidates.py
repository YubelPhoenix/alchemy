#!/usr/bin/env python3
"""Review-only 32px world icon silhouettes; no sprite IDs/terrain installation.
Native palette from sprite 263. Index 0 is transparent in-game.
"""
from pathlib import Path
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[4]
OUT=Path(__file__).resolve().parent
P=Image.open(ROOT/'games/tbs/src/graphics/sprite/spr_263.png').getpalette()
def canvas():
 im=Image.new('P',(32,32),0);im.putpalette(P);return im,ImageDraw.Draw(im)
def poly(d,pts,c):d.polygon(pts,fill=c)
def ground(d,c=58):
 poly(d,[(2,23),(8,18),(22,18),(30,24),(26,29),(11,31),(2,27)],181)
 poly(d,[(3,23),(10,20),(22,20),(28,24),(25,28),(11,29),(4,26)],c)
 poly(d,[(12,29),(14,22),(19,22),(21,28)],95)
def house(d,x,y,w,h,roof=53):
 d.rectangle((x,y,x+w,y+h),fill=45);d.rectangle((x+1,y+1,x+w-1,y+h-1),fill=137)
 poly(d,[(x+w,y),(x+w+3,y-3),(x+w+3,y+h-3),(x+w,y+h)],87)
 poly(d,[(x-1,y),(x+w//2,y-6),(x+w+2,y),(x+w+4,y-3),(x+w//2+2,y-8)],211)
 poly(d,[(x-1,y),(x+w//2,y-6),(x+w+2,y)],roof)
 d.line((x,y,x+w//2,y-5),fill=95);d.rectangle((x+w//2-1,y+h-4,x+w//2+1,y+h-1),fill=18)
 d.point((x+2,y+2),fill=80)
def tower(d,x,y,w,h,c=173):
 d.rectangle((x,y,x+w,y+h),fill=87);d.rectangle((x+1,y+2,x+w-1,y+h-1),fill=c)
 poly(d,[(x+w,y+1),(x+w+3,y-2),(x+w+3,y+h-3),(x+w,y+h)],123)
 d.rectangle((x-1,y-2,x+w+1,y+1),fill=87)
 for i in range(x-1,x+w+2,3):d.rectangle((i,y-4,i+1,y-2),fill=c)
 d.rectangle((x+w//2,y+5,x+w//2+1,y+9),fill=80)
def save(name,im):im.save(OUT/(name+'.png'),transparency=0)
# Eldermere: rural mill hamlet; earth, timber and ochre roofs.
im,d=canvas();ground(d,57);house(d,3,17,7,9);house(d,17,15,8,11,59);house(d,11,10,7,10);d.ellipse((23,17,29,25),fill=211,outline=18);d.line((26,18,26,24),fill=95);d.line((24,21,28,21),fill=95);save('eldermere',im)
# Capital: walled white city, warm dome and tall gate.
im,d=canvas();ground(d,94);tower(d,11,8,8,16);d.ellipse((10,2,20,10),fill=52,outline=211);d.ellipse((11,3,19,9),fill=65);tower(d,3,14,6,12);tower(d,23,13,5,12);d.rectangle((8,20,24,26),fill=87);d.rectangle((9,21,23,25),fill=173);d.rectangle((14,21,19,27),fill=18);d.arc((14,17,19,25),180,360,fill=95,width=1);save('caer-vareth',im)
# Citadel: grey mountain crag with crenellated fort.
im,d=canvas();poly(d,[(1,26),(8,13),(15,6),(25,13),(31,26),(26,30),(6,30)],13);poly(d,[(2,26),(9,14),(15,9),(20,18),(28,27),(24,29),(7,29)],130);poly(d,[(16,9),(25,14),(29,26),(24,27),(20,18)],87);tower(d,8,10,6,13,130);tower(d,20,10,6,13,130);d.rectangle((14,14,20,24),fill=87);d.rectangle((15,15,19,23),fill=130);d.rectangle((16,20,18,24),fill=18);save('dunrath-citadel',im)
# Hollow Crown: broken palace with roofless central chamber.
im,d=canvas();ground(d,87);poly(d,[(4,10),(10,5),(13,8),(13,20),(18,20),(18,11),(22,8),(27,11),(27,25),(5,26)],13);poly(d,[(5,11),(10,7),(11,10),(11,24),(6,24)],130);poly(d,[(19,12),(23,10),(26,12),(26,24),(20,24)],130);d.line((10,13,8,17,10,21),fill=45);d.line((23,13,21,16,24,20),fill=45);d.rectangle((12,20,18,24),fill=87);d.rectangle((14,21,16,26),fill=18);poly(d,[(7,27),(10,24),(13,27)],14);poly(d,[(21,26),(25,23),(28,26)],87);save('hollow-crown',im)
# Sepulcher: sandstone burial monument with recessed black portal.
im,d=canvas();ground(d,52);poly(d,[(2,24),(9,19),(9,11),(16,4),(24,11),(24,19),(30,24),(26,28),(5,28)],211);poly(d,[(5,24),(11,19),(11,11),(16,6),(22,11),(22,19),(27,24),(24,26),(8,26)],95);poly(d,[(11,11),(16,6),(22,11),(21,13),(12,13)],137);d.rectangle((12,14,21,23),fill=52);d.rectangle((14,15,19,24),fill=18);d.line((8,24,24,24),fill=137);d.line((6,26,26,26),fill=137);d.point((16,11),fill=65);save('sepulcher-of-kings',im)
