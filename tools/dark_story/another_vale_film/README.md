# The prologue's full-screen shots: how their art was made

`games/tbs/src/graphics/another_vale_film/*.gfx` are the finished files the game uses. The scripts here made them, from the game's own maps and sprites. They are a record, not a build step: their paths are those of the machine they ran on (`preview.py` was `film2.py`; `vale2.png` and `vale4.png` are renders of Vale's two maps).

- `preview.py`: the moving preview the author approved, and the composition every shot is taken from.
- `stand.py`, `cut.py`: the houses and trees cut from the maps, to stand upright.
- `gen.py`, `gen2.py`: the shots as GBA tiles, maps and palettes.

The runtime is `games/tbs/src/field/another_vale_film.c`.
