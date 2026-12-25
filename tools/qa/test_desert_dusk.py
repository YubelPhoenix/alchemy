"""Night falls on the world map before the camp in the Lamakan Desert, and the camp never opens on daylight."""
import re
from pathlib import Path
S = Path(__file__).resolve().parents[2]/'games/tbs/src'
L = (S/'game/ashfall_lighting.c').read_text()
C = (S/'field/story_scenes.c').read_text()


def test_it_is_night_before_the_camp_is_seen():
    camp = C[C.index('void Camp_OnArrival(void) {'):]
    assert camp.index('Camp_Light(CAMP_NIGHT, 1)') < camp.index('Event_StartScreenTransitionFar()')


def test_dusk_starts_at_the_temple_and_is_full_at_the_desert():
    x, z = map(int, re.search(r'dx = x > (\d+).*?dz = z > (\d+)', L).groups()); assert (x, z) == (6888, 1828)      # where the desert lets out
    reach, step = int(re.search(r'd >= (\d+)u', L)[1]), int(re.search(r'\(96u - d\) / (\d+)u', L)[1])
    assert (reach-(1828-1736))//step == 0 and (reach-17)//step == 7                                                  # day at Lama Temple's door


def test_only_on_the_evening_the_camp_can_happen():
    body = L[L.index('AshfallDusk_Level'):L.index('AshfallDusk_Show')]; camp = C[C.index('void Camp_OnArrival'):][:900]
    for f in ('FLAG_LAMAKAN_CAMP', 'FLAG_KEGARE_TWIN_SEEN', 'FLAG_DARK_KEGARE_MET', 'FLAG_LAMAKAN_MANTICORE_BEATEN', 'FLAG_KALAY_REACHED'): assert f in body and f in camp
