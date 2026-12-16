	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
	.global Field_EditorKalaySurveyExcavationOriginal
Field_EditorKalaySurveyExcavationOriginal:
	map_header 0, 0, 76, 72, 3, 1, 2, 1, 1, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 76, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 72, 16, 16, 0, 0, 255, 255
	map_offset Field_EditorKalaySurveyExcavationOriginal, .LField_EditorKalaySurveyExcavationOriginal_METATILES
	map_offset Field_EditorKalaySurveyExcavationOriginal, .LField_EditorKalaySurveyExcavationOriginal_SHAPES
	map_offset Field_EditorKalaySurveyExcavationOriginal, .LField_EditorKalaySurveyExcavationOriginal_GRID
	map_offset Field_EditorKalaySurveyExcavationOriginal, .LField_EditorKalaySurveyExcavationOriginal_ANIMATION
	map_offset Field_EditorKalaySurveyExcavationOriginal, .LField_EditorKalaySurveyExcavationOriginal_BLEND
	map_offset Field_EditorKalaySurveyExcavationOriginal, .LField_EditorKalaySurveyExcavationOriginal_MARKERS
.LField_EditorKalaySurveyExcavationOriginal_METATILES:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyexcavationoriginal/metatiles.delta1.lz"
	.balign 4, 0
.LField_EditorKalaySurveyExcavationOriginal_SHAPES:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyexcavationoriginal/shapes.table.lz"
	.balign 4, 0
.LField_EditorKalaySurveyExcavationOriginal_GRID:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyexcavationoriginal/map.grid.lz"
	.balign 4, 0
.LField_EditorKalaySurveyExcavationOriginal_ANIMATION:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyexcavationoriginal/tileset_anims.script.lz"
	.balign 4, 0
.LField_EditorKalaySurveyExcavationOriginal_BLEND:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyexcavationoriginal/blend.script.lz"
	.balign 4, 0
.LField_EditorKalaySurveyExcavationOriginal_MARKERS:
	treasure_spot 17, 10, 101
	treasure_spots_end
	.balign 4, 0
	.global Tileset_EditorKalaySurveyExcavationOriginalPalette
Tileset_EditorKalaySurveyExcavationOriginalPalette:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyexcavationoriginal/palette.gbapal.lz"
	.balign 4, 0
	.global Tileset_EditorKalaySurveyExcavationOriginalTilesA
Tileset_EditorKalaySurveyExcavationOriginalTilesA:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyexcavationoriginal/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorKalaySurveyExcavationOriginalTilesB
Tileset_EditorKalaySurveyExcavationOriginalTilesB:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyexcavationoriginal/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorKalaySurveyExcavationOriginalTilesC
Tileset_EditorKalaySurveyExcavationOriginalTilesC:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyexcavationoriginal/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorKalaySurveyExcavationOriginalTilesD
Tileset_EditorKalaySurveyExcavationOriginalTilesD:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyexcavationoriginal/tiles_d.4bpp.mtf"
	.balign 4, 0
