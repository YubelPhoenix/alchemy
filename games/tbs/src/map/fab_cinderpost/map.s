	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own place, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/cinderpost.py
	.global Field_FabCinderpost
Field_FabCinderpost:
	map_header 0, 0, 88, 80, 2, 1, 3, 1, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 88, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 80, 16, 16, 0, 0, 255, 255
	map_offset Field_FabCinderpost, .LField_FabCinderpost_METATILES
	map_offset Field_FabCinderpost, .LField_FabCinderpost_SHAPES
	map_offset Field_FabCinderpost, .LField_FabCinderpost_GRID
	map_offset Field_FabCinderpost
	map_offset Field_FabCinderpost
	map_offset Field_FabCinderpost, .LField_FabCinderpost_MARKERS
.LField_FabCinderpost_METATILES:
	.incbin "games/tbs/src/map/fab_cinderpost/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabCinderpost_SHAPES:
	.incbin "games/tbs/src/map/fab_cinderpost/shapes.table.lz"
	.balign 4, 0
.LField_FabCinderpost_GRID:
	.incbin "games/tbs/src/map/fab_cinderpost/map.grid.lz"
	.balign 4, 0
.LField_FabCinderpost_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabCinderpost_Palette
Field_FabCinderpost_Palette:
	.incbin "games/tbs/src/map/fab_cinderpost/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabCinderpost_TilesA
Field_FabCinderpost_TilesA:
	.incbin "games/tbs/src/map/fab_cinderpost/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabCinderpost_TilesB
Field_FabCinderpost_TilesB:
	.incbin "games/tbs/src/map/fab_cinderpost/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabCinderpost_TilesC
Field_FabCinderpost_TilesC:
	.incbin "games/tbs/src/map/fab_cinderpost/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabCinderpost_TilesD
Field_FabCinderpost_TilesD:
	.incbin "games/tbs/src/map/fab_cinderpost/tiles_d.4bpp.mtf"
	.balign 4, 0
