	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own street below the Last Quays, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/lower_quays.py
	.global Field_FabLowerQuaysDry
Field_FabLowerQuaysDry:
	map_header 0, 0, 80, 96, 2, 1, 3, 1, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 80, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 96, 16, 16, 0, 0, 255, 255
	map_offset Field_FabLowerQuaysDry, .LField_FabLowerQuaysDry_METATILES
	map_offset Field_FabLowerQuaysDry, .LField_FabLowerQuaysDry_SHAPES
	map_offset Field_FabLowerQuaysDry, .LField_FabLowerQuaysDry_GRID
	map_offset Field_FabLowerQuaysDry, .LField_FabLowerQuaysDry_ANIMATION
	map_offset Field_FabLowerQuaysDry
	map_offset Field_FabLowerQuaysDry, .LField_FabLowerQuaysDry_MARKERS
.LField_FabLowerQuaysDry_METATILES:
	.incbin "games/tbs/src/map/fab_lower_quays_dry/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabLowerQuaysDry_SHAPES:
	.incbin "games/tbs/src/map/fab_lower_quays_dry/shapes.table.lz"
	.balign 4, 0
.LField_FabLowerQuaysDry_GRID:
	.incbin "games/tbs/src/map/fab_lower_quays_dry/map.grid.lz"
	.balign 4, 0
.LField_FabLowerQuaysDry_ANIMATION:
	.incbin "games/tbs/src/map/fab_port_veylan/tileset_anims.script.lz"
	.balign 4, 0
.LField_FabLowerQuaysDry_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabLowerQuaysDry_Palette
Field_FabLowerQuaysDry_Palette:
	.incbin "games/tbs/src/map/fab_lower_quays_dry/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabLowerQuaysDry_TilesA
Field_FabLowerQuaysDry_TilesA:
	.incbin "games/tbs/src/map/fab_lower_quays_dry/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabLowerQuaysDry_TilesB
Field_FabLowerQuaysDry_TilesB:
	.incbin "games/tbs/src/map/fab_lower_quays_dry/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabLowerQuaysDry_TilesC
Field_FabLowerQuaysDry_TilesC:
	.incbin "games/tbs/src/map/fab_lower_quays_dry/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabLowerQuaysDry_TilesD
Field_FabLowerQuaysDry_TilesD:
	.incbin "games/tbs/src/map/fab_lower_quays_dry/tiles_d.4bpp.mtf"
	.balign 4, 0
