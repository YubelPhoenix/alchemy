	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own rooms from Lost Age pieces: tools/ashfall_devkit/map_factory/lower_rooms.py
	.global Field_FabLowerRooms
Field_FabLowerRooms:
	map_header 0, 0, 120, 78, 3, 1, 2, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 120, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 78, 16, 16, 0, 0, 255, 255
	map_offset Field_FabLowerRooms, .LField_FabLowerRooms_METATILES
	map_offset Field_FabLowerRooms, .LField_FabLowerRooms_SHAPES
	map_offset Field_FabLowerRooms, .LField_FabLowerRooms_GRID
	map_offset Field_FabLowerRooms, .LField_FabLowerRooms_ANIMATION
	map_offset Field_FabLowerRooms, .LField_FabLowerRooms_BLEND
	map_offset Field_FabLowerRooms, .LField_FabLowerRooms_MARKERS
.LField_FabLowerRooms_METATILES:
	.incbin "games/tbs/src/map/fab_lower_rooms/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabLowerRooms_SHAPES:
	.incbin "games/tbs/src/map/fab_lower_rooms/shapes.table.lz"
	.balign 4, 0
.LField_FabLowerRooms_GRID:
	.incbin "games/tbs/src/map/fab_lower_rooms/map.grid.lz"
	.balign 4, 0
.LField_FabLowerRooms_ANIMATION:
	.incbin "games/tbs/src/map/fab_lower_rooms/tileset_anims.script.lz"
	.balign 4, 0
.LField_FabLowerRooms_BLEND:
	.incbin "games/tbs/src/map/fab_veylan_storehouse/blend.script.lz"
	.balign 4, 0
.LField_FabLowerRooms_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabLowerRooms_Palette
Field_FabLowerRooms_Palette:
	.incbin "games/tbs/src/map/fab_lower_rooms/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabLowerRooms_TilesA
Field_FabLowerRooms_TilesA:
	.incbin "games/tbs/src/map/fab_lower_rooms/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabLowerRooms_TilesB
Field_FabLowerRooms_TilesB:
	.incbin "games/tbs/src/map/fab_lower_rooms/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabLowerRooms_TilesC
Field_FabLowerRooms_TilesC:
	.incbin "games/tbs/src/map/fab_lower_rooms/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabLowerRooms_TilesD
Field_FabLowerRooms_TilesD:
	.incbin "games/tbs/src/map/fab_lower_rooms/tiles_d.4bpp.mtf"
	.balign 4, 0
