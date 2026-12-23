"""The letters at Lalivero, Tomas in Xian, and speech windows that line up with their portrait."""
import re, unittest
from pathlib import Path
R = Path(__file__).resolve().parents[2]
read = lambda p: (R / p).read_text()

class Letters(unittest.TestCase):
    story = read("games/tbs/src/field/story_scenes.c")
    def body(self, name):
        return self.story.split("void %s(void) {" % name)[1].split("\n}\n")[0]
    def test_letters_end_and_set_their_flag(self):
        b = self.body("Letters_Arrive")
        self.assertEqual(b.count("Event_StartFar"), 1)
        self.assertEqual(b.count("Event_EndFar"), 1)
        self.assertIn("FLAG_LETTERS_READ", b)
        # what goes dark comes back
        self.assertLess(b.index("Event_FinishScreenTransitionFar"), b.index("Event_StartScreenTransitionFar"))
    def test_answers_return_at_the_wharf(self):
        b = self.body("Garet_WriteToAaron")
        for flag in ("LETTERS_READ", "MIA_CUP_KIND", "GOMA_DRIVERS_OWNED"):
            self.assertIn("FLAG_" + flag, b)
    def test_portrait_and_message_share_an_edge(self):
        self.assertIn("share an outer edge", read("games/tbs/src/overworld/event_commands/messages.c"))
        self.assertIn("Portrait_KeepMessageUnder(x, newWidth, window->x)", read("games/tbs/src/window/window/typing.c"))
    def test_no_backslash_is_shown(self):
        for line in re.findall(r'^msgstr "(.*)"$', read("games/tbs/text/en.po"), re.M):
            self.assertNotIn('\\\\"', line)

if __name__ == "__main__":
    unittest.main()
