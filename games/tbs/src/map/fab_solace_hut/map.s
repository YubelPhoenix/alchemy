	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own room, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/solace_hut.py
	.global Field_FabSolaceHut
Field_FabSolaceHut:
	map_header 0, 0, 48, 36, 2, 1, 3, 1, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 48, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 36, 16, 16, 0, 0, 255, 255
	map_offset Field_FabSolaceHut, .LField_FabSolaceHut_METATILES
	map_offset Field_FabSolaceHut, .LField_FabSolaceHut_SHAPES
	map_offset Field_FabSolaceHut, .LField_FabSolaceHut_GRID
	map_offset Field_FabSolaceHut
	map_offset Field_FabSolaceHut
	map_offset Field_FabSolaceHut, .LField_FabSolaceHut_MARKERS
.LField_FabSolaceHut_METATILES:
	.incbin "games/tbs/src/map/fab_solace_hut/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabSolaceHut_SHAPES:
	.incbin "games/tbs/src/map/fab_solace_hut/shapes.table.lz"
	.balign 4, 0
.LField_FabSolaceHut_GRID:
	.incbin "games/tbs/src/map/fab_solace_hut/map.grid.lz"
	.balign 4, 0
.LField_FabSolaceHut_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabSolaceHut_Palette
Field_FabSolaceHut_Palette:
	.incbin "games/tbs/src/map/fab_solace_hut/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabSolaceHut_TilesA
Field_FabSolaceHut_TilesA:
	.incbin "games/tbs/src/map/fab_solace_hut/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabSolaceHut_TilesB
Field_FabSolaceHut_TilesB:
	.incbin "games/tbs/src/map/fab_solace_hut/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabSolaceHut_TilesC
Field_FabSolaceHut_TilesC:
	.incbin "games/tbs/src/map/fab_solace_hut/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabSolaceHut_TilesD
Field_FabSolaceHut_TilesD:
	.incbin "games/tbs/src/map/fab_solace_hut/tiles_d.4bpp.mtf"
	.balign 4, 0
