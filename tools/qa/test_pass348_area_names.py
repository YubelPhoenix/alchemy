"""Guard original scene name rules against the inherited vanilla area labels."""
import re, unittest
from test_pass295_continuity import ROOT

class AreaNames(unittest.TestCase):
 def test_explicit_name_rules_precede_vanilla(self):
  rules=(ROOT/'games/tbs/src/overworld/scene_rules.s').read_text().split('gArea_NameRules:\n',1)[1].split('area_name 0,',1)[0]
  po=(ROOT/'games/tbs/text/en.po').read_text()
  scenes=(ROOT/'games/tbs/src/field/scenes.s').read_text()
  groups={
   'MsgForgottenGaolAreaLabel':('Forgotten Gaol',['GaolIntake','GaolWard','GaolArchive']),
   'MsgOssuaryAreaLabel':('Ossuary',['OssuaryGallery','OssuaryVault']),
   'MsgSurveyCavernAreaLabel':('Kalay Survey Cavern',['SurveyCavernEntrance','SurveyCavernFlooded','SurveyCavernExcavation','SurveyCavernAncient','SurveyCavernSanctuary']),
   'MsgNorthroadAreaLabel':('Northern Waystation',['NorthroadWaystation','NorthroadRefuge','NorthroadStorehouse','NorthroadHome'])}
  for key,(label,rows) in groups.items():
   mid=int(re.search(r'msgctxt "'+key+r'"\nmsgid "(\d+)"\nmsgstr "'+label+r'"',po)[1]);self.assertEqual(po.count(f'msgid "{mid}"'),1)
   for scene in rows:
    self.assertRegex(scenes,rf'\bscene {scene},')
    self.assertIn(f'scene_name {scene}, -1, {mid-2459}',rules)
  self.assertIn('.ifdef TBS_EDITION_EN',rules)
  self.assertIn('.endif',rules)
