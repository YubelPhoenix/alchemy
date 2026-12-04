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
    def test_pages(self): self.assertFalse(self.errors(r'a\nb\nc.{page_break}d\ne\nf.{end_wait}'))
    def test_name_budget(self): self.assertTrue(self.errors('x'*20+'{actor_name:0}{end_wait}'))
    def test_unknown(self): self.assertTrue(self.errors('x{unsupported_control}{end_wait}'))
    def test_rift_limit(self):
        self.assertTrue(audit(self.message('x'*28).replace('MsgWeyardTest','MsgDarkRiftPre065'))[3])
    def test_rift_post(self):
        self.assertFalse(audit(self.message('x'*27).replace('MsgWeyardTest','MsgDarkRiftPost006'))[3])
    def test_alderwatch_short_continuation_rejected(self):
        self.assertTrue(audit(self.message(r'That depends entirely\nupon whether they become\nan obstacle to{page_break}me.{end_wait}').replace('MsgWeyardTest','MsgAlderwatchTest'))[3])
    def test_alderwatch_complete_short_sentence_allowed(self):
        self.assertFalse(audit(self.message(r'That is all.{page_break}I see.{end_wait}').replace('MsgWeyardTest','MsgAlderwatchTest'))[3])
    def test_generic_npc_orphan_rejected(self):
        base = self.message('A complete sentence.{end_wait}')
        npc = self.message(r'We cannot leave until{page_break}morning.{end_wait}').replace('MsgWeyardTest','message').replace('12345','12346')
        self.assertTrue(any('short continuation' in e for e in audit(base+'\n'+npc)[3]))
    def test_nonstandard_tutorial_not_reformatted(self):
        base = self.message('A complete sentence.{end_wait}')
        helptext = self.message(r'We cannot leave until{page_break}morning.').replace('MsgWeyardTest','message').replace('12345','12346')
        self.assertFalse(audit(base+'\n'+helptext)[3])
    def test_named_npc_orphan_rejected(self):
        base = self.message('A complete sentence.{end_wait}')
        npc = self.message(r"{actor_name:3} wouldn't have stayed{page_break}otherwise.{end_wait}").replace('MsgWeyardTest','message').replace('12345','12346')
        self.assertTrue(any('short continuation' in e for e in audit(base+'\n'+npc)[3]))
    def test_named_complete_sentence_allowed(self):
        self.assertFalse(self.errors(r"{actor_name:3} is here.{page_break}Good.{end_wait}"))
    def test_style_orphan_rejected(self):
        self.assertTrue(self.errors(r"{text_effect:4}I didn't recognize{page_break}you!{end_wait}"))
    def test_escaped_quote_sentence_boundary(self):
        from dialogue_pagination import issues
        self.assertFalse(issues(r'He said \"Go.\"{page_break}I did.{end_wait}'))
    def test_transaction_not_assumed_dialogue(self):
        from dialogue_pagination import named_dialogue_issues
        self.assertFalse(named_dialogue_issues(r'Your {argument_item_name:1} is damaged,{page_break}so...{argument_signed_number} coin{plural_suffix}?{end_now}'))
    def test_empty(self): self.assertTrue(audit('')[3])
    def test_multiline_po(self): self.assertFalse(audit('msgctxt "MsgWeyardTest"\nmsgid "12345"\nmsgstr ""\n"Hello\\n"\n"World{end_wait}"\n')[3])

if __name__=='__main__': unittest.main()
