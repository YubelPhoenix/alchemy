	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
	.global Field_EditorKalaySurveyEntranceStudy
Field_EditorKalaySurveyEntranceStudy:
	map_header 0, 0, 48, 44, 3, 2, 1, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 48, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 44, 16, 16, 0, 0, 255, 255
	map_offset Field_EditorKalaySurveyEntranceStudy, .LField_EditorKalaySurveyEntranceStudy_METATILES
	map_offset Field_EditorKalaySurveyEntranceStudy, .LField_EditorKalaySurveyEntranceStudy_SHAPES
	map_offset Field_EditorKalaySurveyEntranceStudy, .LField_EditorKalaySurveyEntranceStudy_GRID
	map_offset Field_EditorKalaySurveyEntranceStudy, .LField_EditorKalaySurveyEntranceStudy_ANIMATION
	map_offset Field_EditorKalaySurveyEntranceStudy, .LField_EditorKalaySurveyEntranceStudy_BLEND
	map_offset Field_EditorKalaySurveyEntranceStudy, .LField_EditorKalaySurveyEntranceStudy_MARKERS
.LField_EditorKalaySurveyEntranceStudy_METATILES:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyentrancestudy/metatiles.delta1.lz"
	.balign 4, 0
.LField_EditorKalaySurveyEntranceStudy_SHAPES:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyentrancestudy/shapes.table.lz"
	.balign 4, 0
.LField_EditorKalaySurveyEntranceStudy_GRID:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyentrancestudy/map.grid.lz"
	.balign 4, 0
.LField_EditorKalaySurveyEntranceStudy_ANIMATION:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyentrancestudy/tileset_anims.script.lz"
	.balign 4, 0
.LField_EditorKalaySurveyEntranceStudy_BLEND:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyentrancestudy/blend.script.lz"
	.balign 4, 0
.LField_EditorKalaySurveyEntranceStudy_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Tileset_EditorKalaySurveyEntranceStudyPalette
Tileset_EditorKalaySurveyEntranceStudyPalette:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyentrancestudy/palette.gbapal.lz"
	.balign 4, 0
	.global Tileset_EditorKalaySurveyEntranceStudyTilesA
Tileset_EditorKalaySurveyEntranceStudyTilesA:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyentrancestudy/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorKalaySurveyEntranceStudyTilesB
Tileset_EditorKalaySurveyEntranceStudyTilesB:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyentrancestudy/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorKalaySurveyEntranceStudyTilesC
Tileset_EditorKalaySurveyEntranceStudyTilesC:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyentrancestudy/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorKalaySurveyEntranceStudyTilesD
Tileset_EditorKalaySurveyEntranceStudyTilesD:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyentrancestudy/tiles_d.4bpp.mtf"
	.balign 4, 0
