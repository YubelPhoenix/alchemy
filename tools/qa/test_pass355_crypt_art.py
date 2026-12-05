"""Private Ossuary art isolation and solid-object collision contracts.
Static source checks; native visual and traversal tests remain separate.
"""
from pathlib import Path
import sys, unittest
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/qa/map_graphics'))
import viewer

class CryptArt(unittest.TestCase):
 def test_private_art_and_collision(self):
  p=viewer.Project(ROOT)
  ref=p.load(162)
  source=ROOT/'games/tbs/src/graphics/tileset/set_58/tiles_c.png'
  private=ROOT/'games/tbs/src/map/map_editor_ossuaryvault/tiles_c.png'
  a,b=Image.open(source),Image.open(private)
  self.assertEqual(a.size,b.size);self.assertEqual(a.mode,b.mode)
  old={e&511 for m in ref['mt'] for e in m if e&512}
  cols=a.width//8
  changed=set()
  for i in range(512):
   x,y=i%cols*8,i//cols*8
   if a.crop((x,y,x+8,y+8)).tobytes()!=b.crop((x,y,x+8,y+8)).tobytes():changed.add(i)
  self.assertTrue(changed);self.assertFalse(changed&old)
  for idx in (220,221):
   d=p.load(idx); w,h=[v//2 for v in d['header'][2:4]]
   self.assertEqual(d['mt'][:len(ref['mt'])],ref['mt'])
   self.assertFalse(d['animationInventory']['destinationTiles'])
   count=0
   for y in range(h):
    for x in range(w):
     mi=d['cells'][128*y+w+x][0]&4095
     if mi>=len(ref['mt']):
      # Two exact solid tomb cells now carry examine markers (Pass387).
      expected={(220,6,16):(55,0),(220,21,16):(56,0)}.get((idx,x,y),(255,0))
      self.assertEqual(d['cells'][128*y+x][1:],expected,(idx,x,y))
      count+=1
   self.assertGreaterEqual(count,18)
   self.assertEqual(p.rows[idx][4],'Tileset_EditorOssuaryTilesC')
   self.assertFalse(p.render(idx)[1])
  self.assertEqual([i for i,row in enumerate(p.rows) if row[4]=='Tileset_EditorOssuaryTilesC'],[220,221])
