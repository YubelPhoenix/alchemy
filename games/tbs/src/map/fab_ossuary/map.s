	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own plan in the Lost Age's stone: tools/ashfall_devkit/map_factory/ossuary.py
	.global Field_FabOssuary
Field_FabOssuary:
	map_header 0, 0, 128, 124, 3, 1, 2, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 128, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 124, 16, 16, 0, 0, 255, 255
	map_offset Field_FabOssuary, .LField_FabOssuary_METATILES
	map_offset Field_FabOssuary, .LField_FabOssuary_SHAPES
	map_offset Field_FabOssuary, .LField_FabOssuary_GRID
	map_offset Field_FabOssuary
	map_offset Field_FabOssuary, .LField_FabOssuary_BLEND
	map_offset Field_FabOssuary, .LField_FabOssuary_MARKERS
.LField_FabOssuary_METATILES:
	.incbin "games/tbs/src/map/fab_ossuary/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabOssuary_SHAPES:
	.incbin "games/tbs/src/map/fab_ossuary/shapes.table.lz"
	.balign 4, 0
.LField_FabOssuary_GRID:
	.incbin "games/tbs/src/map/fab_ossuary/map.grid.lz"
	.balign 4, 0
.LField_FabOssuary_BLEND:
	.incbin "games/tbs/src/map/fab_veylan_storehouse/blend.script.lz"
	.balign 4, 0
.LField_FabOssuary_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabOssuary_Palette
Field_FabOssuary_Palette:
	.incbin "games/tbs/src/map/fab_ossuary/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabOssuary_TilesA
Field_FabOssuary_TilesA:
	.incbin "games/tbs/src/map/fab_ossuary/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabOssuary_TilesB
Field_FabOssuary_TilesB:
	.incbin "games/tbs/src/map/fab_ossuary/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabOssuary_TilesC
Field_FabOssuary_TilesC:
	.incbin "games/tbs/src/map/fab_ossuary/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabOssuary_TilesD
Field_FabOssuary_TilesD:
	.incbin "games/tbs/src/map/fab_ossuary/tiles_d.4bpp.mtf"
	.balign 4, 0
