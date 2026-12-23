	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Rooms from the Lost Age (map 90), rearranged: tools/ashfall_devkit/map_factory/veylan_rooms.py
	.global Field_FabVeylanStorehouse
Field_FabVeylanStorehouse:
	map_header 0, 0, 30, 26, 3, 1, 2, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 30, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 26, 16, 16, 0, 0, 255, 255
	map_offset Field_FabVeylanStorehouse, .LField_FabVeylanStorehouse_METATILES
	map_offset Field_FabVeylanStorehouse, .LField_FabVeylanStorehouse_SHAPES
	map_offset Field_FabVeylanStorehouse, .LField_FabVeylanStorehouse_GRID
	map_offset Field_FabVeylanStorehouse, .LField_FabVeylanStorehouse_ANIMATION
	map_offset Field_FabVeylanStorehouse, .LField_FabVeylanStorehouse_BLEND
	map_offset Field_FabVeylanStorehouse, .LField_FabVeylanStorehouse_MARKERS
.LField_FabVeylanStorehouse_METATILES:
	.incbin "games/tbs/src/map/fab_veylan_storehouse/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabVeylanStorehouse_SHAPES:
	.incbin "games/tbs/src/map/fab_veylan_storehouse/shapes.table.lz"
	.balign 4, 0
.LField_FabVeylanStorehouse_GRID:
	.incbin "games/tbs/src/map/fab_veylan_storehouse/map.grid.lz"
	.balign 4, 0
.LField_FabVeylanStorehouse_ANIMATION:
	.incbin "games/tbs/src/map/fab_veylan_storehouse/tileset_anims.script.lz"
	.balign 4, 0
.LField_FabVeylanStorehouse_BLEND:
	.incbin "games/tbs/src/map/fab_veylan_storehouse/blend.script.lz"
	.balign 4, 0
.LField_FabVeylanStorehouse_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabVeylanRooms_Palette
Field_FabVeylanRooms_Palette:
	.incbin "games/tbs/src/map/fab_veylan_storehouse/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabVeylanRooms_TilesA
Field_FabVeylanRooms_TilesA:
	.incbin "games/tbs/src/map/fab_veylan_storehouse/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabVeylanRooms_TilesB
Field_FabVeylanRooms_TilesB:
	.incbin "games/tbs/src/map/fab_veylan_storehouse/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabVeylanRooms_TilesC
Field_FabVeylanRooms_TilesC:
	.incbin "games/tbs/src/map/fab_veylan_storehouse/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabVeylanRooms_TilesD
Field_FabVeylanRooms_TilesD:
	.incbin "games/tbs/src/map/fab_veylan_storehouse/tiles_d.4bpp.mtf"
	.balign 4, 0
