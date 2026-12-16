import json, sys, tempfile, unittest
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import alloc_manifest as am
PO = ''.join(f'msgctxt "C{i}"\nmsgid "{i:05d}"\nmsgstr ""\n\n' for i in range(3))
def tree(flags='#define FLAG_X 0xa20\n', src='', mus='#define MUS_A 1\n', po=PO):
    t = Path(tempfile.mkdtemp()); (t/'games/tbs/include').mkdir(parents=True); (t/'games/tbs/text').mkdir(parents=True); (t/'games/tbs/src').mkdir(parents=True)
    (t/'games/tbs/include/flags.h').write_text(flags); (t/'games/tbs/include/songs.h').write_text(mus); (t/'games/tbs/text/en.po').write_text(po)
    if src: (t/'games/tbs/src/x.c').write_text(src)
    return t
def reg(**kw):
    p = Path(tempfile.mkdtemp())/'r.json'; d = {'allocations': {}}; d.update(kw); p.write_text(json.dumps(d)); return str(p)
def run(t, r=None, others=()):
    e, w, i = am.check(t, r or reg(), others); return e, w
class Orig(unittest.TestCase):                      # my original eight, ported to the shared scanner/schema
    def test_clean(self): self.assertEqual(run(tree())[0], [])
    def test_named_overflow(self): self.assertTrue(run(tree('#define FLAG_X 0x1020\n'))[0])
    def test_retired_named(self): self.assertTrue(run(tree('#define FLAG_X 0xa03\n'))[0])
    def test_dup_music(self): self.assertTrue(run(tree(mus='#define MUS_A 1\n#define MUS_B 1\n'))[0])
    def test_msg_gap(self): self.assertTrue(run(tree(po=PO.replace('00001', '00005')))[0])
    def test_cross_branch_name_conflict(self): self.assertTrue(run(tree('#define FLAG_A 0xa20\n'), others=[tree('#define FLAG_B 0xa20\n')])[0])
    def test_reservation_collides_with_used(self): self.assertTrue(run(tree(), reg(allocations={'0xa20': {'name': 'FLAG_Y', 'owner': 'G'}}))[0])
    def test_missing_input_fails_closed(self):
        t = tree(); (t/'games/tbs/include/songs.h').unlink(); self.assertTrue(run(t)[0])
class Gpt(unittest.TestCase):                       # the eight gaps GPT listed
    def test1_duplicate_message_ids_not_overwritten(self): self.assertTrue(any('duplicate message ids' in x for x in run(tree(po=PO + 'msgctxt "Dup"\nmsgid "00001"\nmsgstr ""\n\n'))[0]))
    def test2_overlapping_reservations(self): self.assertTrue(any('overlap' in x for x in run(tree(), reg(ranges=[{'first': '0xa40', 'last': '0xa45', 'owner': 'A'}, {'first': '0xa44', 'last': '0xa48', 'owner': 'B'}]))[0]))
    def test3_reservation_exceeds_12_bits(self): self.assertTrue(any('0xfff' in x or '12-bit' in x for x in run(tree(), reg(ranges=[{'first': '0xff0', 'last': '0x1010', 'owner': 'A'}]))[0]))
    def test4_reservation_covers_retired(self): self.assertTrue(any('retired' in x for x in run(tree(), reg(allocations={'0xa03': {'name': 'FLAG_R', 'owner': 'A'}}))[0]))
    def test5_missing_other_tree_fails(self): self.assertTrue(any('missing' in x for x in run(tree(), others=['/nonexistent/tree'])[0]))
    def test6_retired_bare_is_error(self): self.assertTrue(run(tree(src='void f(){ GameFlag_Set(0xa03); }'))[0])
    def test7_bare_over_12_bits_is_error(self): self.assertTrue(run(tree(src='void f(){ GameFlag_Set(0x1abc); }'))[0])
    def test8_named_vs_unnamed_cross_branch(self):
        a = tree(src='void f(){ GameFlag_Set(0xa77); }'); b = tree('#define FLAG_NEW 0xa77\n')
        self.assertTrue(any('cross-branch' in x for x in run(a, others=[b])[0]))
        self.assertTrue(any('cross-branch' in x for x in run(b, others=[a])[0]))
        ok = reg(ownership_mappings={'0xa77': {'name': 'FLAG_NEW', 'reviewed_by': 'x'}}, existing_unnamed={'0xa77': {}})
        self.assertFalse(any('cross-branch' in x for x in run(a, ok, others=[b])[0]))
