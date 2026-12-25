	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ The way down, from Lost Age pieces: tools/ashfall_devkit/map_factory/stair_road.py
	.global Field_FabEndlessStair
Field_FabEndlessStair:
	map_header 0, 0, 60, 124, 3, 2, 1, 1, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 60, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 124, 16, 16, 0, 0, 255, 255
	map_offset Field_FabEndlessStair, .LField_FabEndlessStair_METATILES
	map_offset Field_FabEndlessStair, .LField_FabEndlessStair_SHAPES
	map_offset Field_FabEndlessStair, .LField_FabEndlessStair_GRID
	map_offset Field_FabEndlessStair, .LField_FabEndlessStair_ANIMATION
	map_offset Field_FabEndlessStair
	map_offset Field_FabEndlessStair, .LField_FabEndlessStair_MARKERS
.LField_FabEndlessStair_METATILES:
	.incbin "games/tbs/src/map/fab_endless_stair/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabEndlessStair_SHAPES:
	.incbin "games/tbs/src/map/fab_endless_stair/shapes.table.lz"
	.balign 4, 0
.LField_FabEndlessStair_GRID:
	.incbin "games/tbs/src/map/fab_endless_stair/map.grid.lz"
	.balign 4, 0
.LField_FabEndlessStair_ANIMATION:
	.incbin "games/tbs/src/map/fab_endless_stair/tileset_anims.script.lz"
	.balign 4, 0
.LField_FabEndlessStair_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabEndlessStair_Palette
Field_FabEndlessStair_Palette:
	.incbin "games/tbs/src/map/fab_endless_stair/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabEndlessStair_TilesA
Field_FabEndlessStair_TilesA:
	.incbin "games/tbs/src/map/fab_endless_stair/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabEndlessStair_TilesB
Field_FabEndlessStair_TilesB:
	.incbin "games/tbs/src/map/fab_endless_stair/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabEndlessStair_TilesC
Field_FabEndlessStair_TilesC:
	.incbin "games/tbs/src/map/fab_endless_stair/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabEndlessStair_TilesD
Field_FabEndlessStair_TilesD:
	.incbin "games/tbs/src/map/fab_endless_stair/tiles_d.4bpp.mtf"
	.balign 4, 0
