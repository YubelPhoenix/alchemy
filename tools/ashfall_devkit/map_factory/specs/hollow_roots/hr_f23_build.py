"""Hollow Roots floors 2 and 3: Tret Tree rooms (each once), side by side in one map per floor, their native doors
renumbered as this floor's exits. Exits between rooms of one floor lead to another entrance of the same scene, as
the Tret Tree's rooms are joined by its own exits.

Floor 2 (HollowRootsSluices): C (from floor 1), D (its floor hole drops to floor 3), A (dead end: 2C, the rot).
Floor 3 (HollowRootsHeart): E (arrival from the hole; the guardian's arena), F, B (the heart of the roots).
Room trigger ids are map_046's; positions in room-local cells are in the comments."""
import json, sys
out = sys.argv[1]
# floor 2: C at x 0, D at x 20, A at x 41 (room prefabs are 20, 21, 21 wide)
F2 = dict(id='hr_f2', label='HollowRootsF2',
          note='Hollow Roots floor 2: Tret Tree rooms C, D, A (TBS map_046), each used once (Pascal\'s choice), '
               'native doors renumbered: 1 C west (to floor 1), 2 C east (to D), 3 D east (to C), 4 D south (to A), '
               '5 D floor hole (to floor 3), 6 A top (to D). Puzzles are events (quest_gen).',
          library='hollow_roots_in', tileset='map_046', size=[62, 17], seed=21,
          sections=[dict(name='rooms', ops=[
              dict(op='place', prefab='room_c', at=[0, 0], triggers={'2': 1, '3': 2}),     # 2 (0,9) west, 3 (16,9) east
              dict(op='place', prefab='room_d', at=[20, 0], triggers={'5': 3, '4': 4, '100': 5}),  # 5 (18,9) east, 4 (10,16) south, 100 (10,7) hole
              dict(op='place', prefab='room_a', at=[41, 0], triggers={'40': 6})] + [         # 40 (9..11,5) top
              dict(op='overlay', prefab=p, at=at) for p, at in [
                  ('vine_hang', [5, 1]), ('vine_creep', [24, 10]), ('vine_low', [32, 11]), ('vine_hang', [53, 2])]])])
# floor 3: E at x 0, F at x 21, B at x 41
F3 = dict(id='hr_f3', label='HollowRootsF3',
          note='Hollow Roots floor 3: Tret Tree rooms E, F, B (TBS map_046), each used once, native doors renumbered: '
               '1 E west (back up to floor 2), 2 E south (to F), 3 F west (to E), 4 F east (to B), 5 B south (to F). '
               'Arrival from floor 2\'s hole is entrance 1 in E (the guardian\'s arena).',
          library='hollow_roots_in', tileset='map_046', size=[62, 17], seed=31,
          sections=[dict(name='rooms', ops=[
              dict(op='place', prefab='room_e', at=[0, 0], triggers={'6': 1, '7': 2}),     # 6 (1,9) west, 7 (9,16) south
              dict(op='place', prefab='room_f', at=[21, 0], triggers={'8': 3, '9': 4}),    # 8 (0,9) west, 9 (16,9) east
              dict(op='place', prefab='room_b', at=[41, 0], triggers={'1': 5})] + [         # 1 (9,16) south
              dict(op='overlay', prefab=p, at=at) for p, at in [
                  ('vine_hang', [4, 3]), ('vine_creep', [10, 12]), ('vine_hang', [30, 2]), ('vine_low', [45, 11])]])])
json.dump(F2, open(out + '/hr_f2.json', 'w'), indent=1); json.dump(F3, open(out + '/hr_f3.json', 'w'), indent=1)
