	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
	.global Field_EditorGaolArchive
Field_EditorGaolArchive:
	map_header 0, 0, 52, 44, 3, 1, 1, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 52, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 44, 16, 16, 0, 0, 255, 255
	map_offset Field_EditorGaolArchive, .LField_EditorGaolArchive_METATILES
	map_offset Field_EditorGaolArchive, .LField_EditorGaolArchive_SHAPES
	map_offset Field_EditorGaolArchive, .LField_EditorGaolArchive_GRID
	map_offset Field_EditorGaolArchive, .LField_EditorGaolArchive_ANIMATION
	map_offset Field_EditorGaolArchive, .LField_EditorGaolArchive_BLEND
	map_offset Field_EditorGaolArchive, .LField_EditorGaolArchive_MARKERS
.LField_EditorGaolArchive_METATILES:
	.incbin "games/tbs/src/map/map_editor_gaolarchive/metatiles.delta1.lz"
	.balign 4, 0
.LField_EditorGaolArchive_SHAPES:
	.incbin "games/tbs/src/map/map_editor_gaolarchive/shapes.table.lz"
	.balign 4, 0
.LField_EditorGaolArchive_GRID:
	.incbin "games/tbs/src/map/map_editor_gaolarchive/map.grid.lz"
	.balign 4, 0
.LField_EditorGaolArchive_ANIMATION:
	.incbin "games/tbs/src/map/map_editor_gaolarchive/tileset_anims.script.lz"
	.balign 4, 0
.LField_EditorGaolArchive_BLEND:
	.incbin "games/tbs/src/map/map_editor_gaolarchive/blend.script.lz"
	.balign 4, 0
.LField_EditorGaolArchive_MARKERS:
	treasure_spots_end
	.balign 4, 0
