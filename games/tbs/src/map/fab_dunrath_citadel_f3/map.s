	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own place, in the masonry of the Lost Age: tools/ashfall_devkit/map_factory/dunrath_halls.py
	.global Field_FabDunrathCitadelF3
Field_FabDunrathCitadelF3:
	map_header 0, 0, 104, 88, 2, 1, 3, 1, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 104, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 106, 16, 16, 0, 0, 255, 255
	map_offset Field_FabDunrathCitadelF3, .LField_FabDunrathCitadelF3_METATILES
	map_offset Field_FabDunrathCitadelF3, .LField_FabDunrathCitadelF3_SHAPES
	map_offset Field_FabDunrathCitadelF3, .LField_FabDunrathCitadelF3_GRID
	map_offset Field_FabDunrathCitadelF3
	map_offset Field_FabDunrathCitadelF3
	map_offset Field_FabDunrathCitadelF3, .LField_FabDunrathCitadelF3_MARKERS
.LField_FabDunrathCitadelF3_METATILES:
	.incbin "games/tbs/src/map/fab_dunrath_citadel_f3/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabDunrathCitadelF3_SHAPES:
	.incbin "games/tbs/src/map/fab_dunrath_citadel_f3/shapes.table.lz"
	.balign 4, 0
.LField_FabDunrathCitadelF3_GRID:
	.incbin "games/tbs/src/map/fab_dunrath_citadel_f3/map.grid.lz"
	.balign 4, 0
.LField_FabDunrathCitadelF3_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabDunrathCitadelF3_Palette
Field_FabDunrathCitadelF3_Palette:
	.incbin "games/tbs/src/map/fab_dunrath_citadel_f3/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabDunrathCitadelF3_TilesA
Field_FabDunrathCitadelF3_TilesA:
	.incbin "games/tbs/src/map/fab_dunrath_citadel_f3/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabDunrathCitadelF3_TilesB
Field_FabDunrathCitadelF3_TilesB:
	.incbin "games/tbs/src/map/fab_dunrath_citadel_f3/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabDunrathCitadelF3_TilesC
Field_FabDunrathCitadelF3_TilesC:
	.incbin "games/tbs/src/map/fab_dunrath_citadel_f3/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabDunrathCitadelF3_TilesD
Field_FabDunrathCitadelF3_TilesD:
	.incbin "games/tbs/src/map/fab_dunrath_citadel_f3/tiles_d.4bpp.mtf"
	.balign 4, 0
