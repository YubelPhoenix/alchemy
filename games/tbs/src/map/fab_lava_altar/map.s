	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own place, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/lava_altar.py
	.global Field_FabLavaAltar
Field_FabLavaAltar:
	map_header 0, 0, 68, 80, 2, 1, 3, 1, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 68, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 80, 16, 16, 0, 0, 255, 255
	map_offset Field_FabLavaAltar, .LField_FabLavaAltar_METATILES
	map_offset Field_FabLavaAltar, .LField_FabLavaAltar_SHAPES
	map_offset Field_FabLavaAltar, .LField_FabLavaAltar_GRID
	map_offset Field_FabLavaAltar
	map_offset Field_FabLavaAltar
	map_offset Field_FabLavaAltar, .LField_FabLavaAltar_MARKERS
.LField_FabLavaAltar_METATILES:
	.incbin "games/tbs/src/map/fab_lava_altar/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabLavaAltar_SHAPES:
	.incbin "games/tbs/src/map/fab_lava_altar/shapes.table.lz"
	.balign 4, 0
.LField_FabLavaAltar_GRID:
	.incbin "games/tbs/src/map/fab_lava_altar/map.grid.lz"
	.balign 4, 0
.LField_FabLavaAltar_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabLavaAltar_Palette
Field_FabLavaAltar_Palette:
	.incbin "games/tbs/src/map/fab_lava_altar/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabLavaAltar_TilesA
Field_FabLavaAltar_TilesA:
	.incbin "games/tbs/src/map/fab_lava_altar/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabLavaAltar_TilesB
Field_FabLavaAltar_TilesB:
	.incbin "games/tbs/src/map/fab_lava_altar/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabLavaAltar_TilesC
Field_FabLavaAltar_TilesC:
	.incbin "games/tbs/src/map/fab_lava_altar/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabLavaAltar_TilesD
Field_FabLavaAltar_TilesD:
	.incbin "games/tbs/src/map/fab_lava_altar/tiles_d.4bpp.mtf"
	.balign 4, 0
