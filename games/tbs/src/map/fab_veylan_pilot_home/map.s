	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Rooms from the Lost Age (map 90), rearranged: tools/ashfall_devkit/map_factory/veylan_rooms.py
	.global Field_FabVeylanPilotHome
Field_FabVeylanPilotHome:
	map_header 0, 0, 108, 70, 3, 1, 2, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 108, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 70, 16, 16, 0, 0, 255, 255
	map_offset Field_FabVeylanPilotHome, .LField_FabVeylanPilotHome_METATILES
	map_offset Field_FabVeylanPilotHome, .LField_FabVeylanPilotHome_SHAPES
	map_offset Field_FabVeylanPilotHome, .LField_FabVeylanPilotHome_GRID
	map_offset Field_FabVeylanPilotHome, .LField_FabVeylanPilotHome_ANIMATION
	map_offset Field_FabVeylanPilotHome, .LField_FabVeylanPilotHome_BLEND
	map_offset Field_FabVeylanPilotHome, .LField_FabVeylanPilotHome_MARKERS
.LField_FabVeylanPilotHome_METATILES:
	.incbin "games/tbs/src/map/fab_veylan_pilot_home/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabVeylanPilotHome_SHAPES:
	.incbin "games/tbs/src/map/fab_veylan_pilot_home/shapes.table.lz"
	.balign 4, 0
.LField_FabVeylanPilotHome_GRID:
	.incbin "games/tbs/src/map/fab_veylan_pilot_home/map.grid.lz"
	.balign 4, 0
.LField_FabVeylanPilotHome_ANIMATION:
	.incbin "games/tbs/src/map/fab_veylan_storehouse/tileset_anims.script.lz"
	.balign 4, 0
.LField_FabVeylanPilotHome_BLEND:
	.incbin "games/tbs/src/map/fab_veylan_storehouse/blend.script.lz"
	.balign 4, 0
.LField_FabVeylanPilotHome_MARKERS:
	treasure_spots_end
	.balign 4, 0
