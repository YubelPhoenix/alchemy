"""The world map's moving ground has no layer for a text box: whoever speaks there holds the map still first (WorldMap_Freeze), or the words float with no box and
the portrait has no frame (the author's find, 25 December 2026). HELPERS are only called by functions that have already done so."""
import re, unittest
from pathlib import Path
G = Path(__file__).resolve().parents[2] / 'games/tbs/src'
SAYS = r'ShowMessage|FieldMessage_Show|OpenMessage|AskYesNo|Story_(Speak|Say|Ask)'
HELPERS = {'WorldMap_TalkAboutBlackOrb', 'WorldMap_MiaSay'}
def functions(p):
    return {m[1]: m[2] for m in re.finditer(r'^(?:static |UNUSED )*(?:void|s32) (\w+)\([^;{]*\) \{\n(.*?)^\}', p.read_text(), re.M | re.S)}
class Boxes(unittest.TestCase):
    def test_every_speaker_on_the_world_map_holds_it_still(self):
        found = {n: b for n, b in functions(G / 'scene/world_map.c').items() if re.search(SAYS, b)}
        self.assertGreater(len(found), 5)
        self.assertEqual([n for n, b in found.items() if n not in HELPERS and not re.search(r'WorldMap_(Freeze|StartStillView)', b)], [])
    def test_the_black_tower(self):
        body = functions(G / 'field/story_scenes.c')['RiftTower_Approach']
        still = False
        for w in re.findall(r'WorldMap_FreezeFar|WorldMap_UnfreezeFar|Story_Speak|Story_Walk', body):
            if w == 'Story_Speak': self.assertTrue(still)
            if w == 'Story_Walk': self.assertFalse(still)
            if 'freeze' in w.lower(): still = w == 'WorldMap_FreezeFar'
if __name__ == '__main__': unittest.main()
