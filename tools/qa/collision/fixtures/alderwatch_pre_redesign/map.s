	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.global Field_Alderwatch_Exterior
Field_Alderwatch_Exterior:
	map_header 0, 0, 72, 82, 3, 2, 1, 1, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 0xff, 0xff
	map_layer 128, 0, 16, 16, 0, 0, 0xff, 0xff
	map_layer 0, 128, 16, 16, 0, 0, 0xff, 0xff
	map_offset Field_Alderwatch_Exterior, .LField_Alderwatch_Exterior_METATILES
	map_offset Field_Alderwatch_Exterior, .LField_Alderwatch_Exterior_SHAPES
	map_offset Field_Alderwatch_Exterior, .LField_Alderwatch_Exterior_GRID
	map_offset Field_Alderwatch_Exterior, .LField_Alderwatch_Exterior_ANIMATION
	map_offset Field_Alderwatch_Exterior
	map_offset Field_Alderwatch_Exterior , .LField_Alderwatch_Exterior_MARKERS
.LField_Alderwatch_Exterior_METATILES:
	.incbin "games/tbs/src/map/alderwatch/exterior/metatiles.delta1.lz"
	.balign 4, 0
.LField_Alderwatch_Exterior_SHAPES:
	.incbin "games/tbs/src/map/alderwatch/exterior/shapes.table.lz"
	.balign 4, 0
.LField_Alderwatch_Exterior_GRID:
	.incbin "games/tbs/src/map/alderwatch/exterior/map.grid.lz"
	.balign 4, 0
.LField_Alderwatch_Exterior_ANIMATION:
	.incbin "games/tbs/src/map/alderwatch/exterior/tileset_anims.script.lz"
	.balign 4, 0
.LField_Alderwatch_Exterior_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_Alderwatch_Exterior_Palette
Field_Alderwatch_Exterior_Palette:
	.incbin "games/tbs/src/map/alderwatch/exterior/palette.gbapal.lz"
	.balign 4, 0
	.global Field_Alderwatch_Exterior_TilesA
Field_Alderwatch_Exterior_TilesA:
	.incbin "games/tbs/src/map/alderwatch/exterior/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_Alderwatch_Exterior_TilesB
Field_Alderwatch_Exterior_TilesB:
	.incbin "games/tbs/src/map/alderwatch/exterior/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_Alderwatch_Exterior_TilesC
Field_Alderwatch_Exterior_TilesC:
	.incbin "games/tbs/src/map/alderwatch/exterior/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_Alderwatch_Exterior_TilesD
Field_Alderwatch_Exterior_TilesD:
	.incbin "games/tbs/src/map/alderwatch/exterior/tiles_d.4bpp.mtf"
	.balign 4, 0
