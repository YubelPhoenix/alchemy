	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
	.global Field_EditorGaolWard
Field_EditorGaolWard:
	map_header 0, 0, 56, 48, 3, 1, 1, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 56, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 48, 16, 16, 0, 0, 255, 255
	map_offset Field_EditorGaolWard, .LField_EditorGaolWard_METATILES
	map_offset Field_EditorGaolWard, .LField_EditorGaolWard_SHAPES
	map_offset Field_EditorGaolWard, .LField_EditorGaolWard_GRID
	map_offset Field_EditorGaolWard, .LField_EditorGaolWard_ANIMATION
	map_offset Field_EditorGaolWard, .LField_EditorGaolWard_BLEND
	map_offset Field_EditorGaolWard, .LField_EditorGaolWard_MARKERS
.LField_EditorGaolWard_METATILES:
	.incbin "games/tbs/src/map/map_editor_gaolward/metatiles.delta1.lz"
	.balign 4, 0
.LField_EditorGaolWard_SHAPES:
	.incbin "games/tbs/src/map/map_editor_gaolward/shapes.table.lz"
	.balign 4, 0
.LField_EditorGaolWard_GRID:
	.incbin "games/tbs/src/map/map_editor_gaolward/map.grid.lz"
	.balign 4, 0
.LField_EditorGaolWard_ANIMATION:
	.incbin "games/tbs/src/map/map_editor_gaolward/tileset_anims.script.lz"
	.balign 4, 0
.LField_EditorGaolWard_BLEND:
	.incbin "games/tbs/src/map/map_editor_gaolward/blend.script.lz"
	.balign 4, 0
.LField_EditorGaolWard_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Tileset_EditorGaolWardPalette
Tileset_EditorGaolWardPalette:
	.incbin "games/tbs/src/map/map_editor_gaolward/palette.gbapal.lz"
	.balign 4, 0
	.global Tileset_EditorGaolWardTilesA
Tileset_EditorGaolWardTilesA:
	.incbin "games/tbs/src/map/map_editor_gaolward/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorGaolWardTilesB
Tileset_EditorGaolWardTilesB:
	.incbin "games/tbs/src/map/map_editor_gaolward/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorGaolWardTilesC
Tileset_EditorGaolWardTilesC:
	.incbin "games/tbs/src/map/map_editor_gaolward/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorGaolWardTilesD
Tileset_EditorGaolWardTilesD:
	.incbin "games/tbs/src/map/map_editor_gaolward/tiles_d.4bpp.mtf"
	.balign 4, 0
