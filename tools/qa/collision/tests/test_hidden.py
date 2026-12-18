"""Nobody's head goes behind the wall at their back (tools/qa/collision/hidden.py)."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'tools/qa/collision'))
import hidden  # noqa: E402

LAYERS = """FabGaolDetention FabGaolServiceLower EditorGaolWard EditorGaolArchive EditorGaolIntake FabDunrathCitadelF1 FabDunrathCitadelF2 FabDunrathCitadelF3
EditorKalaySurveyCavern EditorKalaySurveyAncientChamber EditorKalaySurveyRiftGolemSanctuary FabRiftNexus""".split()
CELLS = 'FabRiftArchive FabObservatoryAscent FabMoonlightMeeting FabRiftFractured FabHollowRootsF1 FabHollowRootsF2 FabPortVeylan'.split()


class Hidden(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.P = hidden.viewer.Project(ROOT); cls.row = {r[0]: i for i, r in enumerate(cls.P.rows)}

    def walls(self, d): return sum(q[0] == 'wall' for q in hidden.scan(d))

    def test_repaired_maps_are_clean(self):
        for n in LAYERS + CELLS:
            with self.subTest(n): self.assertEqual(self.walls(self.P.load(self.row['Field_' + n])), 0)

    def test_no_ashfall_map_gets_worse(self):
        """Every map, new ones included: the few left are treetops and lamps a person may stand behind (reviewed December 16 2026)."""
        known = dict(EditorNorthroadWaystation=9, EditorParishExterior=5, FabEldermereIn04=3, FabMoonlightVillage=2, FabEldermereIn02=1, FabEldermereIn03=1, VeilrestKitchen=1, FabCaerVareth=1,
                     EditorKalaySurveyExcavationOriginal=1, EditorMournhollow=1, ParishMenderHome=1, ParishPantry=1)
        for n, row in self.row.items():
            n = n.replace('Field_', '', 1)
            if n.startswith('Map') and n[3:].isdigit(): continue
            with self.subTest(n): self.assertLessEqual(self.walls(self.P.load(row)), known.get(n, 0))

    def test_the_old_layers_are_caught(self):
        d = self.P.load(self.row['Field_FabGaolDetention']); d = dict(d, header=list(d['header'])); d['header'][5:7] = [1, 1]
        self.assertGreater(self.walls(d), 100)

    def test_layer_repair_keeps_the_picture(self):
        for n in LAYERS:
            row = self.row['Field_' + n]; d = self.P.load(row); e = dict(d, header=list(d['header'])); e['header'][5:7] = [1, 1]
            with self.subTest(n): self.assertEqual(self.P.render_detailed(row, scene_data=d)[0].tobytes(), self.P.render_detailed(row, scene_data=e)[0].tobytes())


if __name__ == '__main__': unittest.main()
