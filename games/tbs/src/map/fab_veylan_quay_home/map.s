	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Rooms from the Lost Age (map 90), rearranged: tools/ashfall_devkit/map_factory/veylan_rooms.py
	.global Field_FabVeylanQuayHome
Field_FabVeylanQuayHome:
	map_header 0, 0, 30, 26, 3, 1, 2, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 30, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 26, 16, 16, 0, 0, 255, 255
	map_offset Field_FabVeylanQuayHome, .LField_FabVeylanQuayHome_METATILES
	map_offset Field_FabVeylanQuayHome, .LField_FabVeylanQuayHome_SHAPES
	map_offset Field_FabVeylanQuayHome, .LField_FabVeylanQuayHome_GRID
	map_offset Field_FabVeylanQuayHome, .LField_FabVeylanQuayHome_ANIMATION
	map_offset Field_FabVeylanQuayHome, .LField_FabVeylanQuayHome_BLEND
	map_offset Field_FabVeylanQuayHome, .LField_FabVeylanQuayHome_MARKERS
.LField_FabVeylanQuayHome_METATILES:
	.incbin "games/tbs/src/map/fab_veylan_quay_home/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabVeylanQuayHome_SHAPES:
	.incbin "games/tbs/src/map/fab_veylan_quay_home/shapes.table.lz"
	.balign 4, 0
.LField_FabVeylanQuayHome_GRID:
	.incbin "games/tbs/src/map/fab_veylan_quay_home/map.grid.lz"
	.balign 4, 0
.LField_FabVeylanQuayHome_ANIMATION:
	.incbin "games/tbs/src/map/fab_veylan_storehouse/tileset_anims.script.lz"
	.balign 4, 0
.LField_FabVeylanQuayHome_BLEND:
	.incbin "games/tbs/src/map/fab_veylan_storehouse/blend.script.lz"
	.balign 4, 0
.LField_FabVeylanQuayHome_MARKERS:
	treasure_spots_end
	.balign 4, 0