class Bypass(unittest.TestCase):
    def test_registry_cannot_be_omitted(self):
        self.assertTrue(any('cannot be omitted' in x for x in am.check(tree(), None, ())[0]))
    def test_existing_unnamed_not_a_collision_but_unrecorded_in_zone_is_error(self):
        t = tree(src='void f(){ GameFlag_Set(0x84d); }'); e, w = run(t); self.assertEqual(e, []); self.assertTrue(w)
        e2, _ = run(t, reg(existing_unnamed={'0x84d': {'status': 'vanilla'}})); self.assertEqual(e2, [])
        self.assertTrue(run(tree(src='void f(){ GameFlag_Set(0xa50); }'))[0])
    def test_reservation_overlapping_recorded_existing_use(self): self.assertTrue(run(tree(), reg(allocations={'0xa50': {'name': 'F', 'owner': 'A'}}, existing_unnamed={'0xa50': {}}))[0])
class Registered(unittest.TestCase):
    def own(self, name, id):
        return reg(allocations={id: {'name': name, 'owner': 'Ashfall', 'state': 'registered'}})
    def test_exact_registered_source(self):
        self.assertEqual(run(tree(), self.own('FLAG_X', '0xa20'))[0], [])
    def test_missing_or_moved_owner(self):
        self.assertTrue(any('REGISTERED_MISMATCH' in x for x in run(tree(), self.own('FLAG_X', '0xa21'))[0]))
    def test_same_name_reserved_not_registered(self):
        self.assertTrue(any('collides' in x for x in run(tree(), reg(allocations={'0xa20': {'name': 'FLAG_X', 'owner': 'A'}}))[0]))
    def test_exact_legacy_registered(self):
        self.assertEqual(run(tree('#define FLAG_DARK_MENARDI_DUEL_DONE 0x888\n'), self.own('FLAG_DARK_MENARDI_DUEL_DONE', '0x888'))[0], [])
    def test_other_legacy_not_allowed(self):
        self.assertTrue(any('outside' in x for x in run(tree('#define FLAG_X 0x888\n'), self.own('FLAG_X', '0x888'))[0]))
    def test_legacy_reservation_not_allowed(self):
        self.assertTrue(any('outside' in x for x in run(tree('#define FLAG_DARK_MENARDI_DUEL_DONE 0x888\n'), reg(allocations={'0x888': {'name': 'FLAG_DARK_MENARDI_DUEL_DONE', 'owner': 'A'}}))[0]))
    def test_retired_watcher_cannot_be_registered(self):
        e = run(tree('#define FLAG_DARK_WATCHER_VAULT 0x885\n'), self.own('FLAG_DARK_WATCHER_VAULT', '0x885'))[0]
        self.assertTrue(any('retired' in x for x in e))
    def test_range_cannot_overlap_owned(self):
        r = reg(allocations={'0xa20': {'name': 'FLAG_X', 'owner': 'A', 'state': 'registered'}}, ranges=[{'first': '0xa20', 'last': '0xa21', 'owner': 'A'}])
        self.assertTrue(any('overlap' in x for x in run(tree(), r)[0]))
    def test_named_legacy_literal_review(self):
        r = reg(existing_unnamed={'0x9a6': {'status':'named'}}, ownership_mappings={'0x9a6': {'name':'FLAG_LEGACY', 'reviewed_by':'review'}})
        e,w=run(tree('#define FLAG_LEGACY 0x9a6\n'), r)
        self.assertEqual(e, [])
        self.assertFalse(any('stale record' in x for x in w))
if __name__ == '__main__': unittest.main()
