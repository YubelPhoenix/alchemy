	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.global Field_Alderwatch_west_home
Field_Alderwatch_west_home:
	map_header 0, 0, 30, 34, 3, 2, 0, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 0xff, 0xff
	map_layer 30, 0, 16, 16, 0, 0, 0xff, 0xff
	map_layer 60, 0, 16, 16, 0, 0, 0xff, 0xff
	map_offset Field_Alderwatch_west_home, .LField_Alderwatch_west_home_METATILES
	map_offset Field_Alderwatch_west_home, .LField_Alderwatch_west_home_SHAPES
	map_offset Field_Alderwatch_west_home, .LField_Alderwatch_west_home_GRID
	map_offset Field_Alderwatch_west_home
	map_offset Field_Alderwatch_west_home
	map_offset Field_Alderwatch_west_home , .LField_Alderwatch_west_home_MARKERS
.LField_Alderwatch_west_home_METATILES:
	.incbin "games/tbs/src/map/alderwatch/village_west_home/metatiles.delta1.lz"
	.balign 4, 0
.LField_Alderwatch_west_home_SHAPES:
	.incbin "games/tbs/src/map/alderwatch/village_west_home/shapes.table.lz"
	.balign 4, 0
.LField_Alderwatch_west_home_GRID:
	.incbin "games/tbs/src/map/alderwatch/village_west_home/map.grid.lz"
	.balign 4, 0
.LField_Alderwatch_west_home_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_Alderwatch_west_home_Palette
Field_Alderwatch_west_home_Palette:
	.incbin "games/tbs/src/map/alderwatch/village_west_home/palette.gbapal.lz"
	.balign 4, 0
	.global Field_Alderwatch_west_home_TilesA
Field_Alderwatch_west_home_TilesA:
	.incbin "games/tbs/src/map/alderwatch/village_west_home/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_Alderwatch_west_home_TilesB
Field_Alderwatch_west_home_TilesB:
	.incbin "games/tbs/src/map/alderwatch/village_west_home/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_Alderwatch_west_home_TilesC
Field_Alderwatch_west_home_TilesC:
	.incbin "games/tbs/src/map/alderwatch/village_west_home/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_Alderwatch_west_home_TilesD
Field_Alderwatch_west_home_TilesD:
	.incbin "games/tbs/src/map/alderwatch/village_west_home/tiles_d.4bpp.mtf"
	.balign 4, 0
