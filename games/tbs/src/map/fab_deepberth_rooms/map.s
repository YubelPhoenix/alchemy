	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own rooms from Lost Age pieces: tools/ashfall_devkit/map_factory/deepberth_rooms.py
	.global Field_FabDeepberthRooms
Field_FabDeepberthRooms:
	map_header 0, 0, 122, 104, 3, 1, 2, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 122, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 104, 16, 16, 0, 0, 255, 255
	map_offset Field_FabDeepberthRooms, .LField_FabDeepberthRooms_METATILES
	map_offset Field_FabDeepberthRooms, .LField_FabDeepberthRooms_SHAPES
	map_offset Field_FabDeepberthRooms, .LField_FabDeepberthRooms_GRID
	map_offset Field_FabDeepberthRooms, .LField_FabDeepberthRooms_ANIMATION
	map_offset Field_FabDeepberthRooms, .LField_FabDeepberthRooms_BLEND
	map_offset Field_FabDeepberthRooms, .LField_FabDeepberthRooms_MARKERS
.LField_FabDeepberthRooms_METATILES:
	.incbin "games/tbs/src/map/fab_deepberth_rooms/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabDeepberthRooms_SHAPES:
	.incbin "games/tbs/src/map/fab_deepberth_rooms/shapes.table.lz"
	.balign 4, 0
.LField_FabDeepberthRooms_GRID:
	.incbin "games/tbs/src/map/fab_deepberth_rooms/map.grid.lz"
	.balign 4, 0
.LField_FabDeepberthRooms_ANIMATION:
	.incbin "games/tbs/src/map/fab_deepberth_rooms/tileset_anims.script.lz"
	.balign 4, 0
.LField_FabDeepberthRooms_BLEND:
	.incbin "games/tbs/src/map/fab_veylan_storehouse/blend.script.lz"
	.balign 4, 0
.LField_FabDeepberthRooms_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabDeepberthRooms_Palette
Field_FabDeepberthRooms_Palette:
	.incbin "games/tbs/src/map/fab_deepberth_rooms/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabDeepberthRooms_TilesA
Field_FabDeepberthRooms_TilesA:
	.incbin "games/tbs/src/map/fab_deepberth_rooms/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabDeepberthRooms_TilesB
Field_FabDeepberthRooms_TilesB:
	.incbin "games/tbs/src/map/fab_deepberth_rooms/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabDeepberthRooms_TilesC
Field_FabDeepberthRooms_TilesC:
	.incbin "games/tbs/src/map/fab_deepberth_rooms/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabDeepberthRooms_TilesD
Field_FabDeepberthRooms_TilesD:
	.incbin "games/tbs/src/map/fab_deepberth_rooms/tiles_d.4bpp.mtf"
	.balign 4, 0
