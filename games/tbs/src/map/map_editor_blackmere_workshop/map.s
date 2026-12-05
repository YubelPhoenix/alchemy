	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
	.global Field_EditorBlackmereWorkshop
Field_EditorBlackmereWorkshop:
	map_header 0, 0, 40, 34, 3, 1, 2, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 40, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 34, 16, 16, 0, 0, 255, 255
	map_offset Field_EditorBlackmereWorkshop, .LField_EditorBlackmereWorkshop_METATILES
	map_offset Field_EditorBlackmereWorkshop, .LField_EditorBlackmereWorkshop_SHAPES
	map_offset Field_EditorBlackmereWorkshop, .LField_EditorBlackmereWorkshop_GRID
	map_offset Field_EditorBlackmereWorkshop, .LField_EditorBlackmereWorkshop_ANIMATION
	map_offset Field_EditorBlackmereWorkshop, .LField_EditorBlackmereWorkshop_BLEND
	map_offset Field_EditorBlackmereWorkshop, .LField_EditorBlackmereWorkshop_MARKERS
.LField_EditorBlackmereWorkshop_METATILES:
	.incbin "games/tbs/src/map/map_editor_blackmere_workshop/metatiles.delta1.lz"
	.balign 4, 0
.LField_EditorBlackmereWorkshop_SHAPES:
	.incbin "games/tbs/src/map/map_editor_blackmere_workshop/shapes.table.lz"
	.balign 4, 0
.LField_EditorBlackmereWorkshop_GRID:
	.incbin "games/tbs/src/map/map_editor_blackmere_workshop/map.grid.lz"
	.balign 4, 0
.LField_EditorBlackmereWorkshop_ANIMATION:
	.incbin "games/tbs/src/map/map_editor_blackmere_workshop/tileset_anims.script.lz"
	.balign 4, 0
.LField_EditorBlackmereWorkshop_BLEND:
	.incbin "games/tbs/src/map/map_editor_blackmere_workshop/blend.script.lz"
	.balign 4, 0
.LField_EditorBlackmereWorkshop_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Tileset_EditorBlackmereWorkshopPalette
Tileset_EditorBlackmereWorkshopPalette:
	.incbin "games/tbs/src/map/map_editor_blackmere_workshop/palette.gbapal.lz"
	.balign 4, 0
