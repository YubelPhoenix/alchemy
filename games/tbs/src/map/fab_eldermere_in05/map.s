	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own room from Lost Age pieces: tools/ashfall_devkit/map_factory/eldermere_rooms.py
	.global Field_FabEldermereIn05
Field_FabEldermereIn05:
	map_header 0, 0, 34, 30, 3, 1, 2, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 34, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 30, 16, 16, 0, 0, 255, 255
	map_offset Field_FabEldermereIn05, .LField_FabEldermereIn05_METATILES
	map_offset Field_FabEldermereIn05, .LField_FabEldermereIn05_SHAPES
	map_offset Field_FabEldermereIn05, .LField_FabEldermereIn05_GRID
	map_offset Field_FabEldermereIn05, .LField_FabEldermereIn05_ANIMATION
	map_offset Field_FabEldermereIn05, .LField_FabEldermereIn05_BLEND
	map_offset Field_FabEldermereIn05, .LField_FabEldermereIn05_MARKERS
.LField_FabEldermereIn05_METATILES:
	.incbin "games/tbs/src/map/fab_eldermere_in05/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabEldermereIn05_SHAPES:
	.incbin "games/tbs/src/map/fab_eldermere_in05/shapes.table.lz"
	.balign 4, 0
.LField_FabEldermereIn05_GRID:
	.incbin "games/tbs/src/map/fab_eldermere_in05/map.grid.lz"
	.balign 4, 0
.LField_FabEldermereIn05_ANIMATION:
	.incbin "games/tbs/src/map/fab_eldermere_in05/tileset_anims.script.lz"
	.balign 4, 0
.LField_FabEldermereIn05_BLEND:
	.incbin "games/tbs/src/map/fab_veylan_storehouse/blend.script.lz"
	.balign 4, 0
.LField_FabEldermereIn05_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabCabinRooms_Palette
Field_FabCabinRooms_Palette:
	.incbin "games/tbs/src/map/fab_eldermere_in05/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabCabinRooms_TilesA
Field_FabCabinRooms_TilesA:
	.incbin "games/tbs/src/map/fab_eldermere_in05/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabCabinRooms_TilesB
Field_FabCabinRooms_TilesB:
	.incbin "games/tbs/src/map/fab_eldermere_in05/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabCabinRooms_TilesC
Field_FabCabinRooms_TilesC:
	.incbin "games/tbs/src/map/fab_eldermere_in05/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabCabinRooms_TilesD
Field_FabCabinRooms_TilesD:
	.incbin "games/tbs/src/map/fab_eldermere_in05/tiles_d.4bpp.mtf"
	.balign 4, 0
