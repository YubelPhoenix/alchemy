	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own street below the Last Quays, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/lower_quays.py
	.global Field_FabLowerQuays
Field_FabLowerQuays:
	map_header 0, 0, 80, 96, 2, 1, 3, 1, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 80, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 96, 16, 16, 0, 0, 255, 255
	map_offset Field_FabLowerQuays, .LField_FabLowerQuays_METATILES
	map_offset Field_FabLowerQuays, .LField_FabLowerQuays_SHAPES
	map_offset Field_FabLowerQuays, .LField_FabLowerQuays_GRID
	map_offset Field_FabLowerQuays, .LField_FabLowerQuays_ANIMATION
	map_offset Field_FabLowerQuays
	map_offset Field_FabLowerQuays, .LField_FabLowerQuays_MARKERS
.LField_FabLowerQuays_METATILES:
	.incbin "games/tbs/src/map/fab_lower_quays/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabLowerQuays_SHAPES:
	.incbin "games/tbs/src/map/fab_lower_quays/shapes.table.lz"
	.balign 4, 0
.LField_FabLowerQuays_GRID:
	.incbin "games/tbs/src/map/fab_lower_quays/map.grid.lz"
	.balign 4, 0
.LField_FabLowerQuays_ANIMATION:
	.incbin "games/tbs/src/map/fab_port_veylan/tileset_anims.script.lz"
	.balign 4, 0
.LField_FabLowerQuays_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabLowerQuays_Palette
Field_FabLowerQuays_Palette:
	.incbin "games/tbs/src/map/fab_lower_quays/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabLowerQuays_TilesA
Field_FabLowerQuays_TilesA:
	.incbin "games/tbs/src/map/fab_lower_quays/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabLowerQuays_TilesB
Field_FabLowerQuays_TilesB:
	.incbin "games/tbs/src/map/fab_lower_quays/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabLowerQuays_TilesC
Field_FabLowerQuays_TilesC:
	.incbin "games/tbs/src/map/fab_lower_quays/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabLowerQuays_TilesD
Field_FabLowerQuays_TilesD:
	.incbin "games/tbs/src/map/fab_lower_quays/tiles_d.4bpp.mtf"
	.balign 4, 0
