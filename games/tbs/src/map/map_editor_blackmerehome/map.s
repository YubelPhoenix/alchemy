	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
	.global Field_EditorBlackmereHome
Field_EditorBlackmereHome:
	map_header 0, 0, 40, 30, 3, 1, 2, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 40, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 30, 16, 16, 0, 0, 255, 255
	map_offset Field_EditorBlackmereHome, .LField_EditorBlackmereHome_METATILES
	map_offset Field_EditorBlackmereHome, .LField_EditorBlackmereHome_SHAPES
	map_offset Field_EditorBlackmereHome, .LField_EditorBlackmereHome_GRID
	map_offset Field_EditorBlackmereHome, .LField_EditorBlackmereHome_ANIMATION
	map_offset Field_EditorBlackmereHome, .LField_EditorBlackmereHome_BLEND
	map_offset Field_EditorBlackmereHome, .LField_EditorBlackmereHome_MARKERS
.LField_EditorBlackmereHome_METATILES:
	.incbin "games/tbs/src/map/map_editor_blackmerehome/metatiles.delta1.lz"
	.balign 4, 0
.LField_EditorBlackmereHome_SHAPES:
	.incbin "games/tbs/src/map/map_editor_blackmerehome/shapes.table.lz"
	.balign 4, 0
.LField_EditorBlackmereHome_GRID:
	.incbin "games/tbs/src/map/map_editor_blackmerehome/map.grid.lz"
	.balign 4, 0
.LField_EditorBlackmereHome_ANIMATION:
	.incbin "games/tbs/src/map/map_editor_blackmerehome/tileset_anims.script.lz"
	.balign 4, 0
.LField_EditorBlackmereHome_BLEND:
	.incbin "games/tbs/src/map/map_editor_blackmerehome/blend.script.lz"
	.balign 4, 0
.LField_EditorBlackmereHome_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Tileset_EditorBlackmereHomePalette
Tileset_EditorBlackmereHomePalette:
	.incbin "games/tbs/src/map/map_editor_blackmerehome/palette.gbapal.lz"
	.balign 4, 0
