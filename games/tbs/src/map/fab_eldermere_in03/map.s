	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own room from Lost Age pieces: tools/ashfall_devkit/map_factory/eldermere_rooms.py
	.global Field_FabEldermereIn03
Field_FabEldermereIn03:
	map_header 0, 0, 28, 26, 3, 1, 2, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 28, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 26, 16, 16, 0, 0, 255, 255
	map_offset Field_FabEldermereIn03, .LField_FabEldermereIn03_METATILES
	map_offset Field_FabEldermereIn03, .LField_FabEldermereIn03_SHAPES
	map_offset Field_FabEldermereIn03, .LField_FabEldermereIn03_GRID
	map_offset Field_FabEldermereIn03, .LField_FabEldermereIn03_ANIMATION
	map_offset Field_FabEldermereIn03, .LField_FabEldermereIn03_BLEND
	map_offset Field_FabEldermereIn03, .LField_FabEldermereIn03_MARKERS
.LField_FabEldermereIn03_METATILES:
	.incbin "games/tbs/src/map/fab_eldermere_in03/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabEldermereIn03_SHAPES:
	.incbin "games/tbs/src/map/fab_eldermere_in03/shapes.table.lz"
	.balign 4, 0
.LField_FabEldermereIn03_GRID:
	.incbin "games/tbs/src/map/fab_eldermere_in03/map.grid.lz"
	.balign 4, 0
.LField_FabEldermereIn03_ANIMATION:
	.incbin "games/tbs/src/map/fab_eldermere_in05/tileset_anims.script.lz"
	.balign 4, 0
.LField_FabEldermereIn03_BLEND:
	.incbin "games/tbs/src/map/fab_veylan_storehouse/blend.script.lz"
	.balign 4, 0
.LField_FabEldermereIn03_MARKERS:
	treasure_spots_end
	.balign 4, 0
