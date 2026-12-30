	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own rooms from Lost Age pieces: tools/ashfall_devkit/map_factory/duskwatch_rooms.py
	.global Field_FabDuskwatchRooms
Field_FabDuskwatchRooms:
	map_header 0, 0, 68, 40, 3, 1, 2, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 68, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 40, 16, 16, 0, 0, 255, 255
	map_offset Field_FabDuskwatchRooms, .LField_FabDuskwatchRooms_METATILES
	map_offset Field_FabDuskwatchRooms, .LField_FabDuskwatchRooms_SHAPES
	map_offset Field_FabDuskwatchRooms, .LField_FabDuskwatchRooms_GRID
	map_offset Field_FabDuskwatchRooms
	map_offset Field_FabDuskwatchRooms, .LField_FabDuskwatchRooms_BLEND
	map_offset Field_FabDuskwatchRooms, .LField_FabDuskwatchRooms_MARKERS
.LField_FabDuskwatchRooms_METATILES:
	.incbin "games/tbs/src/map/fab_duskwatch_rooms/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabDuskwatchRooms_SHAPES:
	.incbin "games/tbs/src/map/fab_duskwatch_rooms/shapes.table.lz"
	.balign 4, 0
.LField_FabDuskwatchRooms_GRID:
	.incbin "games/tbs/src/map/fab_duskwatch_rooms/map.grid.lz"
	.balign 4, 0
.LField_FabDuskwatchRooms_BLEND:
	.incbin "games/tbs/src/map/fab_veylan_storehouse/blend.script.lz"
	.balign 4, 0
.LField_FabDuskwatchRooms_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabDuskwatchRooms_Palette
Field_FabDuskwatchRooms_Palette:
	.incbin "games/tbs/src/map/fab_duskwatch_rooms/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabDuskwatchRooms_TilesA
Field_FabDuskwatchRooms_TilesA:
	.incbin "games/tbs/src/map/fab_duskwatch_rooms/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabDuskwatchRooms_TilesB
Field_FabDuskwatchRooms_TilesB:
	.incbin "games/tbs/src/map/fab_duskwatch_rooms/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabDuskwatchRooms_TilesC
Field_FabDuskwatchRooms_TilesC:
	.incbin "games/tbs/src/map/fab_duskwatch_rooms/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabDuskwatchRooms_TilesD
Field_FabDuskwatchRooms_TilesD:
	.incbin "games/tbs/src/map/fab_duskwatch_rooms/tiles_d.4bpp.mtf"
	.balign 4, 0
