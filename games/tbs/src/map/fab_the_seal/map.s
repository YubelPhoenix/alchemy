	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own place, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/the_seal.py
	.global Field_FabTheSeal
Field_FabTheSeal:
	map_header 0, 0, 84, 92, 2, 1, 3, 1, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 84, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 92, 16, 16, 0, 0, 255, 255
	map_offset Field_FabTheSeal, .LField_FabTheSeal_METATILES
	map_offset Field_FabTheSeal, .LField_FabTheSeal_SHAPES
	map_offset Field_FabTheSeal, .LField_FabTheSeal_GRID
	map_offset Field_FabTheSeal
	map_offset Field_FabTheSeal
	map_offset Field_FabTheSeal, .LField_FabTheSeal_MARKERS
.LField_FabTheSeal_METATILES:
	.incbin "games/tbs/src/map/fab_the_seal/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabTheSeal_SHAPES:
	.incbin "games/tbs/src/map/fab_the_seal/shapes.table.lz"
	.balign 4, 0
.LField_FabTheSeal_GRID:
	.incbin "games/tbs/src/map/fab_the_seal/map.grid.lz"
	.balign 4, 0
.LField_FabTheSeal_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabTheSeal_Palette
Field_FabTheSeal_Palette:
	.incbin "games/tbs/src/map/fab_the_seal/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabTheSeal_TilesA
Field_FabTheSeal_TilesA:
	.incbin "games/tbs/src/map/fab_the_seal/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabTheSeal_TilesB
Field_FabTheSeal_TilesB:
	.incbin "games/tbs/src/map/fab_the_seal/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabTheSeal_TilesC
Field_FabTheSeal_TilesC:
	.incbin "games/tbs/src/map/fab_the_seal/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabTheSeal_TilesD
Field_FabTheSeal_TilesD:
	.incbin "games/tbs/src/map/fab_the_seal/tiles_d.4bpp.mtf"
	.balign 4, 0
