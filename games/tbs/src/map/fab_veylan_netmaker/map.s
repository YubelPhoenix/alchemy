	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Rooms from the Lost Age (map 90), rearranged: tools/ashfall_devkit/map_factory/veylan_rooms.py
	.global Field_FabVeylanNetmaker
Field_FabVeylanNetmaker:
	map_header 0, 0, 30, 22, 3, 1, 2, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 30, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 22, 16, 16, 0, 0, 255, 255
	map_offset Field_FabVeylanNetmaker, .LField_FabVeylanNetmaker_METATILES
	map_offset Field_FabVeylanNetmaker, .LField_FabVeylanNetmaker_SHAPES
	map_offset Field_FabVeylanNetmaker, .LField_FabVeylanNetmaker_GRID
	map_offset Field_FabVeylanNetmaker, .LField_FabVeylanNetmaker_ANIMATION
	map_offset Field_FabVeylanNetmaker, .LField_FabVeylanNetmaker_BLEND
	map_offset Field_FabVeylanNetmaker, .LField_FabVeylanNetmaker_MARKERS
.LField_FabVeylanNetmaker_METATILES:
	.incbin "games/tbs/src/map/fab_veylan_netmaker/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabVeylanNetmaker_SHAPES:
	.incbin "games/tbs/src/map/fab_veylan_netmaker/shapes.table.lz"
	.balign 4, 0
.LField_FabVeylanNetmaker_GRID:
	.incbin "games/tbs/src/map/fab_veylan_netmaker/map.grid.lz"
	.balign 4, 0
.LField_FabVeylanNetmaker_ANIMATION:
	.incbin "games/tbs/src/map/fab_veylan_storehouse/tileset_anims.script.lz"
	.balign 4, 0
.LField_FabVeylanNetmaker_BLEND:
	.incbin "games/tbs/src/map/fab_veylan_storehouse/blend.script.lz"
	.balign 4, 0
.LField_FabVeylanNetmaker_MARKERS:
	treasure_spots_end
	.balign 4, 0
