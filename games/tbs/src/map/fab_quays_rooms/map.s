	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own rooms from Lost Age pieces: tools/ashfall_devkit/map_factory/quays_rooms.py
	.global Field_FabQuaysRooms
Field_FabQuaysRooms:
	map_header 0, 0, 128, 74, 3, 1, 2, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 128, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 74, 16, 16, 0, 0, 255, 255
	map_offset Field_FabQuaysRooms, .LField_FabQuaysRooms_METATILES
	map_offset Field_FabQuaysRooms, .LField_FabQuaysRooms_SHAPES
	map_offset Field_FabQuaysRooms, .LField_FabQuaysRooms_GRID
	map_offset Field_FabQuaysRooms, .LField_FabQuaysRooms_ANIMATION
	map_offset Field_FabQuaysRooms, .LField_FabQuaysRooms_BLEND
	map_offset Field_FabQuaysRooms, .LField_FabQuaysRooms_MARKERS
.LField_FabQuaysRooms_METATILES:
	.incbin "games/tbs/src/map/fab_quays_rooms/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabQuaysRooms_SHAPES:
	.incbin "games/tbs/src/map/fab_quays_rooms/shapes.table.lz"
	.balign 4, 0
.LField_FabQuaysRooms_GRID:
	.incbin "games/tbs/src/map/fab_quays_rooms/map.grid.lz"
	.balign 4, 0
.LField_FabQuaysRooms_ANIMATION:
	.incbin "games/tbs/src/map/fab_quays_rooms/tileset_anims.script.lz"
	.balign 4, 0
.LField_FabQuaysRooms_BLEND:
	.incbin "games/tbs/src/map/fab_veylan_storehouse/blend.script.lz"
	.balign 4, 0
.LField_FabQuaysRooms_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabQuaysRooms_Palette
Field_FabQuaysRooms_Palette:
	.incbin "games/tbs/src/map/fab_quays_rooms/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabQuaysRooms_TilesA
Field_FabQuaysRooms_TilesA:
	.incbin "games/tbs/src/map/fab_quays_rooms/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabQuaysRooms_TilesB
Field_FabQuaysRooms_TilesB:
	.incbin "games/tbs/src/map/fab_quays_rooms/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabQuaysRooms_TilesC
Field_FabQuaysRooms_TilesC:
	.incbin "games/tbs/src/map/fab_quays_rooms/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabQuaysRooms_TilesD
Field_FabQuaysRooms_TilesD:
	.incbin "games/tbs/src/map/fab_quays_rooms/tiles_d.4bpp.mtf"
	.balign 4, 0
