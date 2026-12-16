	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
	.global Field_EditorMournhollowHome
Field_EditorMournhollowHome:
	map_header 0, 0, 40, 32, 3, 1, 2, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 40, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 32, 16, 16, 0, 0, 255, 255
	map_offset Field_EditorMournhollowHome, .LField_EditorMournhollowHome_METATILES
	map_offset Field_EditorMournhollowHome, .LField_EditorMournhollowHome_SHAPES
	map_offset Field_EditorMournhollowHome, .LField_EditorMournhollowHome_GRID
	map_offset Field_EditorMournhollowHome, .LField_EditorMournhollowHome_ANIMATION
	map_offset Field_EditorMournhollowHome, .LField_EditorMournhollowHome_BLEND
	map_offset Field_EditorMournhollowHome, .LField_EditorMournhollowHome_MARKERS
.LField_EditorMournhollowHome_METATILES:
	.incbin "games/tbs/src/map/map_editor_mournhollowhome/metatiles.delta1.lz"
	.balign 4, 0
.LField_EditorMournhollowHome_SHAPES:
	.incbin "games/tbs/src/map/map_editor_mournhollowhome/shapes.table.lz"
	.balign 4, 0
.LField_EditorMournhollowHome_GRID:
	.incbin "games/tbs/src/map/map_editor_mournhollowhome/map.grid.lz"
	.balign 4, 0
.LField_EditorMournhollowHome_ANIMATION:
	.incbin "games/tbs/src/map/map_editor_mournhollowhome/tileset_anims.script.lz"
	.balign 4, 0
.LField_EditorMournhollowHome_BLEND:
	.incbin "games/tbs/src/map/map_editor_mournhollowhome/blend.script.lz"
	.balign 4, 0
.LField_EditorMournhollowHome_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Tileset_EditorMournhollowHomePalette
Tileset_EditorMournhollowHomePalette:
	.incbin "games/tbs/src/map/map_editor_mournhollowhome/palette.gbapal.lz"
	.balign 4, 0
