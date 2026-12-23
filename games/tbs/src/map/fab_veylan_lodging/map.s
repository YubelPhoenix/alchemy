	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Rooms from the Lost Age (map 90), rearranged: tools/ashfall_devkit/map_factory/veylan_rooms.py
	.global Field_FabVeylanLodging
Field_FabVeylanLodging:
	map_header 0, 0, 30, 26, 3, 1, 2, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 30, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 26, 16, 16, 0, 0, 255, 255
	map_offset Field_FabVeylanLodging, .LField_FabVeylanLodging_METATILES
	map_offset Field_FabVeylanLodging, .LField_FabVeylanLodging_SHAPES
	map_offset Field_FabVeylanLodging, .LField_FabVeylanLodging_GRID
	map_offset Field_FabVeylanLodging, .LField_FabVeylanLodging_ANIMATION
	map_offset Field_FabVeylanLodging, .LField_FabVeylanLodging_BLEND
	map_offset Field_FabVeylanLodging, .LField_FabVeylanLodging_MARKERS
.LField_FabVeylanLodging_METATILES:
	.incbin "games/tbs/src/map/fab_veylan_lodging/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabVeylanLodging_SHAPES:
	.incbin "games/tbs/src/map/fab_veylan_lodging/shapes.table.lz"
	.balign 4, 0
.LField_FabVeylanLodging_GRID:
	.incbin "games/tbs/src/map/fab_veylan_lodging/map.grid.lz"
	.balign 4, 0
.LField_FabVeylanLodging_ANIMATION:
	.incbin "games/tbs/src/map/fab_veylan_storehouse/tileset_anims.script.lz"
	.balign 4, 0
.LField_FabVeylanLodging_BLEND:
	.incbin "games/tbs/src/map/fab_veylan_storehouse/blend.script.lz"
	.balign 4, 0
.LField_FabVeylanLodging_MARKERS:
	treasure_spots_end
	.balign 4, 0
