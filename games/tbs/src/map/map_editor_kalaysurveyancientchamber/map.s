	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
	.global Field_EditorKalaySurveyAncientChamber
Field_EditorKalaySurveyAncientChamber:
	map_header 0, 0, 60, 58, 3, 1, 1, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 60, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 58, 16, 16, 0, 0, 255, 255
	map_offset Field_EditorKalaySurveyAncientChamber, .LField_EditorKalaySurveyAncientChamber_METATILES
	map_offset Field_EditorKalaySurveyAncientChamber, .LField_EditorKalaySurveyAncientChamber_SHAPES
	map_offset Field_EditorKalaySurveyAncientChamber, .LField_EditorKalaySurveyAncientChamber_GRID
	map_offset Field_EditorKalaySurveyAncientChamber, .LField_EditorKalaySurveyAncientChamber_ANIMATION
	map_offset Field_EditorKalaySurveyAncientChamber, .LField_EditorKalaySurveyAncientChamber_BLEND
	map_offset Field_EditorKalaySurveyAncientChamber, .LField_EditorKalaySurveyAncientChamber_MARKERS
.LField_EditorKalaySurveyAncientChamber_METATILES:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyancientchamber/metatiles.delta1.lz"
	.balign 4, 0
.LField_EditorKalaySurveyAncientChamber_SHAPES:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyancientchamber/shapes.table.lz"
	.balign 4, 0
.LField_EditorKalaySurveyAncientChamber_GRID:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyancientchamber/map.grid.lz"
	.balign 4, 0
.LField_EditorKalaySurveyAncientChamber_ANIMATION:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyancientchamber/tileset_anims.script.lz"
	.balign 4, 0
.LField_EditorKalaySurveyAncientChamber_BLEND:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyancientchamber/blend.script.lz"
	.balign 4, 0
.LField_EditorKalaySurveyAncientChamber_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Tileset_EditorKalaySurveyAncientChamberPalette
Tileset_EditorKalaySurveyAncientChamberPalette:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyancientchamber/palette.gbapal.lz"
	.balign 4, 0
	.global Tileset_EditorKalaySurveyAncientChamberTilesA
Tileset_EditorKalaySurveyAncientChamberTilesA:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyancientchamber/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorKalaySurveyAncientChamberTilesB
Tileset_EditorKalaySurveyAncientChamberTilesB:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyancientchamber/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorKalaySurveyAncientChamberTilesC
Tileset_EditorKalaySurveyAncientChamberTilesC:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyancientchamber/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorKalaySurveyAncientChamberTilesD
Tileset_EditorKalaySurveyAncientChamberTilesD:
	.incbin "games/tbs/src/map/map_editor_kalaysurveyancientchamber/tiles_d.4bpp.mtf"
	.balign 4, 0
