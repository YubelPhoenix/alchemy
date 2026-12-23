"""What the author sees: nobody vanishes inside a building, nobody stands behind what is behind him (R664, tools/qa/eyecheck.py)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import eyecheck as e, viewer
import pytest
P = viewer.Project(str(e.ROOT)); S = e.silhouette(); ROW = {r[0]: i for i, r in reversed(list(enumerate(P.rows)))}
OUT = ['Field_Alderwatch_Exterior', 'Field_EditorNorthroadWaystation', 'Field_FabPortVeylan', 'Field_FabMoonlightVillage', 'Field_FabEldermere', 'Field_FabCaerVareth', 'Field_EditorBlackmere', 'Field_EditorMournhollow', 'Field_EditorVeilrestExterior']
@pytest.mark.parametrize('n', OUT)
def test_nobody_vanishes_and_every_door_shows_him_whole(n):
    d = P.load(ROW[n]); ok = e.reached(d, n); assert [q[:2] for q in e.covered(d, S, ok, whole=True)] == ([(29, 29)] if 'Alderwatch' in n else [])       # one square behind a chimney joins two lawns
    assert not [q for q in e.covered(d, S, ok, least=40) if 0 < e.cell(d, 0, *q[:2])[1] < 100]
@pytest.mark.parametrize('n', ['Field_FabRiftArchive', 'Field_FabRiftFractured', 'Field_FabHarbourMercy', 'Field_FabNytheraAccess', 'Field_FabNytheraReflection', 'Field_FabNytheraSpillway', 'Field_FabNytheraReceiver'])
def test_what_stands_behind_him_never_covers_him(n):
    d = P.load(ROW[n]); assert e.covered(d, S, e.reached(d, n), least=40) == []
def test_the_paths_drawn_along_the_cliffs_are_open():
    """Caer Vareth's whole promenade and Veilrest's cliff paths were blocked, square after square"""
    for n, L in (('Field_FabCaerVareth', [(x, 23) for x in range(1, 51)]), ('Field_EditorVeilrestExterior', [(16, 13), (17, 13), (18, 13), *((x, 14) for x in range(21, 28)), (7, 16), (8, 16), (9, 16), (12, 16)]), ('Field_FabEldermere', [(7, 19), (16, 19), (18, 19), (22, 19)])):
        d = P.load(ROW[n]); ok = e.reached(d, n); assert all(c in ok for c in L), n
