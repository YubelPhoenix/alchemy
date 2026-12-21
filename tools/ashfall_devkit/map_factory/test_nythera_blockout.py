"""Nythera blockout and the composition benchmark: static checks, no game file is written."""
import sys
from pathlib import Path
import pytest
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / 'qa/map_graphics'), str(HERE.parents[1] / 'qa/collision')]
import nythera_blockout as nb, composition_bench as bench, tla_moonlight, viewer, sim


@pytest.fixture(scope='module')
def built():
    cv, plan = nb.build(); art = nb.render(cv)
    return cv, plan, art, bench.play_area(nb.as_map(cv, art), [tuple(plan['entry'])])


def drawn(words, tile):
    """Which of a metatile's 256 pixels are painted."""
    out = set()
    for k, e in enumerate(words):
        if e:
            out |= {(k % 2 * 8 + i % 8, k // 2 * 8 + i // 8) for i, v in enumerate(tile(e)) if v}
    return out


def test_every_building_keeps_every_pixel(built):
    """The eaves, signs and chimneys the author found missing: each source pixel of a hut must be painted."""
    cv, plan, _, _ = built; village = tla_moonlight.load(54); comp = cv.comp
    def mine(e):
        e = comp.final_word(e); t = comp.tiles[e & 1023]
        return [t[(7 - j if e & 2048 else j) * 8 + (7 - i if e & 1024 else i)] for j in range(8) for i in range(8)]
    sign = {(9, 21), (10, 21)}; neighbours = {(12, 21), (12, 22), (20, 19)}
    for name, ((sx, sy, w, h), (dx, dy), _) in nb.BUILDINGS.items():
        for yy in range(h):
            for xx in range(w):
                cell = (sx + xx, sy + yy)
                if cell in neighbours:
                    continue
                want = set()
                for li in ((1,) if cell in sign else (1, 2)):
                    want |= drawn(tla_moonlight.metatile(village, li, *cell), lambda e: viewer.tile_pixels(village['art'], village['header'][7 + li] * 512 + (e & 1023), e))
                assert want <= drawn(cv.cells[1][dy + yy][dx + xx], mine) | drawn(cv.cells[2][dy + yy][dx + xx], mine), (name, cell)


def test_budget_and_reach(built):
    _, plan, _, play = built
    assert plan['report']['tiles'] <= 1024 and plan['report']['palette_rows'] <= 14 and plan['report']['unresolved_tile_words'] == 0
    assert all(tuple(c) in play for c in plan['targets'].values())
    assert len(play) == plan['reachable_cells']                       # the planner and the native model agree


def test_only_the_exit_leaves_the_map_and_water_is_crossed_by_bridge(built):
    cv, plan, art, play = built
    assert {c for c in play if c[0] in (0, nb.W - 1) or c[1] in (0, nb.H - 1)} == set(nb.EXIT)
    decks = set(map(tuple, plan['bridges'])); m = nb.as_map(cv, art)
    for x, y in decks:                                                 # no stepping off a deck's side into the river
        if nb.RIVER - 5 < x < nb.RIVER - 1:
            assert not sim.edge(m, x, y, 'N') and not sim.edge(m, x, y, 'S')


def test_first_meeting_has_its_stage_and_cannot_be_walked_round(built):
    cv, plan, art, play = built
    ground = {(x, nb.ground_row(x, y)) for x, y in nb.STAGE if nb.level(x, y)[1] == 'ground'}
    assert ground <= play                                              # every cell of the stage is open ground
    assert bench.largest_square({(x, y) for x, y in nb.STAGE if y >= 46}) >= 6
    assert not any(any(cv.cells[2][y][x]) for x, y in nb.STAGE if nb.level(x, y)[1] == 'ground' and y >= 46)
    stair = {(x + c, lip + hi // 2 - 1 + k) for x, lip, hi, lo in nb.STAIRS if lo == nb.D for c in (0, 1) for k in range(3)}
    below = bench.play_area(_Without(nb.as_map(cv, art), stair), [tuple(plan['entry'])])
    assert all(cv.shape[c][1] == nb.D for c in below)                  # without the stair nobody leaves the forecourt


class _Without:
    """A map with some cells closed."""
    def __init__(self, m, shut):
        cells = list(m.cells); self.__dict__.update(m.__dict__)
        for x, y in shut:
            cells[y * 128 + x] = (0, 255, 0)
        self.cells = cells; self.d = dict(m.d, cells=cells); self._m = m
    def cell(self, x, y):
        return type(self._m).cell(self, x, y)
    def actor_cell(self, *a):
        return type(self._m).actor_cell(self, *a)
    def in_bounds(self, *a):
        return type(self._m).in_bounds(self, *a)


def test_blockout_refuses_the_game_tree():
    with pytest.raises(SystemExit):
        nb.main(["--out", str(nb.mapfab.ROOT / "games/tbs/src/map/fab_moonlightvillage")])


def test_benchmark_flags_only_the_side_worth_a_look():
    assert bench.place(5, [1, 9], 'low') == '' and bench.place(0, [1, 9], 'low') == 'low!' and bench.place(10, [1, 9], 'low') == 'high'


def test_benchmark_reads_entrances_and_squares():
    assert (14, 29) in bench.entrances('Lunpa')                        # LUNPA_FROM_WORLD_MAP, through Lunpa's macro
    assert bench.largest_square({(x, y) for x in range(4) for y in range(3)}) == 3


def test_first_meeting_plan_walks_only_open_ground(built):
    import json, nythera_storyboard as ns
    cv, _, art, _ = built; plan = json.loads(ns.PLAN.read_text()); m = nb.as_map(cv, art)
    assert ns.check(m, plan) == []
    plan['beats'][0]['to'] = [8, 792]                                  # into the west wall
    assert ns.check(m, plan)


def test_nothing_underfoot_or_behind_is_drawn_over_a_person(built):
    """December 15: Isaac lost his body on the entrance stair, because stair stones, bridge decks and walls sat on the front layer."""
    cv, *_ = built
    for sx, lip, hi, _ in nb.STAIRS:
        lip = lip if lip is not None else next(l for h, l in nb.LIPS[sx] if h == hi)
        for x in (sx, sx + 1):
            assert not any(any(cv.cells[2][lip + 1 + k][x]) for k in range(3)), ('stair', x, lip)
        assert any(cv.cells[1][lip + 3][sx])                           # the last step's stones, still there
    for y in nb.BRIDGES.values():
        for x in range(nb.RIVER - 6, nb.RIVER + 1):
            assert any(cv.cells[1][y + 2][x]) and not any(cv.cells[2][y + 2][x]), ('deck', x, y)
    for name, (x, y) in nb.doors().items():                            # the wall behind whoever stands at a door
        row = y if name == 'meeting_house' else y - 1
        assert not any(cv.cells[2][row][x]), name


def test_all_open_cells_connected_in_both_directions(built):
    cv, plan, art, play = built
    assert play == set(cv.shape) - cv.blocked
    m = nb.as_map(cv, art)
    for x, z in play:
        for direction, (_, dx, dz) in sim.CARD.items():
            if (x + dx, z + dz) in play:
                opposite = {'N': 'S', 'S': 'N', 'E': 'W', 'W': 'E'}[direction]
                assert sim.edge(m, x, z, direction) == sim.edge(m, x + dx, z + dz, opposite)
