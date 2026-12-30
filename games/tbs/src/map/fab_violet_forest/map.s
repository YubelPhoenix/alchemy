	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own forest, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/violet_forest.py
	.global Field_FabVioletForest
Field_FabVioletForest:
	map_header 0, 0, 96, 120, 2, 1, 3, 1, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 96, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 120, 16, 16, 0, 0, 255, 255
	map_offset Field_FabVioletForest, .LField_FabVioletForest_METATILES
	map_offset Field_FabVioletForest, .LField_FabVioletForest_SHAPES
	map_offset Field_FabVioletForest, .LField_FabVioletForest_GRID
	map_offset Field_FabVioletForest
	map_offset Field_FabVioletForest
	map_offset Field_FabVioletForest, .LField_FabVioletForest_MARKERS
.LField_FabVioletForest_METATILES:
	.incbin "games/tbs/src/map/fab_violet_forest/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabVioletForest_SHAPES:
	.incbin "games/tbs/src/map/fab_violet_forest/shapes.table.lz"
	.balign 4, 0
.LField_FabVioletForest_GRID:
	.incbin "games/tbs/src/map/fab_violet_forest/map.grid.lz"
	.balign 4, 0
.LField_FabVioletForest_MARKERS:
	treasure_spot 8, 51, 100
	treasure_spot 40, 27, 101
	treasure_spots_end
	.balign 4, 0
	.global Field_FabVioletForest_Palette
Field_FabVioletForest_Palette:
	.incbin "games/tbs/src/map/fab_violet_forest/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabVioletForest_TilesA
Field_FabVioletForest_TilesA:
	.incbin "games/tbs/src/map/fab_violet_forest/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabVioletForest_TilesB
Field_FabVioletForest_TilesB:
	.incbin "games/tbs/src/map/fab_violet_forest/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabVioletForest_TilesC
Field_FabVioletForest_TilesC:
	.incbin "games/tbs/src/map/fab_violet_forest/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabVioletForest_TilesD
Field_FabVioletForest_TilesD:
	.incbin "games/tbs/src/map/fab_violet_forest/tiles_d.4bpp.mtf"
	.balign 4, 0
