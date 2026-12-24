	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own plan in the Lost Age's rock and water: tools/ashfall_devkit/map_factory/survey.py
	.global Field_FabSurvey
Field_FabSurvey:
	map_header 0, 0, 124, 76, 3, 1, 2, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 124, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 76, 16, 16, 0, 0, 255, 255
	map_offset Field_FabSurvey, .LField_FabSurvey_METATILES
	map_offset Field_FabSurvey, .LField_FabSurvey_SHAPES
	map_offset Field_FabSurvey, .LField_FabSurvey_GRID
	map_offset Field_FabSurvey, .LField_FabSurvey_ANIMATION
	map_offset Field_FabSurvey, .LField_FabSurvey_BLEND
	map_offset Field_FabSurvey, .LField_FabSurvey_MARKERS
.LField_FabSurvey_METATILES:
	.incbin "games/tbs/src/map/fab_survey/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabSurvey_SHAPES:
	.incbin "games/tbs/src/map/fab_survey/shapes.table.lz"
	.balign 4, 0
.LField_FabSurvey_GRID:
	.incbin "games/tbs/src/map/fab_survey/map.grid.lz"
	.balign 4, 0
.LField_FabSurvey_ANIMATION:
	.incbin "games/tbs/src/map/fab_survey/tileset_anims.script.lz"
	.balign 4, 0
.LField_FabSurvey_BLEND:
	.incbin "games/tbs/src/map/fab_veylan_storehouse/blend.script.lz"
	.balign 4, 0
.LField_FabSurvey_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabSurvey_Palette
Field_FabSurvey_Palette:
	.incbin "games/tbs/src/map/fab_survey/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabSurvey_TilesA
Field_FabSurvey_TilesA:
	.incbin "games/tbs/src/map/fab_survey/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabSurvey_TilesB
Field_FabSurvey_TilesB:
	.incbin "games/tbs/src/map/fab_survey/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabSurvey_TilesC
Field_FabSurvey_TilesC:
	.incbin "games/tbs/src/map/fab_survey/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabSurvey_TilesD
Field_FabSurvey_TilesD:
	.incbin "games/tbs/src/map/fab_survey/tiles_d.4bpp.mtf"
	.balign 4, 0
