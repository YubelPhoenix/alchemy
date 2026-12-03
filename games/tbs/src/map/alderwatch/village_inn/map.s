	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.global Field_Alderwatch_inn
Field_Alderwatch_inn:
	map_header 0, 0, 46, 28, 3, 2, 0, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 0xff, 0xff
	map_layer 46, 0, 16, 16, 0, 0, 0xff, 0xff
	map_layer 92, 0, 16, 16, 0, 0, 0xff, 0xff
	map_offset Field_Alderwatch_inn, .LField_Alderwatch_inn_METATILES
	map_offset Field_Alderwatch_inn, .LField_Alderwatch_inn_SHAPES
	map_offset Field_Alderwatch_inn, .LField_Alderwatch_inn_GRID
	map_offset Field_Alderwatch_inn
	map_offset Field_Alderwatch_inn
	map_offset Field_Alderwatch_inn , .LField_Alderwatch_inn_MARKERS
.LField_Alderwatch_inn_METATILES:
	.incbin "games/tbs/src/map/alderwatch/village_inn/metatiles.delta1.lz"
	.balign 4, 0
.LField_Alderwatch_inn_SHAPES:
	.incbin "games/tbs/src/map/alderwatch/village_inn/shapes.table.lz"
	.balign 4, 0
.LField_Alderwatch_inn_GRID:
	.incbin "games/tbs/src/map/alderwatch/village_inn/map.grid.lz"
	.balign 4, 0
.LField_Alderwatch_inn_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_Alderwatch_inn_Palette
Field_Alderwatch_inn_Palette:
	.incbin "games/tbs/src/map/alderwatch/village_inn/palette.gbapal.lz"
	.balign 4, 0
	.global Field_Alderwatch_inn_TilesA
Field_Alderwatch_inn_TilesA:
	.incbin "games/tbs/src/map/alderwatch/village_inn/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_Alderwatch_inn_TilesB
Field_Alderwatch_inn_TilesB:
	.incbin "games/tbs/src/map/alderwatch/village_inn/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_Alderwatch_inn_TilesC
Field_Alderwatch_inn_TilesC:
	.incbin "games/tbs/src/map/alderwatch/village_inn/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_Alderwatch_inn_TilesD
Field_Alderwatch_inn_TilesD:
	.incbin "games/tbs/src/map/alderwatch/village_inn/tiles_d.4bpp.mtf"
	.balign 4, 0
