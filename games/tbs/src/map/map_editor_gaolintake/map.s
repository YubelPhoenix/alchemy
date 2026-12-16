	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
	.global Field_EditorGaolIntake
Field_EditorGaolIntake:
	map_header 0, 0, 56, 46, 3, 1, 1, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 56, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 46, 16, 16, 0, 0, 255, 255
	map_offset Field_EditorGaolIntake, .LField_EditorGaolIntake_METATILES
	map_offset Field_EditorGaolIntake, .LField_EditorGaolIntake_SHAPES
	map_offset Field_EditorGaolIntake, .LField_EditorGaolIntake_GRID
	map_offset Field_EditorGaolIntake, .LField_EditorGaolIntake_ANIMATION
	map_offset Field_EditorGaolIntake, .LField_EditorGaolIntake_BLEND
	map_offset Field_EditorGaolIntake, .LField_EditorGaolIntake_MARKERS
.LField_EditorGaolIntake_METATILES:
	.incbin "games/tbs/src/map/map_editor_gaolintake/metatiles.delta1.lz"
	.balign 4, 0
.LField_EditorGaolIntake_SHAPES:
	.incbin "games/tbs/src/map/map_editor_gaolintake/shapes.table.lz"
	.balign 4, 0
.LField_EditorGaolIntake_GRID:
	.incbin "games/tbs/src/map/map_editor_gaolintake/map.grid.lz"
	.balign 4, 0
.LField_EditorGaolIntake_ANIMATION:
	.incbin "games/tbs/src/map/map_editor_gaolintake/tileset_anims.script.lz"
	.balign 4, 0
.LField_EditorGaolIntake_BLEND:
	.incbin "games/tbs/src/map/map_editor_gaolintake/blend.script.lz"
	.balign 4, 0
.LField_EditorGaolIntake_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Tileset_EditorGaolIntakePalette
Tileset_EditorGaolIntakePalette:
	.incbin "games/tbs/src/map/map_editor_gaolintake/palette.gbapal.lz"
	.balign 4, 0
	.global Tileset_EditorGaolIntakeTilesA
Tileset_EditorGaolIntakeTilesA:
	.incbin "games/tbs/src/map/map_editor_gaolintake/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorGaolIntakeTilesB
Tileset_EditorGaolIntakeTilesB:
	.incbin "games/tbs/src/map/map_editor_gaolintake/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorGaolIntakeTilesC
Tileset_EditorGaolIntakeTilesC:
	.incbin "games/tbs/src/map/map_editor_gaolintake/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorGaolIntakeTilesD
Tileset_EditorGaolIntakeTilesD:
	.incbin "games/tbs/src/map/map_editor_gaolintake/tiles_d.4bpp.mtf"
	.balign 4, 0
