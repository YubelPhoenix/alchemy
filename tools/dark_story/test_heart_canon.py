import unittest
from check_heart_canon import check
class CanonTests(unittest.TestCase):
    expected={'MsgDarkHeartExample':{'id':'12','text':r'You have his face.\n{end_wait}'}}
    sample='msgctxt "MsgDarkHeartExample"\nmsgid "12"\nmsgstr "You have his face.\\n{end_wait}"'
    def test_unchanged(self): self.assertEqual(check(self.sample,self.expected),[])
    def test_changed_text(self): self.assertTrue(check(self.sample.replace('his','her'),self.expected))
    def test_changed_id(self): self.assertTrue(check(self.sample.replace('"12"','"13"'),self.expected))
    def test_missing(self): self.assertTrue(check('',self.expected))
    def test_duplicate(self): self.assertTrue(check(self.sample+'\n\n'+self.sample,self.expected))
    def test_new_message(self): self.assertEqual(check(self.sample+'\n\nmsgctxt "MsgNew"\nmsgid "13"\nmsgstr "New"',self.expected),[])
    def test_po_format(self): self.assertEqual(check(self.sample.replace('msgstr "You','msgstr ""\n"You'),self.expected),[])
if __name__=='__main__': unittest.main()
