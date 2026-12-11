	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
	.global Field_EditorMournhollowEastHome
Field_EditorMournhollowEastHome:
	map_header 0, 0, 40, 32, 3, 1, 2, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 40, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 32, 16, 16, 0, 0, 255, 255
	map_offset Field_EditorMournhollowEastHome, .LField_EditorMournhollowEastHome_METATILES
	map_offset Field_EditorMournhollowEastHome, .LField_EditorMournhollowEastHome_SHAPES
	map_offset Field_EditorMournhollowEastHome, .LField_EditorMournhollowEastHome_GRID
	map_offset Field_EditorMournhollowEastHome, .LField_EditorMournhollowEastHome_ANIMATION
	map_offset Field_EditorMournhollowEastHome, .LField_EditorMournhollowEastHome_BLEND
	map_offset Field_EditorMournhollowEastHome, .LField_EditorMournhollowEastHome_MARKERS
.LField_EditorMournhollowEastHome_METATILES:
	.incbin "games/tbs/src/map/map_editor_mournholloweasthome/metatiles.delta1.lz"
	.balign 4, 0
.LField_EditorMournhollowEastHome_SHAPES:
	.incbin "games/tbs/src/map/map_editor_mournholloweasthome/shapes.table.lz"
	.balign 4, 0
.LField_EditorMournhollowEastHome_GRID:
	.incbin "games/tbs/src/map/map_editor_mournholloweasthome/map.grid.lz"
	.balign 4, 0
.LField_EditorMournhollowEastHome_ANIMATION:
	.incbin "games/tbs/src/map/map_editor_mournholloweasthome/tileset_anims.script.lz"
	.balign 4, 0
.LField_EditorMournhollowEastHome_BLEND:
	.incbin "games/tbs/src/map/map_editor_mournholloweasthome/blend.script.lz"
	.balign 4, 0
.LField_EditorMournhollowEastHome_MARKERS:
	treasure_spots_end
	.balign 4, 0
