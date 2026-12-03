import unittest
from check_weyard_layout import audit

class LayoutTests(unittest.TestCase):
    def message(self, text):
        return f'msgctxt "MsgWeyardTest"\nmsgid "12345"\nmsgstr "{text}"\n'
    def errors(self,text):
        return audit(self.message(text))[3]
    def test_exact_limit(self): self.assertFalse(self.errors('x'*27+'{end_wait}'))
    def test_over_limit(self): self.assertTrue(self.errors('x'*28+'{end_wait}'))
    def test_space_and_punctuation(self): self.assertTrue(self.errors('x'*26+' .{end_wait}'))
    def test_three_rows(self): self.assertFalse(self.errors(r'a\nb\nc{end_wait}'))
    def test_four_rows(self): self.assertTrue(self.errors(r'a\nb\nc\nd{end_wait}'))
    def test_pages(self): self.assertFalse(self.errors(r'a\nb\nc{page_break}d\ne\nf{end_wait}'))
    def test_name_budget(self): self.assertTrue(self.errors('x'*20+'{actor_name:0}{end_wait}'))
    def test_unknown(self): self.assertTrue(self.errors('x{unsupported_control}{end_wait}'))
    def test_rift_limit(self):
        self.assertTrue(audit(self.message('x'*28).replace('MsgWeyardTest','MsgDarkRiftPre065'))[3])
    def test_rift_post(self):
        self.assertFalse(audit(self.message('x'*27).replace('MsgWeyardTest','MsgDarkRiftPost006'))[3])
    def test_empty(self): self.assertTrue(audit('')[3])
    def test_multiline_po(self): self.assertFalse(audit('msgctxt "MsgWeyardTest"\nmsgid "12345"\nmsgstr ""\n"Hello\\n"\n"World{end_wait}"\n')[3])

if __name__=='__main__': unittest.main()
