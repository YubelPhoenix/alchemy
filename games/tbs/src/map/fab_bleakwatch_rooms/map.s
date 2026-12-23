	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own rooms from Lost Age pieces: tools/ashfall_devkit/map_factory/bleakwatch_rooms.py
	.global Field_FabBleakwatchRooms
Field_FabBleakwatchRooms:
	map_header 0, 0, 72, 68, 3, 1, 2, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 72, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 68, 16, 16, 0, 0, 255, 255
	map_offset Field_FabBleakwatchRooms, .LField_FabBleakwatchRooms_METATILES
	map_offset Field_FabBleakwatchRooms, .LField_FabBleakwatchRooms_SHAPES
	map_offset Field_FabBleakwatchRooms, .LField_FabBleakwatchRooms_GRID
	map_offset Field_FabBleakwatchRooms, .LField_FabBleakwatchRooms_ANIMATION
	map_offset Field_FabBleakwatchRooms, .LField_FabBleakwatchRooms_BLEND
	map_offset Field_FabBleakwatchRooms, .LField_FabBleakwatchRooms_MARKERS
.LField_FabBleakwatchRooms_METATILES:
	.incbin "games/tbs/src/map/fab_bleakwatch_rooms/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabBleakwatchRooms_SHAPES:
	.incbin "games/tbs/src/map/fab_bleakwatch_rooms/shapes.table.lz"
	.balign 4, 0
.LField_FabBleakwatchRooms_GRID:
	.incbin "games/tbs/src/map/fab_bleakwatch_rooms/map.grid.lz"
	.balign 4, 0
.LField_FabBleakwatchRooms_ANIMATION:
	.incbin "games/tbs/src/map/fab_bleakwatch_rooms/tileset_anims.script.lz"
	.balign 4, 0
.LField_FabBleakwatchRooms_BLEND:
	.incbin "games/tbs/src/map/fab_veylan_storehouse/blend.script.lz"
	.balign 4, 0
.LField_FabBleakwatchRooms_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabBleakwatchRooms_Palette
Field_FabBleakwatchRooms_Palette:
	.incbin "games/tbs/src/map/fab_bleakwatch_rooms/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabBleakwatchRooms_TilesA
Field_FabBleakwatchRooms_TilesA:
	.incbin "games/tbs/src/map/fab_bleakwatch_rooms/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabBleakwatchRooms_TilesB
Field_FabBleakwatchRooms_TilesB:
	.incbin "games/tbs/src/map/fab_bleakwatch_rooms/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabBleakwatchRooms_TilesC
Field_FabBleakwatchRooms_TilesC:
	.incbin "games/tbs/src/map/fab_bleakwatch_rooms/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabBleakwatchRooms_TilesD
Field_FabBleakwatchRooms_TilesD:
	.incbin "games/tbs/src/map/fab_bleakwatch_rooms/tiles_d.4bpp.mtf"
	.balign 4, 0
