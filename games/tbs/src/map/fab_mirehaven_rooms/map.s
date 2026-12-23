	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own rooms from Lost Age pieces: tools/ashfall_devkit/map_factory/mirehaven_rooms.py
	.global Field_FabMirehavenRooms
Field_FabMirehavenRooms:
	map_header 0, 0, 64, 60, 3, 1, 2, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 64, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 60, 16, 16, 0, 0, 255, 255
	map_offset Field_FabMirehavenRooms, .LField_FabMirehavenRooms_METATILES
	map_offset Field_FabMirehavenRooms, .LField_FabMirehavenRooms_SHAPES
	map_offset Field_FabMirehavenRooms, .LField_FabMirehavenRooms_GRID
	map_offset Field_FabMirehavenRooms
	map_offset Field_FabMirehavenRooms, .LField_FabMirehavenRooms_BLEND
	map_offset Field_FabMirehavenRooms, .LField_FabMirehavenRooms_MARKERS
.LField_FabMirehavenRooms_METATILES:
	.incbin "games/tbs/src/map/fab_mirehaven_rooms/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabMirehavenRooms_SHAPES:
	.incbin "games/tbs/src/map/fab_mirehaven_rooms/shapes.table.lz"
	.balign 4, 0
.LField_FabMirehavenRooms_GRID:
	.incbin "games/tbs/src/map/fab_mirehaven_rooms/map.grid.lz"
	.balign 4, 0
.LField_FabMirehavenRooms_BLEND:
	.incbin "games/tbs/src/map/fab_veylan_storehouse/blend.script.lz"
	.balign 4, 0
.LField_FabMirehavenRooms_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabMirehavenRooms_Palette
Field_FabMirehavenRooms_Palette:
	.incbin "games/tbs/src/map/fab_mirehaven_rooms/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabMirehavenRooms_TilesA
Field_FabMirehavenRooms_TilesA:
	.incbin "games/tbs/src/map/fab_mirehaven_rooms/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabMirehavenRooms_TilesB
Field_FabMirehavenRooms_TilesB:
	.incbin "games/tbs/src/map/fab_mirehaven_rooms/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabMirehavenRooms_TilesC
Field_FabMirehavenRooms_TilesC:
	.incbin "games/tbs/src/map/fab_mirehaven_rooms/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabMirehavenRooms_TilesD
Field_FabMirehavenRooms_TilesD:
	.incbin "games/tbs/src/map/fab_mirehaven_rooms/tiles_d.4bpp.mtf"
	.balign 4, 0
