	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
	.global Field_EditorBlackmereDepot
Field_EditorBlackmereDepot:
	map_header 0, 0, 40, 34, 3, 1, 2, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 40, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 34, 16, 16, 0, 0, 255, 255
	map_offset Field_EditorBlackmereDepot, .LField_EditorBlackmereDepot_METATILES
	map_offset Field_EditorBlackmereDepot, .LField_EditorBlackmereDepot_SHAPES
	map_offset Field_EditorBlackmereDepot, .LField_EditorBlackmereDepot_GRID
	map_offset Field_EditorBlackmereDepot, .LField_EditorBlackmereDepot_ANIMATION
	map_offset Field_EditorBlackmereDepot, .LField_EditorBlackmereDepot_BLEND
	map_offset Field_EditorBlackmereDepot, .LField_EditorBlackmereDepot_MARKERS
.LField_EditorBlackmereDepot_METATILES:
	.incbin "games/tbs/src/map/map_editor_blackmeredepot/metatiles.delta1.lz"
	.balign 4, 0
.LField_EditorBlackmereDepot_SHAPES:
	.incbin "games/tbs/src/map/map_editor_blackmeredepot/shapes.table.lz"
	.balign 4, 0
.LField_EditorBlackmereDepot_GRID:
	.incbin "games/tbs/src/map/map_editor_blackmeredepot/map.grid.lz"
	.balign 4, 0
.LField_EditorBlackmereDepot_ANIMATION:
	.incbin "games/tbs/src/map/map_editor_blackmeredepot/tileset_anims.script.lz"
	.balign 4, 0
.LField_EditorBlackmereDepot_BLEND:
	.incbin "games/tbs/src/map/map_editor_blackmeredepot/blend.script.lz"
	.balign 4, 0
.LField_EditorBlackmereDepot_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Tileset_EditorBlackmereDepotPalette
Tileset_EditorBlackmereDepotPalette:
	.incbin "games/tbs/src/map/map_editor_blackmeredepot/palette.gbapal.lz"
	.balign 4, 0
