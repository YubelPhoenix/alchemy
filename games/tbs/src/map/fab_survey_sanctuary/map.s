	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own place, in the masonry of the Lost Age: tools/ashfall_devkit/map_factory/survey_ancients.py
	.global Field_FabSurveySanctuary
Field_FabSurveySanctuary:
	map_header 0, 0, 60, 52, 2, 1, 3, 1, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 60, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 52, 16, 16, 0, 0, 255, 255
	map_offset Field_FabSurveySanctuary, .LField_FabSurveySanctuary_METATILES
	map_offset Field_FabSurveySanctuary, .LField_FabSurveySanctuary_SHAPES
	map_offset Field_FabSurveySanctuary, .LField_FabSurveySanctuary_GRID
	map_offset Field_FabSurveySanctuary
	map_offset Field_FabSurveySanctuary
	map_offset Field_FabSurveySanctuary, .LField_FabSurveySanctuary_MARKERS
.LField_FabSurveySanctuary_METATILES:
	.incbin "games/tbs/src/map/fab_survey_sanctuary/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabSurveySanctuary_SHAPES:
	.incbin "games/tbs/src/map/fab_survey_sanctuary/shapes.table.lz"
	.balign 4, 0
.LField_FabSurveySanctuary_GRID:
	.incbin "games/tbs/src/map/fab_survey_sanctuary/map.grid.lz"
	.balign 4, 0
.LField_FabSurveySanctuary_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabSurveySanctuary_Palette
Field_FabSurveySanctuary_Palette:
	.incbin "games/tbs/src/map/fab_survey_sanctuary/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabSurveySanctuary_TilesA
Field_FabSurveySanctuary_TilesA:
	.incbin "games/tbs/src/map/fab_survey_sanctuary/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabSurveySanctuary_TilesB
Field_FabSurveySanctuary_TilesB:
	.incbin "games/tbs/src/map/fab_survey_sanctuary/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabSurveySanctuary_TilesC
Field_FabSurveySanctuary_TilesC:
	.incbin "games/tbs/src/map/fab_survey_sanctuary/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabSurveySanctuary_TilesD
Field_FabSurveySanctuary_TilesD:
	.incbin "games/tbs/src/map/fab_survey_sanctuary/tiles_d.4bpp.mtf"
	.balign 4, 0
