	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own hole in the ground, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/trench.py
	.global Field_FabTrench
Field_FabTrench:
	map_header 0, 0, 128, 128, 2, 1, 3, 1, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 128, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 128, 16, 16, 0, 0, 255, 255
	map_offset Field_FabTrench, .LField_FabTrench_METATILES
	map_offset Field_FabTrench, .LField_FabTrench_SHAPES
	map_offset Field_FabTrench, .LField_FabTrench_GRID
	map_offset Field_FabTrench, .LField_FabTrench_ANIMATION
	map_offset Field_FabTrench
	map_offset Field_FabTrench, .LField_FabTrench_MARKERS
.LField_FabTrench_METATILES:
	.incbin "games/tbs/src/map/fab_trench/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabTrench_SHAPES:
	.incbin "games/tbs/src/map/fab_trench/shapes.table.lz"
	.balign 4, 0
.LField_FabTrench_GRID:
	.incbin "games/tbs/src/map/fab_trench/map.grid.lz"
	.balign 4, 0
.LField_FabTrench_ANIMATION:
	.incbin "games/tbs/src/map/fab_trench/tileset_anims.script.lz"
	.balign 4, 0
.LField_FabTrench_MARKERS:
	treasure_spot 33, 58, 100
	treasure_spots_end
	.balign 4, 0
	.global Field_FabTrench_Palette
Field_FabTrench_Palette:
	.incbin "games/tbs/src/map/fab_trench/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabTrench_TilesA
Field_FabTrench_TilesA:
	.incbin "games/tbs/src/map/fab_trench/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabTrench_TilesB
Field_FabTrench_TilesB:
	.incbin "games/tbs/src/map/fab_trench/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabTrench_TilesC
Field_FabTrench_TilesC:
	.incbin "games/tbs/src/map/fab_trench/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabTrench_TilesD
Field_FabTrench_TilesD:
	.incbin "games/tbs/src/map/fab_trench/tiles_d.4bpp.mtf"
	.balign 4, 0
