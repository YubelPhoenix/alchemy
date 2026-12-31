	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own place, in the masonry of the Lost Age: tools/ashfall_devkit/map_factory/dunrath_halls.py
	.global Field_FabDunrathCitadelF1
Field_FabDunrathCitadelF1:
	map_header 0, 0, 104, 88, 2, 1, 3, 1, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 104, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 88, 16, 16, 0, 0, 255, 255
	map_offset Field_FabDunrathCitadelF1, .LField_FabDunrathCitadelF1_METATILES
	map_offset Field_FabDunrathCitadelF1, .LField_FabDunrathCitadelF1_SHAPES
	map_offset Field_FabDunrathCitadelF1, .LField_FabDunrathCitadelF1_GRID
	map_offset Field_FabDunrathCitadelF1
	map_offset Field_FabDunrathCitadelF1
	map_offset Field_FabDunrathCitadelF1, .LField_FabDunrathCitadelF1_MARKERS
.LField_FabDunrathCitadelF1_METATILES:
	.incbin "games/tbs/src/map/fab_dunrath_citadel_f1/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabDunrathCitadelF1_SHAPES:
	.incbin "games/tbs/src/map/fab_dunrath_citadel_f1/shapes.table.lz"
	.balign 4, 0
.LField_FabDunrathCitadelF1_GRID:
	.incbin "games/tbs/src/map/fab_dunrath_citadel_f1/map.grid.lz"
	.balign 4, 0
.LField_FabDunrathCitadelF1_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabDunrathCitadelF1_Palette
Field_FabDunrathCitadelF1_Palette:
	.incbin "games/tbs/src/map/fab_dunrath_citadel_f1/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabDunrathCitadelF1_TilesA
Field_FabDunrathCitadelF1_TilesA:
	.incbin "games/tbs/src/map/fab_dunrath_citadel_f1/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabDunrathCitadelF1_TilesB
Field_FabDunrathCitadelF1_TilesB:
	.incbin "games/tbs/src/map/fab_dunrath_citadel_f1/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabDunrathCitadelF1_TilesC
Field_FabDunrathCitadelF1_TilesC:
	.incbin "games/tbs/src/map/fab_dunrath_citadel_f1/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabDunrathCitadelF1_TilesD
Field_FabDunrathCitadelF1_TilesD:
	.incbin "games/tbs/src/map/fab_dunrath_citadel_f1/tiles_d.4bpp.mtf"
	.balign 4, 0
