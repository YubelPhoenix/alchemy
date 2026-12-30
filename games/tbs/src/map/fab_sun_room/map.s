	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own room, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/sun_room.py
	.global Field_FabSunRoom
Field_FabSunRoom:
	map_header 0, 0, 42, 40, 2, 1, 3, 1, 1, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 42, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 40, 16, 16, 0, 0, 255, 255
	map_offset Field_FabSunRoom, .LField_FabSunRoom_METATILES
	map_offset Field_FabSunRoom, .LField_FabSunRoom_SHAPES
	map_offset Field_FabSunRoom, .LField_FabSunRoom_GRID
	map_offset Field_FabSunRoom
	map_offset Field_FabSunRoom
	map_offset Field_FabSunRoom, .LField_FabSunRoom_MARKERS
.LField_FabSunRoom_METATILES:
	.incbin "games/tbs/src/map/fab_sun_room/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabSunRoom_SHAPES:
	.incbin "games/tbs/src/map/fab_sun_room/shapes.table.lz"
	.balign 4, 0
.LField_FabSunRoom_GRID:
	.incbin "games/tbs/src/map/fab_sun_room/map.grid.lz"
	.balign 4, 0
.LField_FabSunRoom_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabSunRoom_Palette
Field_FabSunRoom_Palette:
	.incbin "games/tbs/src/map/fab_sun_room/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabSunRoom_TilesA
Field_FabSunRoom_TilesA:
	.incbin "games/tbs/src/map/fab_sun_room/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabSunRoom_TilesB
Field_FabSunRoom_TilesB:
	.incbin "games/tbs/src/map/fab_sun_room/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabSunRoom_TilesC
Field_FabSunRoom_TilesC:
	.incbin "games/tbs/src/map/fab_sun_room/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabSunRoom_TilesD
Field_FabSunRoom_TilesD:
	.incbin "games/tbs/src/map/fab_sun_room/tiles_d.4bpp.mtf"
	.balign 4, 0
