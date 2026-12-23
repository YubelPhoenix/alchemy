	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own room from Lost Age pieces: tools/ashfall_devkit/map_factory/eldermere_rooms.py
	.global Field_FabEldermereIn01
Field_FabEldermereIn01:
	map_header 0, 0, 28, 28, 3, 1, 2, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 28, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 28, 16, 16, 0, 0, 255, 255
	map_offset Field_FabEldermereIn01, .LField_FabEldermereIn01_METATILES
	map_offset Field_FabEldermereIn01, .LField_FabEldermereIn01_SHAPES
	map_offset Field_FabEldermereIn01, .LField_FabEldermereIn01_GRID
	map_offset Field_FabEldermereIn01, .LField_FabEldermereIn01_ANIMATION
	map_offset Field_FabEldermereIn01, .LField_FabEldermereIn01_BLEND
	map_offset Field_FabEldermereIn01, .LField_FabEldermereIn01_MARKERS
.LField_FabEldermereIn01_METATILES:
	.incbin "games/tbs/src/map/fab_eldermere_in01/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabEldermereIn01_SHAPES:
	.incbin "games/tbs/src/map/fab_eldermere_in01/shapes.table.lz"
	.balign 4, 0
.LField_FabEldermereIn01_GRID:
	.incbin "games/tbs/src/map/fab_eldermere_in01/map.grid.lz"
	.balign 4, 0
.LField_FabEldermereIn01_ANIMATION:
	.incbin "games/tbs/src/map/fab_eldermere_in05/tileset_anims.script.lz"
	.balign 4, 0
.LField_FabEldermereIn01_BLEND:
	.incbin "games/tbs/src/map/fab_veylan_storehouse/blend.script.lz"
	.balign 4, 0
.LField_FabEldermereIn01_MARKERS:
	treasure_spots_end
	.balign 4, 0
