	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
	.global Field_EditorKalaySurveyCavern
Field_EditorKalaySurveyCavern:
	map_header 0, 0, 48, 40, 3, 2, 2, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 48, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 40, 16, 16, 0, 0, 255, 255
	map_offset Field_EditorKalaySurveyCavern, .LField_EditorKalaySurveyCavern_METATILES
	map_offset Field_EditorKalaySurveyCavern, .LField_EditorKalaySurveyCavern_SHAPES
	map_offset Field_EditorKalaySurveyCavern, .LField_EditorKalaySurveyCavern_GRID
	map_offset Field_EditorKalaySurveyCavern, .LField_EditorKalaySurveyCavern_ANIMATION
	map_offset Field_EditorKalaySurveyCavern
	map_offset Field_EditorKalaySurveyCavern, .LField_EditorKalaySurveyCavern_MARKERS
.LField_EditorKalaySurveyCavern_METATILES:
	.incbin "games/tbs/src/map/map_editor_kalaysurveycavern/metatiles.delta1.lz"
	.balign 4, 0
.LField_EditorKalaySurveyCavern_SHAPES:
	.incbin "games/tbs/src/map/map_editor_kalaysurveycavern/shapes.table.lz"
	.balign 4, 0
.LField_EditorKalaySurveyCavern_GRID:
	.incbin "games/tbs/src/map/map_editor_kalaysurveycavern/map.grid.lz"
	.balign 4, 0
.LField_EditorKalaySurveyCavern_ANIMATION:
	.incbin "games/tbs/src/map/map_editor_kalaysurveycavern/tileset_anims.script.lz"
	.balign 4, 0
.LField_EditorKalaySurveyCavern_MARKERS:
	treasure_spot 22, 10, 100
	treasure_spots_end
	.balign 4, 0
	.global Tileset_EditorKalaySurveyCavernPalette
Tileset_EditorKalaySurveyCavernPalette:
	.incbin "games/tbs/src/map/map_editor_kalaysurveycavern/palette.gbapal.lz"
	.balign 4, 0
	.global Tileset_EditorKalaySurveyCavernTilesA
Tileset_EditorKalaySurveyCavernTilesA:
	.incbin "games/tbs/src/map/map_editor_kalaysurveycavern/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorKalaySurveyCavernTilesB
Tileset_EditorKalaySurveyCavernTilesB:
	.incbin "games/tbs/src/map/map_editor_kalaysurveycavern/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorKalaySurveyCavernTilesC
Tileset_EditorKalaySurveyCavernTilesC:
	.incbin "games/tbs/src/map/map_editor_kalaysurveycavern/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorKalaySurveyCavernTilesD
Tileset_EditorKalaySurveyCavernTilesD:
	.incbin "games/tbs/src/map/map_editor_kalaysurveycavern/tiles_d.4bpp.mtf"
	.balign 4, 0
