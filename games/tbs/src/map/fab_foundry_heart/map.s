	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own room, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/foundry_heart.py
	.global Field_FabFoundryHeart
Field_FabFoundryHeart:
	map_header 0, 0, 42, 38, 2, 1, 3, 1, 1, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 42, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 38, 16, 16, 0, 0, 255, 255
	map_offset Field_FabFoundryHeart, .LField_FabFoundryHeart_METATILES
	map_offset Field_FabFoundryHeart, .LField_FabFoundryHeart_SHAPES
	map_offset Field_FabFoundryHeart, .LField_FabFoundryHeart_GRID
	map_offset Field_FabFoundryHeart
	map_offset Field_FabFoundryHeart
	map_offset Field_FabFoundryHeart, .LField_FabFoundryHeart_MARKERS
.LField_FabFoundryHeart_METATILES:
	.incbin "games/tbs/src/map/fab_foundry_heart/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabFoundryHeart_SHAPES:
	.incbin "games/tbs/src/map/fab_foundry_heart/shapes.table.lz"
	.balign 4, 0
.LField_FabFoundryHeart_GRID:
	.incbin "games/tbs/src/map/fab_foundry_heart/map.grid.lz"
	.balign 4, 0
.LField_FabFoundryHeart_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabFoundryHeart_Palette
Field_FabFoundryHeart_Palette:
	.incbin "games/tbs/src/map/fab_foundry_heart/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabFoundryHeart_TilesA
Field_FabFoundryHeart_TilesA:
	.incbin "games/tbs/src/map/fab_foundry_heart/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabFoundryHeart_TilesB
Field_FabFoundryHeart_TilesB:
	.incbin "games/tbs/src/map/fab_foundry_heart/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabFoundryHeart_TilesC
Field_FabFoundryHeart_TilesC:
	.incbin "games/tbs/src/map/fab_foundry_heart/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabFoundryHeart_TilesD
Field_FabFoundryHeart_TilesD:
	.incbin "games/tbs/src/map/fab_foundry_heart/tiles_d.4bpp.mtf"
	.balign 4, 0
