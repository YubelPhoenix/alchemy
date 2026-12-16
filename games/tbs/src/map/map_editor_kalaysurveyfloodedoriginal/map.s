	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
	.global Field_EditorKalaySurveyFloodedOriginal
Field_EditorKalaySurveyFloodedOriginal:
	map_header 0, 0, 68, 64, 3, 2, 1, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 68, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 64, 16, 16, 0, 0, 255, 255
	map_offset Field_EditorKalaySurveyFloodedOriginal, .LField_EditorKalaySurveyFloodedOriginal_METATILES
	map_offset Field_EditorKalaySurveyFloodedOriginal, .LField_EditorKalaySurveyFloodedOriginal_SHAPES
	map_offset Field_EditorKalaySurveyFloodedOriginal, .LField_EditorKalaySurveyFloodedOriginal_GRID
	map_offset Field_EditorKalaySurveyFloodedOriginal, .LField_EditorKalaySurveyFloodedOriginal_ANIMATION
	map_offset Field_EditorKalaySurveyFloodedOriginal, .LField_EditorKalaySurveyFloodedOriginal_BLEND
	map_offset Field_EditorKalaySurveyFloodedOriginal, .LField_EditorKalaySurveyFloodedOriginal_MARKERS
.LField_EditorKalaySurveyFloodedOriginal_METATILES:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyfloodedoriginal/metatiles.delta1.lz"
	.balign 4, 0
.LField_EditorKalaySurveyFloodedOriginal_SHAPES:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyfloodedoriginal/shapes.table.lz"
	.balign 4, 0
.LField_EditorKalaySurveyFloodedOriginal_GRID:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyfloodedoriginal/map.grid.lz"
	.balign 4, 0
.LField_EditorKalaySurveyFloodedOriginal_ANIMATION:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyfloodedoriginal/tileset_anims.script.lz"
	.balign 4, 0
.LField_EditorKalaySurveyFloodedOriginal_BLEND:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyfloodedoriginal/blend.script.lz"
	.balign 4, 0
.LField_EditorKalaySurveyFloodedOriginal_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Tileset_EditorKalaySurveyFloodedOriginalPalette
Tileset_EditorKalaySurveyFloodedOriginalPalette:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyfloodedoriginal/palette.gbapal.lz"
	.balign 4, 0
	.global Tileset_EditorKalaySurveyFloodedOriginalTilesA
Tileset_EditorKalaySurveyFloodedOriginalTilesA:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyfloodedoriginal/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorKalaySurveyFloodedOriginalTilesB
Tileset_EditorKalaySurveyFloodedOriginalTilesB:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyfloodedoriginal/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorKalaySurveyFloodedOriginalTilesC
Tileset_EditorKalaySurveyFloodedOriginalTilesC:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyfloodedoriginal/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorKalaySurveyFloodedOriginalTilesD
Tileset_EditorKalaySurveyFloodedOriginalTilesD:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyfloodedoriginal/tiles_d.4bpp.mtf"
	.balign 4, 0
