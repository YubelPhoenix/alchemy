import struct
import unittest
from tools.qa.actor_budget import inspect_table


def rows(*sprites):
    return b''.join(struct.pack('<h22x', s) for s in sprites)


class ActorBudgetTests(unittest.TestCase):
    def check(self, *sprites):
        return inspect_table(rows(*sprites), 8, 66, 64, 24)

    def test_party_rows_do_not_advance_placed_id(self):
        r = self.check(0, 7, 8, 42, -1)
        self.assertEqual((r['placed'], r['party_rows'], r['logical_free']), (2, 2, 56))

    def test_warn_before_object_pool_is_full(self):
        r = self.check(*([8] * 48), -1)
        self.assertEqual((r['status'], r['conservative_pool_free']), ('warning', 8))

    def test_logical_overflow_is_error(self):
        self.assertEqual(self.check(*([8] * 59), -1)['status'], 'error')

    def test_stop_at_first_terminator(self):
        r = self.check(8, -1, 1, -1)
        self.assertEqual((r['placed'], r['trailing_rows']), (1, 2))

    def test_malformed_tables(self):
        for raw in (b'', b'\xff', rows(1, 2), rows(-2, -1)):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                inspect_table(raw, 8, 66, 64, 24)


if __name__ == '__main__':
    unittest.main()
