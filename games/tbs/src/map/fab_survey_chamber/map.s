	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own place, in the masonry of the Lost Age: tools/ashfall_devkit/map_factory/survey_ancients.py
	.global Field_FabSurveyChamber
Field_FabSurveyChamber:
	map_header 0, 0, 60, 58, 2, 1, 3, 1, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 60, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 58, 16, 16, 0, 0, 255, 255
	map_offset Field_FabSurveyChamber, .LField_FabSurveyChamber_METATILES
	map_offset Field_FabSurveyChamber, .LField_FabSurveyChamber_SHAPES
	map_offset Field_FabSurveyChamber, .LField_FabSurveyChamber_GRID
	map_offset Field_FabSurveyChamber
	map_offset Field_FabSurveyChamber
	map_offset Field_FabSurveyChamber, .LField_FabSurveyChamber_MARKERS
.LField_FabSurveyChamber_METATILES:
	.incbin "games/tbs/src/map/fab_survey_chamber/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabSurveyChamber_SHAPES:
	.incbin "games/tbs/src/map/fab_survey_chamber/shapes.table.lz"
	.balign 4, 0
.LField_FabSurveyChamber_GRID:
	.incbin "games/tbs/src/map/fab_survey_chamber/map.grid.lz"
	.balign 4, 0
.LField_FabSurveyChamber_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabSurveyChamber_Palette
Field_FabSurveyChamber_Palette:
	.incbin "games/tbs/src/map/fab_survey_chamber/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabSurveyChamber_TilesA
Field_FabSurveyChamber_TilesA:
	.incbin "games/tbs/src/map/fab_survey_chamber/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabSurveyChamber_TilesB
Field_FabSurveyChamber_TilesB:
	.incbin "games/tbs/src/map/fab_survey_chamber/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabSurveyChamber_TilesC
Field_FabSurveyChamber_TilesC:
	.incbin "games/tbs/src/map/fab_survey_chamber/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabSurveyChamber_TilesD
Field_FabSurveyChamber_TilesD:
	.incbin "games/tbs/src/map/fab_survey_chamber/tiles_d.4bpp.mtf"
	.balign 4, 0
