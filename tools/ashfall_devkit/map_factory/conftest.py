"""Share the historical-scope test helper with Map Factory tests."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'qa'))
sys.path.append(str(Path(__file__).resolve().parents[1]))      # environmentforge, atmosphere: a file run alone finds them too

# These tests try the map tool out on a sample town. The sample used to be the living Alderwatch, so every repair there broke them. It is now a copy that
# stands still (Alderwatch on 18 December 2026); the game's own towns are checked by the game's own tests.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mapfab
_path, _frozen = mapfab.viewer.Project.path, Path(__file__).resolve().parent / 'frozen'


def _still(self, rel):
    q = _frozen / str(rel).removeprefix('games/tbs/src/map/')
    return q if str(rel).startswith('games/tbs/src/map/') and q.is_file() else _path(self, rel)


mapfab.viewer.Project.path = _still
