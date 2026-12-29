	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own rooms from Lost Age pieces: tools/ashfall_devkit/map_factory/infirmary.py
	.global Field_FabInfirmary
Field_FabInfirmary:
	map_header 0, 0, 68, 52, 3, 1, 2, 1, 1, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 68, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 52, 16, 16, 0, 0, 255, 255
	map_offset Field_FabInfirmary, .LField_FabInfirmary_METATILES
	map_offset Field_FabInfirmary, .LField_FabInfirmary_SHAPES
	map_offset Field_FabInfirmary, .LField_FabInfirmary_GRID
	map_offset Field_FabInfirmary
	map_offset Field_FabInfirmary, .LField_FabInfirmary_BLEND
	map_offset Field_FabInfirmary, .LField_FabInfirmary_MARKERS
.LField_FabInfirmary_METATILES:
	.incbin "games/tbs/src/map/fab_infirmary/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabInfirmary_SHAPES:
	.incbin "games/tbs/src/map/fab_infirmary/shapes.table.lz"
	.balign 4, 0
.LField_FabInfirmary_GRID:
	.incbin "games/tbs/src/map/fab_infirmary/map.grid.lz"
	.balign 4, 0
.LField_FabInfirmary_BLEND:
	.incbin "games/tbs/src/map/fab_veylan_storehouse/blend.script.lz"
	.balign 4, 0
.LField_FabInfirmary_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabInfirmary_Palette
Field_FabInfirmary_Palette:
	.incbin "games/tbs/src/map/fab_infirmary/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabInfirmary_TilesA
Field_FabInfirmary_TilesA:
	.incbin "games/tbs/src/map/fab_infirmary/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabInfirmary_TilesB
Field_FabInfirmary_TilesB:
	.incbin "games/tbs/src/map/fab_infirmary/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabInfirmary_TilesC
Field_FabInfirmary_TilesC:
	.incbin "games/tbs/src/map/fab_infirmary/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabInfirmary_TilesD
Field_FabInfirmary_TilesD:
	.incbin "games/tbs/src/map/fab_infirmary/tiles_d.4bpp.mtf"
	.balign 4, 0
