	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own room from Lost Age pieces: tools/ashfall_devkit/map_factory/eldermere_rooms.py
	.global Field_FabEldermereIn02
Field_FabEldermereIn02:
	map_header 0, 0, 32, 32, 3, 1, 2, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 32, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 32, 16, 16, 0, 0, 255, 255
	map_offset Field_FabEldermereIn02, .LField_FabEldermereIn02_METATILES
	map_offset Field_FabEldermereIn02, .LField_FabEldermereIn02_SHAPES
	map_offset Field_FabEldermereIn02, .LField_FabEldermereIn02_GRID
	map_offset Field_FabEldermereIn02, .LField_FabEldermereIn02_ANIMATION
	map_offset Field_FabEldermereIn02, .LField_FabEldermereIn02_BLEND
	map_offset Field_FabEldermereIn02, .LField_FabEldermereIn02_MARKERS
.LField_FabEldermereIn02_METATILES:
	.incbin "games/tbs/src/map/fab_eldermere_in02/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabEldermereIn02_SHAPES:
	.incbin "games/tbs/src/map/fab_eldermere_in02/shapes.table.lz"
	.balign 4, 0
.LField_FabEldermereIn02_GRID:
	.incbin "games/tbs/src/map/fab_eldermere_in02/map.grid.lz"
	.balign 4, 0
.LField_FabEldermereIn02_ANIMATION:
	.incbin "games/tbs/src/map/fab_eldermere_in05/tileset_anims.script.lz"
	.balign 4, 0
.LField_FabEldermereIn02_BLEND:
	.incbin "games/tbs/src/map/fab_veylan_storehouse/blend.script.lz"
	.balign 4, 0
.LField_FabEldermereIn02_MARKERS:
	treasure_spots_end
	.balign 4, 0
