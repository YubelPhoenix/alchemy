	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own room from Lost Age pieces: tools/ashfall_devkit/map_factory/laid_table.py
	.global Field_FabLaidTable
Field_FabLaidTable:
	map_header 0, 0, 36, 30, 3, 1, 2, 1, 1, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 36, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 30, 16, 16, 0, 0, 255, 255
	map_offset Field_FabLaidTable, .LField_FabLaidTable_METATILES
	map_offset Field_FabLaidTable, .LField_FabLaidTable_SHAPES
	map_offset Field_FabLaidTable, .LField_FabLaidTable_GRID
	map_offset Field_FabLaidTable, .LField_FabLaidTable_ANIMATION
	map_offset Field_FabLaidTable, .LField_FabLaidTable_BLEND
	map_offset Field_FabLaidTable, .LField_FabLaidTable_MARKERS
.LField_FabLaidTable_METATILES:
	.incbin "games/tbs/src/map/fab_laid_table/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabLaidTable_SHAPES:
	.incbin "games/tbs/src/map/fab_laid_table/shapes.table.lz"
	.balign 4, 0
.LField_FabLaidTable_GRID:
	.incbin "games/tbs/src/map/fab_laid_table/map.grid.lz"
	.balign 4, 0
.LField_FabLaidTable_ANIMATION:
	.incbin "games/tbs/src/map/fab_laid_table/tileset_anims.script.lz"
	.balign 4, 0
.LField_FabLaidTable_BLEND:
	.incbin "games/tbs/src/map/fab_veylan_storehouse/blend.script.lz"
	.balign 4, 0
.LField_FabLaidTable_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabLaidTable_Palette
Field_FabLaidTable_Palette:
	.incbin "games/tbs/src/map/fab_laid_table/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabLaidTable_TilesA
Field_FabLaidTable_TilesA:
	.incbin "games/tbs/src/map/fab_laid_table/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabLaidTable_TilesB
Field_FabLaidTable_TilesB:
	.incbin "games/tbs/src/map/fab_laid_table/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabLaidTable_TilesC
Field_FabLaidTable_TilesC:
	.incbin "games/tbs/src/map/fab_laid_table/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabLaidTable_TilesD
Field_FabLaidTable_TilesD:
	.incbin "games/tbs/src/map/fab_laid_table/tiles_d.4bpp.mtf"
	.balign 4, 0
