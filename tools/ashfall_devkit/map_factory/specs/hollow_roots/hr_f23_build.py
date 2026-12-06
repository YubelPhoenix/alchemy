"""Hollow Roots floors 2 and 3: Tret Tree rooms (each once), joined by exits as the Tret Tree's are, plus vines."""
import json, sys
out = sys.argv[1]
F2 = dict(id='hr_f2', label='HollowRootsF2',
          note='Hollow Roots floor 2: 2A root sluices, 2B ice-pillar crossing, 2C rot behind the roots (hidden). '
               'Tret Tree rooms A-C (TBS map_046), each used once; puzzles and exits are events (not yet placed).',
          library='hollow_roots_in', tileset='map_046', size=[64, 17], seed=21,
          sections=[dict(name='rooms', ops=[dict(op='place', prefab='room_a', at=[0, 0]),
                                            dict(op='place', prefab='room_b', at=[21, 0]),
                                            dict(op='place', prefab='room_c', at=[42, 0])] + [
              dict(op='overlay', prefab=p, at=at) for p, at in [
                  ('vine_hang', [12, 1]), ('vine_creep', [24, 10]), ('vine_low', [33, 11]), ('vine_hang', [36, 3])]])])
F3 = dict(id='hr_f3', label='HollowRootsF3',
          note='Hollow Roots floor 3: 3A guardian arena, 3B heart of the roots. Tret Tree rooms E-F (TBS map_046), each '
               'used once; room D is kept for the hidden chamber if 2C needs a second room.',
          library='hollow_roots_in', tileset='map_046', size=[43, 17], seed=31,
          sections=[dict(name='rooms', ops=[dict(op='place', prefab='room_e', at=[0, 0]),
                                            dict(op='place', prefab='room_f', at=[21, 0])] + [
              dict(op='overlay', prefab=p, at=at) for p, at in [
                  ('vine_hang', [4, 3]), ('vine_creep', [10, 12]), ('vine_hang', [30, 2]), ('vine_low', [24, 11])]])])
json.dump(F2, open(out + '/hr_f2.json', 'w'), indent=1); json.dump(F3, open(out + '/hr_f3.json', 'w'), indent=1)
