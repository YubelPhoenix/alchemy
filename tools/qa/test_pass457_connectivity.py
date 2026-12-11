"""Pass457 regression: compact settlement tables and symbolic Rift exit triggers."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import connectivity_validator as cv

def test_compact_settlements_and_symbolic_rift():
    scenes=cv.parse_scenes()
    exits, entrances, triggers, _=cv.parse_tables(cv.sources(),cv.parse_exit_names(),set(scenes))
    for name in ('ForsakenParish','Veilrest'):
        assert set(entrances[name]) == set(range(1,7))
        assert set(triggers[name]) == {(str(i),i) for i in range(1,7)}
    assert set(triggers['UmbralCauseway']) == {('UMBRAL_CAUSEWAY_TO_FOUNTAIN',1),('UMBRAL_CAUSEWAY_TO_THRONE',2)}
    assert set(entrances['UmbralMaze']) == set(range(5))
    assert ('EDITOR_MAZE_TO_HARMEL_WEST',4) in triggers['UmbralMaze']
    assert ('EDITOR_MAZE_TO_HARMEL_EAST',5) in triggers['UmbralMaze']
    for name in ('UmbralThrone','UmbralFountain','UmbralMaze','UmbralMemory','UmbralCauseway','UmbralBeacon','UmbralCrossbone','UmbralRitual'):
        assert entrances[name] and triggers[name], name
