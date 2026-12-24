	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own rooms from Lost Age pieces: tools/ashfall_devkit/map_factory/shoal_rooms.py
	.global Field_FabShoalRooms
Field_FabShoalRooms:
	map_header 0, 0, 64, 64, 3, 1, 2, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 64, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 64, 16, 16, 0, 0, 255, 255
	map_offset Field_FabShoalRooms, .LField_FabShoalRooms_METATILES
	map_offset Field_FabShoalRooms, .LField_FabShoalRooms_SHAPES
	map_offset Field_FabShoalRooms, .LField_FabShoalRooms_GRID
	map_offset Field_FabShoalRooms, .LField_FabShoalRooms_ANIMATION
	map_offset Field_FabShoalRooms, .LField_FabShoalRooms_BLEND
	map_offset Field_FabShoalRooms, .LField_FabShoalRooms_MARKERS
.LField_FabShoalRooms_METATILES:
	.incbin "games/tbs/src/map/fab_shoal_rooms/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabShoalRooms_SHAPES:
	.incbin "games/tbs/src/map/fab_shoal_rooms/shapes.table.lz"
	.balign 4, 0
.LField_FabShoalRooms_GRID:
	.incbin "games/tbs/src/map/fab_shoal_rooms/map.grid.lz"
	.balign 4, 0
.LField_FabShoalRooms_ANIMATION:
	.incbin "games/tbs/src/map/fab_shoal_rooms/tileset_anims.script.lz"
	.balign 4, 0
.LField_FabShoalRooms_BLEND:
	.incbin "games/tbs/src/map/fab_veylan_storehouse/blend.script.lz"
	.balign 4, 0
.LField_FabShoalRooms_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabShoalRooms_Palette
Field_FabShoalRooms_Palette:
	.incbin "games/tbs/src/map/fab_shoal_rooms/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabShoalRooms_TilesA
Field_FabShoalRooms_TilesA:
	.incbin "games/tbs/src/map/fab_shoal_rooms/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabShoalRooms_TilesB
Field_FabShoalRooms_TilesB:
	.incbin "games/tbs/src/map/fab_shoal_rooms/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabShoalRooms_TilesC
Field_FabShoalRooms_TilesC:
	.incbin "games/tbs/src/map/fab_shoal_rooms/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabShoalRooms_TilesD
Field_FabShoalRooms_TilesD:
	.incbin "games/tbs/src/map/fab_shoal_rooms/tiles_d.4bpp.mtf"
	.balign 4, 0
