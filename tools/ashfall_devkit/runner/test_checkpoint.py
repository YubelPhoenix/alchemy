import tempfile
import unittest
from pathlib import Path
from checkpoint import capture_files, validate_files

class CheckpointTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.slot = self.root / 'qa.ss1'; self.slot.write_bytes(b'state')
        self.save = self.root / 'qa.sav'; self.save.write_bytes(b'cart')
        self.report = dict(rom_sha256='rom', elf_sha256='elf', evidence={'start':'diagnostic'}, start={'mode':'diagnostic'})
    def capture(self):
        return capture_files(self.root, 'opening', self.slot, self.save, self.report, {'scene':8}, {'scene':8})
    def test_roundtrip(self):
        result = validate_files(self.capture(), 'rom', 'elf')
        self.assertEqual(result['state_path'].read_bytes(), b'state')
        self.assertEqual(result['manifest']['source_start']['mode'], 'diagnostic')
    def test_wrong_rom(self):
        with self.assertRaisesRegex(ValueError, 'ROM/ELF'): validate_files(self.capture(), 'wrong', 'elf')
    def test_corruption(self):
        p=self.capture(); (p.parent/'state.ss1').write_bytes(b'bad')
        with self.assertRaisesRegex(ValueError, 'integrity'): validate_files(p, 'rom', 'elf')
    def test_missing_slot(self):
        self.slot.unlink()
        with self.assertRaisesRegex(ValueError, 'did not write'): self.capture()
    def test_name(self):
        with self.assertRaisesRegex(ValueError,'name'): capture_files(self.root, '../escape', self.slot, self.save, self.report, {}, {})
    def test_no_overwrite(self):
        self.capture()
        with self.assertRaises(FileExistsError): self.capture()
