"""State packer: strips reproduce every mechanism state exactly."""
import random
import statepack


def test_pack_and_replay_reproduce_every_state():
    W, H = 8, 6
    rng = random.Random(1)
    base = [[(rng.randrange(50), 0, 0) for _ in range(W * H)] for _ in range(3)]
    states = [base]
    for _ in range(3):
        nxt = [list(l) for l in states[-1]]
        for _ in range(9):
            nxt[rng.randrange(3)][rng.randrange(W * H)] = (rng.randrange(50, 90), rng.choice((0, 255)), 0)
        states.append(nxt)
    spare, strips = statepack.pack(states, W, H)
    assert statepack.verify(states, spare, strips, W, H) == []
    assert all(x >= 2 * W for x, _ in spare)                       # never inside a layer window
    assert len(strips) == 3


def test_strips_c_is_gaol_strip_tables():
    text = statepack.strips_c(['sA'], [[(64, 0, 3, 5, 7)]])
    assert 'static const struct GaolStrip sA[] = {' in text and '{64, 0, 3, 5, 7},' in text and '{-1, 0, 0, 0, 0}' in text
