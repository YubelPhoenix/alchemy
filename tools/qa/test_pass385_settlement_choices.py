"""Check real choice prompts in the shared settlement/gaol overlay.
No claim of emulator execution: prompt controls are inspected in source.
"""
import re
import unittest
from test_pass295_continuity import ROOT, SC

class SettlementChoices(unittest.TestCase):
    def test_choice_prompt_control(self):
        code = (SC / 'gaol.c').read_text()
        catalogue = (ROOT / 'games/tbs/text/en.po').read_text()
        choices = set(re.findall(r'Event_SetMessageId\((Msg\w+)\);\s*Event_OpenMessage\([^;]+;\s*(?:if\s*\()?Event_AskYesNoWithActorAnimation', code))
        self.assertTrue({'MsgWeyardGaolReportChoice', 'MsgWeyardBlackmereHomeChoice', 'MsgWeyardParishChoice', 'MsgWeyardVeilrestChoice', 'MsgWeyardMournhollowClerkChoice', 'MsgWeyardOssuaryGuardianChoice'} <= choices)
        for name in sorted(choices):
            with self.subTest(name=name):
                match = re.search(r'msgctxt "'+name+r'"\nmsgid "\d+"\nmsgstr "([^\n]+)"', catalogue)
                self.assertIsNotNone(match)
                self.assertTrue(match[1].endswith('{end_now}'), name)

if __name__ == '__main__':
    unittest.main()
