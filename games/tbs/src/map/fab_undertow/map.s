	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own drains, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/undertow.py
	.global Field_FabUndertow
Field_FabUndertow:
	map_header 0, 0, 128, 128, 2, 1, 3, 1, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 128, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 128, 16, 16, 0, 0, 255, 255
	map_offset Field_FabUndertow, .LField_FabUndertow_METATILES
	map_offset Field_FabUndertow, .LField_FabUndertow_SHAPES
	map_offset Field_FabUndertow, .LField_FabUndertow_GRID
	map_offset Field_FabUndertow, .LField_FabUndertow_ANIMATION
	map_offset Field_FabUndertow
	map_offset Field_FabUndertow, .LField_FabUndertow_MARKERS
.LField_FabUndertow_METATILES:
	.incbin "games/tbs/src/map/fab_undertow/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabUndertow_SHAPES:
	.incbin "games/tbs/src/map/fab_undertow/shapes.table.lz"
	.balign 4, 0
.LField_FabUndertow_GRID:
	.incbin "games/tbs/src/map/fab_undertow/map.grid.lz"
	.balign 4, 0
.LField_FabUndertow_ANIMATION:
	.incbin "games/tbs/src/map/fab_undertow/tileset_anims.script.lz"
	.balign 4, 0
.LField_FabUndertow_MARKERS:
	treasure_spot 39, 33, 100
	treasure_spot 23, 43, 101
	treasure_spots_end
	.balign 4, 0
	.global Field_FabUndertow_Palette
Field_FabUndertow_Palette:
	.incbin "games/tbs/src/map/fab_undertow/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabUndertow_TilesA
Field_FabUndertow_TilesA:
	.incbin "games/tbs/src/map/fab_undertow/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabUndertow_TilesB
Field_FabUndertow_TilesB:
	.incbin "games/tbs/src/map/fab_undertow/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabUndertow_TilesC
Field_FabUndertow_TilesC:
	.incbin "games/tbs/src/map/fab_undertow/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabUndertow_TilesD
Field_FabUndertow_TilesD:
	.incbin "games/tbs/src/map/fab_undertow/tiles_d.4bpp.mtf"
	.balign 4, 0
