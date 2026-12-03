	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.global Field_Alderwatch_east_home
Field_Alderwatch_east_home:
	map_header 0, 0, 34, 32, 3, 2, 0, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 0xff, 0xff
	map_layer 34, 0, 16, 16, 0, 0, 0xff, 0xff
	map_layer 68, 0, 16, 16, 0, 0, 0xff, 0xff
	map_offset Field_Alderwatch_east_home, .LField_Alderwatch_east_home_METATILES
	map_offset Field_Alderwatch_east_home, .LField_Alderwatch_east_home_SHAPES
	map_offset Field_Alderwatch_east_home, .LField_Alderwatch_east_home_GRID
	map_offset Field_Alderwatch_east_home
	map_offset Field_Alderwatch_east_home
	map_offset Field_Alderwatch_east_home , .LField_Alderwatch_east_home_MARKERS
.LField_Alderwatch_east_home_METATILES:
	.incbin "games/tbs/src/map/alderwatch/village_east_home/metatiles.delta1.lz"
	.balign 4, 0
.LField_Alderwatch_east_home_SHAPES:
	.incbin "games/tbs/src/map/alderwatch/village_east_home/shapes.table.lz"
	.balign 4, 0
.LField_Alderwatch_east_home_GRID:
	.incbin "games/tbs/src/map/alderwatch/village_east_home/map.grid.lz"
	.balign 4, 0
.LField_Alderwatch_east_home_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_Alderwatch_east_home_Palette
Field_Alderwatch_east_home_Palette:
	.incbin "games/tbs/src/map/alderwatch/village_east_home/palette.gbapal.lz"
	.balign 4, 0
	.global Field_Alderwatch_east_home_TilesA
Field_Alderwatch_east_home_TilesA:
	.incbin "games/tbs/src/map/alderwatch/village_east_home/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_Alderwatch_east_home_TilesB
Field_Alderwatch_east_home_TilesB:
	.incbin "games/tbs/src/map/alderwatch/village_east_home/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_Alderwatch_east_home_TilesC
Field_Alderwatch_east_home_TilesC:
	.incbin "games/tbs/src/map/alderwatch/village_east_home/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_Alderwatch_east_home_TilesD
Field_Alderwatch_east_home_TilesD:
	.incbin "games/tbs/src/map/alderwatch/village_east_home/tiles_d.4bpp.mtf"
	.balign 4, 0
