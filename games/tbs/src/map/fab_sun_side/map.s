	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own place, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/sun_side.py
	.global Field_FabSunSide
Field_FabSunSide:
	map_header 0, 0, 112, 84, 2, 1, 3, 1, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 112, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 84, 16, 16, 0, 0, 255, 255
	map_offset Field_FabSunSide, .LField_FabSunSide_METATILES
	map_offset Field_FabSunSide, .LField_FabSunSide_SHAPES
	map_offset Field_FabSunSide, .LField_FabSunSide_GRID
	map_offset Field_FabSunSide
	map_offset Field_FabSunSide
	map_offset Field_FabSunSide, .LField_FabSunSide_MARKERS
.LField_FabSunSide_METATILES:
	.incbin "games/tbs/src/map/fab_sun_side/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabSunSide_SHAPES:
	.incbin "games/tbs/src/map/fab_sun_side/shapes.table.lz"
	.balign 4, 0
.LField_FabSunSide_GRID:
	.incbin "games/tbs/src/map/fab_sun_side/map.grid.lz"
	.balign 4, 0
.LField_FabSunSide_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabSunSide_Palette
Field_FabSunSide_Palette:
	.incbin "games/tbs/src/map/fab_sun_side/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabSunSide_TilesA
Field_FabSunSide_TilesA:
	.incbin "games/tbs/src/map/fab_sun_side/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabSunSide_TilesB
Field_FabSunSide_TilesB:
	.incbin "games/tbs/src/map/fab_sun_side/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabSunSide_TilesC
Field_FabSunSide_TilesC:
	.incbin "games/tbs/src/map/fab_sun_side/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabSunSide_TilesD
Field_FabSunSide_TilesD:
	.incbin "games/tbs/src/map/fab_sun_side/tiles_d.4bpp.mtf"
	.balign 4, 0
