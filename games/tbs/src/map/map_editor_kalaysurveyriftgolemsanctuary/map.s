	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
	.global Field_EditorKalaySurveyRiftGolemSanctuary
Field_EditorKalaySurveyRiftGolemSanctuary:
	map_header 0, 0, 60, 52, 3, 1, 1, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 60, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 52, 16, 16, 0, 0, 255, 255
	map_offset Field_EditorKalaySurveyRiftGolemSanctuary, .LField_EditorKalaySurveyRiftGolemSanctuary_METATILES
	map_offset Field_EditorKalaySurveyRiftGolemSanctuary, .LField_EditorKalaySurveyRiftGolemSanctuary_SHAPES
	map_offset Field_EditorKalaySurveyRiftGolemSanctuary, .LField_EditorKalaySurveyRiftGolemSanctuary_GRID
	map_offset Field_EditorKalaySurveyRiftGolemSanctuary, .LField_EditorKalaySurveyRiftGolemSanctuary_ANIMATION
	map_offset Field_EditorKalaySurveyRiftGolemSanctuary, .LField_EditorKalaySurveyRiftGolemSanctuary_BLEND
	map_offset Field_EditorKalaySurveyRiftGolemSanctuary, .LField_EditorKalaySurveyRiftGolemSanctuary_MARKERS
.LField_EditorKalaySurveyRiftGolemSanctuary_METATILES:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyriftgolemsanctuary/metatiles.delta1.lz"
	.balign 4, 0
.LField_EditorKalaySurveyRiftGolemSanctuary_SHAPES:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyriftgolemsanctuary/shapes.table.lz"
	.balign 4, 0
.LField_EditorKalaySurveyRiftGolemSanctuary_GRID:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyriftgolemsanctuary/map.grid.lz"
	.balign 4, 0
.LField_EditorKalaySurveyRiftGolemSanctuary_ANIMATION:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyriftgolemsanctuary/tileset_anims.script.lz"
	.balign 4, 0
.LField_EditorKalaySurveyRiftGolemSanctuary_BLEND:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyriftgolemsanctuary/blend.script.lz"
	.balign 4, 0
.LField_EditorKalaySurveyRiftGolemSanctuary_MARKERS:
	treasure_spot 15, 6, 100
	treasure_spots_end
	.balign 4, 0
	.global Tileset_EditorKalaySurveyRiftGolemSanctuaryPalette
Tileset_EditorKalaySurveyRiftGolemSanctuaryPalette:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyriftgolemsanctuary/palette.gbapal.lz"
	.balign 4, 0
	.global Tileset_EditorKalaySurveyRiftGolemSanctuaryTilesA
Tileset_EditorKalaySurveyRiftGolemSanctuaryTilesA:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyriftgolemsanctuary/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorKalaySurveyRiftGolemSanctuaryTilesB
Tileset_EditorKalaySurveyRiftGolemSanctuaryTilesB:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyriftgolemsanctuary/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorKalaySurveyRiftGolemSanctuaryTilesC
Tileset_EditorKalaySurveyRiftGolemSanctuaryTilesC:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyriftgolemsanctuary/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorKalaySurveyRiftGolemSanctuaryTilesD
Tileset_EditorKalaySurveyRiftGolemSanctuaryTilesD:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyriftgolemsanctuary/tiles_d.4bpp.mtf"
	.balign 4, 0
