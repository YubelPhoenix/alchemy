	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.global Field_Alderwatch_hall
Field_Alderwatch_hall:
	map_header 0, 0, 30, 30, 3, 2, 0, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 0xff, 0xff
	map_layer 30, 0, 16, 16, 0, 0, 0xff, 0xff
	map_layer 60, 0, 16, 16, 0, 0, 0xff, 0xff
	map_offset Field_Alderwatch_hall, .LField_Alderwatch_hall_METATILES
	map_offset Field_Alderwatch_hall, .LField_Alderwatch_hall_SHAPES
	map_offset Field_Alderwatch_hall, .LField_Alderwatch_hall_GRID
	map_offset Field_Alderwatch_hall
	map_offset Field_Alderwatch_hall
	map_offset Field_Alderwatch_hall , .LField_Alderwatch_hall_MARKERS
.LField_Alderwatch_hall_METATILES:
	.incbin "games/tbs/src/map/alderwatch/village_hall/metatiles.delta1.lz"
	.balign 4, 0
.LField_Alderwatch_hall_SHAPES:
	.incbin "games/tbs/src/map/alderwatch/village_hall/shapes.table.lz"
	.balign 4, 0
.LField_Alderwatch_hall_GRID:
	.incbin "games/tbs/src/map/alderwatch/village_hall/map.grid.lz"
	.balign 4, 0
.LField_Alderwatch_hall_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_Alderwatch_hall_Palette
Field_Alderwatch_hall_Palette:
	.incbin "games/tbs/src/map/alderwatch/village_hall/palette.gbapal.lz"
	.balign 4, 0
	.global Field_Alderwatch_hall_TilesA
Field_Alderwatch_hall_TilesA:
	.incbin "games/tbs/src/map/alderwatch/village_hall/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_Alderwatch_hall_TilesB
Field_Alderwatch_hall_TilesB:
	.incbin "games/tbs/src/map/alderwatch/village_hall/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_Alderwatch_hall_TilesC
Field_Alderwatch_hall_TilesC:
	.incbin "games/tbs/src/map/alderwatch/village_hall/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_Alderwatch_hall_TilesD
Field_Alderwatch_hall_TilesD:
	.incbin "games/tbs/src/map/alderwatch/village_hall/tiles_d.4bpp.mtf"
	.balign 4, 0
