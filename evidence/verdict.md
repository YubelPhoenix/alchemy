# Battle motion verdict

**FAIL**: 15 of 30 checks

| check | result | measured |
|---|---|---|
| heart capture complete | pass | heart-reference/summary.json |
| aja capture complete | FAIL | 7 of 8 rounds |
| entry: idle, no rear frame | pass | poses [0, 10, 12, 14, 16, 18, 20, 22, 24, 26, 0, 10]..., rear [] |
| entry: party sprites intact | FAIL | {'0': 1, '1': 1, '2': 1, '3': 2} |
| Attack: approaches | FAIL | 0 spans, none moving |
| Terra Strike: no overshoot | pass | travelled 0.75 of the way, 41.8 px short |
| Terra Strike: back on her spot, idle | FAIL | {'pose': 2, 'frame': 4, 'at_anchor': False} |
| Terra Strike: party sprites intact | FAIL | {'3': 1} |
| Terra Strike: rear frame only as the back of the strike | pass | [] |
| Cyclone Slash: no overshoot | pass | travelled 0.75 of the way, 40.2 px short |
| Cyclone Slash: back on her spot, idle | FAIL | {'pose': 2, 'frame': 4, 'at_anchor': False} |
| Cyclone Slash: party sprites intact | pass | {} |
| Cyclone Slash: rear frame only as the back of the strike | pass | [] |
| Barrage: no overshoot | pass | travelled 0.75 of the way, 40.2 px short |
| Barrage: back on her spot, idle | FAIL | {'pose': 2, 'frame': 4, 'at_anchor': False} |
| Barrage: party sprites intact | FAIL | {'2': 1} |
| Barrage: rear frame only as the back of the strike | pass | [] |
| Brute Force: no overshoot | pass | travelled 0.75 of the way, 40.2 px short |
| Brute Force: back on her spot, idle | FAIL | {'pose': 2, 'frame': 4, 'at_anchor': False} |
| Brute Force: party sprites intact | FAIL | {'2': 1137} |
| Brute Force: rear frame only as the back of the strike | pass | [] |
| Onslaught: no overshoot | pass | travelled 0.715 of the way, 48.1 px short |
| Onslaught: back on her spot, idle | FAIL | {'pose': 2, 'frame': 5, 'at_anchor': False} |
| Onslaught: party sprites intact | FAIL | {'1': 2} |
| Onslaught: rear frame only as the back of the strike | pass | [] |
| Swift Strike: no overshoot | pass | travelled 0.717 of the way, 49.4 px short |
| Swift Strike: back on her spot, idle | FAIL | {'pose': 2, 'frame': 5, 'at_anchor': False} |
| Swift Strike: party sprites intact | FAIL | {'0': 2} |
| Swift Strike: rear frame only as the back of the strike | pass | [] |
| Stand Ready: stays in place | FAIL | 1 spans, 1 moving |

- Heart: 1 attacks, approach 1 frames, travels 0.75 of the way
