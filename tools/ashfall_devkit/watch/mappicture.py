"""A picture of a whole map, every layer: mappicture.py FabMoonlightVillage ... writes /tmp/draw/wm_NAME.png"""
import sys; from pathlib import Path
R=Path(__file__).resolve().parents[3]; sys.path[:0]=[str(R/'tools/ashfall_devkit/watch'),str(R/'tools/qa')]
names=sys.argv[1:]
import glob
import importlib.util,walktest
sys.argv=['x']
p=[q for q in R.glob('tools/**/seamcheck.py')]+[q for q in R.glob('tools/**/eyecheck.py')]
sys.path[:0]=[str(q.parent) for q in p]
import eyecheck as E; from seamcheck import ground
from PIL import Image
P=E.viewer.Project(str(R))
for n,d in E.maps(P):
    if n.replace('Field_','') in names:
        im,_=ground(P,d); Image.fromarray(im).save(f'/tmp/draw/wm_{n[6:]}.png'); print(n,im.shape)
