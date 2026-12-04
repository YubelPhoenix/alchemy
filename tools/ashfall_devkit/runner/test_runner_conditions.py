"""Read-only runner condition regression tests; not emulator evidence."""
import unittest
from ashfall_runner import Run, Fail, active_field_voice, inventory_quantity

class FacingCondition(unittest.TestCase):
    def test_exact_native_facing(self):
        run = object.__new__(Run)
        self.assertEqual(run.check({'facing': 0x8000}, {'facing': 0x8000}), [])
        self.assertTrue(run.check({'facing': 0x8000}, {'facing': 0xc000}))
        self.assertTrue(run.check({'facing': 0x8000}, {'facing': None}))

class VoiceCondition(unittest.TestCase):
    def test_exact_voice(self):
        run = object.__new__(Run)
        self.assertEqual(run.check({'voice_sound': 268}, {'voice_sound': 268}), [])
        self.assertTrue(run.check({'voice_sound': 268}, {'voice_sound': 272}))
        self.assertTrue(run.check({'voice_sound': 268}, {'voice_sound': None}))

    def test_live_window_only(self):
        class Memory:
            def __init__(self): self.data = {}
            def put(self, address, value, size):
                self.data.update((address+i,b) for i,b in enumerate(value.to_bytes(size,'little')))
            def read(self, address, size):
                return bytes(self.data.get(address+i,0) for i in range(size))
        g = Memory(); fw=0x02001000; work=0x02003000; w=work+0x500
        symbols={'gWindowWork':0x03001e8c}
        g.put(fw+0x1f8,w,4); g.put(symbols['gWindowWork'],work,4)
        g.put(work+0x12f4,260,2)
        self.assertIsNone(active_field_voice(g,symbols,fw))
        g.put(w+22,1,2)
        self.assertEqual(active_field_voice(g,symbols,fw),260)
        g.put(work+0x12f4,0,2)
        self.assertEqual(active_field_voice(g,symbols,fw),0)
        # Field message pointer is not assigned until typing finishes.
        g.put(fw+0x1f8,0,4)
        self.assertIsNone(active_field_voice(g,symbols,fw))
        g.put(work+0x620,w,4)
        self.assertEqual(active_field_voice(g,symbols,fw),0)
        g.put(work+0x620,0x02002000,4)
        self.assertIsNone(active_field_voice(g,symbols,fw))
        g.put(symbols['gWindowWork'],0x0203ffff,4)
        self.assertIsNone(active_field_voice(g,symbols,fw))
        self.assertIsNone(active_field_voice(g,symbols,0))

class InventoryCondition(unittest.TestCase):
    def test_quantity_and_equipment_bits(self):
        self.assertEqual(inventory_quantity([0, 0xba, 0xba | 0x200 | 0x400 | (4 << 11), 0xbb], 0xba), 6)
        self.assertEqual(inventory_quantity([0, 0xbb], 0xba), 0)
        with self.assertRaises(ValueError): inventory_quantity([0], 0)
    def test_count_requires_exact_quantity(self):
        run = object.__new__(Run)
        run.item_count = lambda item: 1 if item == 0xba else 0
        self.assertEqual(run.check({'item_count': {'0xba': 1}}, {'scene': 1}), [])
        self.assertTrue(run.check({'item_count': {'0xba': 2}}, {'scene': 1}))

class DialogueAdvance(unittest.TestCase):
    def test_last_press_can_close_window(self):
        from types import SimpleNamespace
        r = object.__new__(Run); r.rep = {'steps': []}; inputs = []
        r.dialogue_open = lambda: len(inputs) < 2
        r.s = SimpleNamespace(press=lambda key, wait, hold: inputs.append((key, wait, hold)))
        r.step(0, {'free': True, 'max': 2, 'hold': 0.35, 'wait': 1.2})
        self.assertEqual(inputs, [('A', 1.2, 0.35)] * 2)
        self.assertEqual(r.rep['steps'][0]['presses'], 2)
    def test_open_window_still_fails_after_limit(self):
        from types import SimpleNamespace
        r = object.__new__(Run); r.rep = {'steps': []}; r.dialogue_open = lambda: True
        r.s = SimpleNamespace(press=lambda *a, **k: None)
        with self.assertRaisesRegex(Fail, 'dialogue still open'):
            r.step(0, {'free': True, 'max': 1})

class RockStateCondition(unittest.TestCase):
    def test_exact_native_rock_state(self):
        run = object.__new__(Run)
        run.altmiller_rock_state = lambda: dict(rounds=1, phase=2, chosen=3)
        self.assertEqual(run.check({'altmiller_rock_state': {'rounds': 1, 'phase': 2}}, {'scene': 1}), [])
        self.assertTrue(run.check({'altmiller_rock_state': {'rounds': 0}}, {'scene': 1}))
        with self.assertRaises(Fail): run.check({'altmiller_rock_state': {'unknown': 1}}, {'scene': 1})

if __name__ == '__main__':
    unittest.main()
