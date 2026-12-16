"""Append-only isolated original Ossuary native map/link contracts."""
from pathlib import Path
import sys
import unittest
import re
ROOT=Path(__file__).resolve().parents[2]
S=ROOT/'games/tbs/src'
sys.path.insert(0,str(ROOT/'tools/qa/map_graphics'))
import viewer

class OssuaryPreview(unittest.TestCase):
 def test_native_map_resources_and_exit_cells(self):
  p=viewer.Project(ROOT)
  for idx,name,exit_cells in [(220,'Gallery',{(14,3),(15,3)}),(221,'Vault',{(5,19),(6,19),(7,19),(8,19)})]:
   d=p.load(idx)
   self.assertEqual(d['scenes'],['Ossuary'+name]);self.assertEqual(d['label'],'Field_EditorOssuary'+name)
   self.assertEqual(p.rows[idx][2:4],p.rows[162][2:4])
   self.assertEqual([j for j,row in enumerate(p.rows) if row[1]=='Tileset_EditorOssuaryPalette'],[220,221])   # these two rooms' own dark colours
   self.assertEqual(p.rows[162][1],'Tileset_Palette45')
   self.assertEqual(p.rows[idx][4],"Tileset_EditorOssuaryTilesC")
   self.assertEqual(p.rows[idx][5],p.rows[162][5])
   self.assertFalse(any(row[4]==p.rows[idx][4] for j,row in enumerate(p.rows) if j not in (220,221)))
   w,h=d['header'][2]//2,d['header'][3]//2
   actual={(x,y) for x in range(w) for y in range(h) if d['cells'][128*y+x][1]==1}
   self.assertEqual(actual,exit_cells)
   self.assertTrue(all(d['cells'][128*y+x][2]==0 for x,y in exit_cells))
   x,y=(14,5) if name=='Gallery' else (6,18)
   self.assertEqual(d['cells'][128*y+x][1:],(0,0))
   _,missing,_=p.render_detailed(idx,scene_data=d);self.assertFalse(missing)
 def test_archive_gated_inbound_campaign_link(self):
  src=(S/'scene/gaol.c').read_text()
  self.assertIn('SCENE_EXITS(OssuaryGallery),SCENE_EXIT(1,OssuaryVault,1),SCENE_EXIT(2,WorldMap,WORLD_MAP_FROM_OSSUARY),SCENE_EXITS_END',src)
  self.assertIn('SCENE_EXITS(OssuaryVault),SCENE_EXIT(1,OssuaryGallery,2),SCENE_EXITS_END',src)
  for f in (S/'scene').glob('*'):
   if f.suffix not in ('.c','.inc') or not f.is_file():continue
   text=f.read_text(errors='replace');matches=re.findall(r'SCENE_EXIT\s*\([^,]+,\s*Ossuary(?:Gallery|Vault)\b[^)]*\)',text)
   self.assertEqual(len(matches),2 if f.name=='gaol.c' else 1 if f.name=='world_map.c' else 0,f.name)
  world=(S/'scene/world_map.c').read_text()
  self.assertIn('SCENE_EXIT(WORLD_MAP_TO_OSSUARY, OssuaryGallery, 1)',world)
  self.assertIn('SPRITE_WORLD_MAP_CAVE, IF_FLAG_SET(FLAG_GAOL_ARCHIVE_READ)',world)
  self.assertIn('!GameFlag_Get(FLAG_GAOL_ARCHIVE_READ)) return;',world)
  p=viewer.Project(ROOT);d=p.load(220)
  self.assertEqual({(x,y) for y in range(23) for x in range(30) if d['cells'][128*y+x][1]==2},{(x,22) for x in range(13,17)})
if __name__=='__main__':unittest.main()
