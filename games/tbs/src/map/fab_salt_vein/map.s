	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own plan in the Lost Age's rock: tools/ashfall_devkit/map_factory/salt_vein.py
	.global Field_FabSaltVein
Field_FabSaltVein:
	map_header 0, 0, 124, 124, 3, 1, 2, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 124, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 124, 16, 16, 0, 0, 255, 255
	map_offset Field_FabSaltVein, .LField_FabSaltVein_METATILES
	map_offset Field_FabSaltVein, .LField_FabSaltVein_SHAPES
	map_offset Field_FabSaltVein, .LField_FabSaltVein_GRID
	map_offset Field_FabSaltVein
	map_offset Field_FabSaltVein, .LField_FabSaltVein_BLEND
	map_offset Field_FabSaltVein, .LField_FabSaltVein_MARKERS
.LField_FabSaltVein_METATILES:
	.incbin "games/tbs/src/map/fab_salt_vein/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabSaltVein_SHAPES:
	.incbin "games/tbs/src/map/fab_salt_vein/shapes.table.lz"
	.balign 4, 0
.LField_FabSaltVein_GRID:
	.incbin "games/tbs/src/map/fab_salt_vein/map.grid.lz"
	.balign 4, 0
.LField_FabSaltVein_BLEND:
	.incbin "games/tbs/src/map/fab_veylan_storehouse/blend.script.lz"
	.balign 4, 0
.LField_FabSaltVein_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabSaltVein_Palette
Field_FabSaltVein_Palette:
	.incbin "games/tbs/src/map/fab_salt_vein/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabSaltVein_TilesA
Field_FabSaltVein_TilesA:
	.incbin "games/tbs/src/map/fab_salt_vein/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabSaltVein_TilesB
Field_FabSaltVein_TilesB:
	.incbin "games/tbs/src/map/fab_salt_vein/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabSaltVein_TilesC
Field_FabSaltVein_TilesC:
	.incbin "games/tbs/src/map/fab_salt_vein/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabSaltVein_TilesD
Field_FabSaltVein_TilesD:
	.incbin "games/tbs/src/map/fab_salt_vein/tiles_d.4bpp.mtf"
	.balign 4, 0
