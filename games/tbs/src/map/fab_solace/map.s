	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own town, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/solace.py
	.global Field_FabSolace
Field_FabSolace:
	map_header 0, 0, 80, 72, 2, 1, 3, 1, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 80, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 72, 16, 16, 0, 0, 255, 255
	map_offset Field_FabSolace, .LField_FabSolace_METATILES
	map_offset Field_FabSolace, .LField_FabSolace_SHAPES
	map_offset Field_FabSolace, .LField_FabSolace_GRID
	map_offset Field_FabSolace
	map_offset Field_FabSolace
	map_offset Field_FabSolace, .LField_FabSolace_MARKERS
.LField_FabSolace_METATILES:
	.incbin "games/tbs/src/map/fab_solace/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabSolace_SHAPES:
	.incbin "games/tbs/src/map/fab_solace/shapes.table.lz"
	.balign 4, 0
.LField_FabSolace_GRID:
	.incbin "games/tbs/src/map/fab_solace/map.grid.lz"
	.balign 4, 0
.LField_FabSolace_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabSolace_Palette
Field_FabSolace_Palette:
	.incbin "games/tbs/src/map/fab_solace/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabSolace_TilesA
Field_FabSolace_TilesA:
	.incbin "games/tbs/src/map/fab_solace/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabSolace_TilesB
Field_FabSolace_TilesB:
	.incbin "games/tbs/src/map/fab_solace/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabSolace_TilesC
Field_FabSolace_TilesC:
	.incbin "games/tbs/src/map/fab_solace/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabSolace_TilesD
Field_FabSolace_TilesD:
	.incbin "games/tbs/src/map/fab_solace/tiles_d.4bpp.mtf"
	.balign 4, 0
