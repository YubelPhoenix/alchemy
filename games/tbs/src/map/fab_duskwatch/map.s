	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own city, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/duskwatch.py
	.global Field_FabDuskwatch
Field_FabDuskwatch:
	map_header 0, 0, 88, 84, 2, 1, 3, 1, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 88, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 100, 16, 16, 0, 0, 255, 255
	map_offset Field_FabDuskwatch, .LField_FabDuskwatch_METATILES
	map_offset Field_FabDuskwatch, .LField_FabDuskwatch_SHAPES
	map_offset Field_FabDuskwatch, .LField_FabDuskwatch_GRID
	map_offset Field_FabDuskwatch
	map_offset Field_FabDuskwatch
	map_offset Field_FabDuskwatch, .LField_FabDuskwatch_MARKERS
.LField_FabDuskwatch_METATILES:
	.incbin "games/tbs/src/map/fab_duskwatch/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabDuskwatch_SHAPES:
	.incbin "games/tbs/src/map/fab_duskwatch/shapes.table.lz"
	.balign 4, 0
.LField_FabDuskwatch_GRID:
	.incbin "games/tbs/src/map/fab_duskwatch/map.grid.lz"
	.balign 4, 0
.LField_FabDuskwatch_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabDuskwatch_Palette
Field_FabDuskwatch_Palette:
	.incbin "games/tbs/src/map/fab_duskwatch/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabDuskwatch_TilesA
Field_FabDuskwatch_TilesA:
	.incbin "games/tbs/src/map/fab_duskwatch/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabDuskwatch_TilesB
Field_FabDuskwatch_TilesB:
	.incbin "games/tbs/src/map/fab_duskwatch/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabDuskwatch_TilesC
Field_FabDuskwatch_TilesC:
	.incbin "games/tbs/src/map/fab_duskwatch/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabDuskwatch_TilesD
Field_FabDuskwatch_TilesD:
	.incbin "games/tbs/src/map/fab_duskwatch/tiles_d.4bpp.mtf"
	.balign 4, 0
