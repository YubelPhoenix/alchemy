	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
	.global Field_EditorParishHall
Field_EditorParishHall:
	map_header 0, 0, 44, 40, 3, 2, 1, 1, 1, 1, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 44, 0, 16, 16, 0, 0, 255, 255
	map_layer 88, 0, 16, 16, 0, 0, 255, 255
	map_offset Field_EditorParishHall, .LField_EditorParishHall_METATILES
	map_offset Field_EditorParishHall, .LField_EditorParishHall_SHAPES
	map_offset Field_EditorParishHall, .LField_EditorParishHall_GRID
	map_offset Field_EditorParishHall, .LField_EditorParishHall_ANIMATION
	map_offset Field_EditorParishHall, .LField_EditorParishHall_BLEND
	map_offset Field_EditorParishHall, .LField_EditorParishHall_MARKERS
.LField_EditorParishHall_METATILES:
	.incbin "games/tbs/src/map/map_editor_parishhall/metatiles.delta1.lz"
	.balign 4, 0
.LField_EditorParishHall_SHAPES:
	.incbin "games/tbs/src/map/map_editor_parishhall/shapes.table.lz"
	.balign 4, 0
.LField_EditorParishHall_GRID:
	.incbin "games/tbs/src/map/map_editor_parishhall/map.grid.lz"
	.balign 4, 0
.LField_EditorParishHall_ANIMATION:
	.incbin "games/tbs/src/map/map_editor_parishhall/tileset_anims.script.lz"
	.balign 4, 0
.LField_EditorParishHall_BLEND:
	.incbin "games/tbs/src/map/map_editor_parishhall/blend.script.lz"
	.balign 4, 0
.LField_EditorParishHall_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Tileset_EditorParishHallPalette
Tileset_EditorParishHallPalette:
	.incbin "games/tbs/src/map/map_editor_parishhall/palette.gbapal.lz"
	.balign 4, 0
