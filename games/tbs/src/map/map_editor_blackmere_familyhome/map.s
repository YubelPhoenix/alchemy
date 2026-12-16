	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
	.global Field_EditorBlackmereFamilyHome
Field_EditorBlackmereFamilyHome:
	map_header 0, 0, 40, 32, 3, 1, 2, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 40, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 32, 16, 16, 0, 0, 255, 255
	map_offset Field_EditorBlackmereFamilyHome, .LField_EditorBlackmereFamilyHome_METATILES
	map_offset Field_EditorBlackmereFamilyHome, .LField_EditorBlackmereFamilyHome_SHAPES
	map_offset Field_EditorBlackmereFamilyHome, .LField_EditorBlackmereFamilyHome_GRID
	map_offset Field_EditorBlackmereFamilyHome, .LField_EditorBlackmereFamilyHome_ANIMATION
	map_offset Field_EditorBlackmereFamilyHome, .LField_EditorBlackmereFamilyHome_BLEND
	map_offset Field_EditorBlackmereFamilyHome, .LField_EditorBlackmereFamilyHome_MARKERS
.LField_EditorBlackmereFamilyHome_METATILES:
	.incbin "games/tbs/src/map/map_editor_blackmere_familyhome/metatiles.delta1.lz"
	.balign 4, 0
.LField_EditorBlackmereFamilyHome_SHAPES:
	.incbin "games/tbs/src/map/map_editor_blackmere_familyhome/shapes.table.lz"
	.balign 4, 0
.LField_EditorBlackmereFamilyHome_GRID:
	.incbin "games/tbs/src/map/map_editor_blackmere_familyhome/map.grid.lz"
	.balign 4, 0
.LField_EditorBlackmereFamilyHome_ANIMATION:
	.incbin "games/tbs/src/map/map_editor_blackmere_familyhome/tileset_anims.script.lz"
	.balign 4, 0
.LField_EditorBlackmereFamilyHome_BLEND:
	.incbin "games/tbs/src/map/map_editor_blackmere_familyhome/blend.script.lz"
	.balign 4, 0
.LField_EditorBlackmereFamilyHome_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Tileset_EditorBlackmereFamilyHomePalette
Tileset_EditorBlackmereFamilyHomePalette:
	.incbin "games/tbs/src/map/map_editor_blackmere_familyhome/palette.gbapal.lz"
	.balign 4, 0
