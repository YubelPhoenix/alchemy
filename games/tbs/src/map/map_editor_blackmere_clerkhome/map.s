	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.global Field_EditorBlackmereClerkHome
Field_EditorBlackmereClerkHome:
	map_header 0, 0, 32, 38, 3, 2, 0, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 0xff, 0xff
	map_layer 32, 0, 16, 16, 0, 0, 0xff, 0xff
	map_layer 64, 0, 16, 16, 0, 0, 0xff, 0xff
	map_offset Field_EditorBlackmereClerkHome, .LField_EditorBlackmereClerkHome_METATILES
	map_offset Field_EditorBlackmereClerkHome, .LField_EditorBlackmereClerkHome_SHAPES
	map_offset Field_EditorBlackmereClerkHome, .LField_EditorBlackmereClerkHome_GRID
	map_offset Field_EditorBlackmereClerkHome
	map_offset Field_EditorBlackmereClerkHome
	map_offset Field_EditorBlackmereClerkHome , .LField_EditorBlackmereClerkHome_MARKERS
.LField_EditorBlackmereClerkHome_METATILES:
	.incbin "games/tbs/src/map/map_editor_blackmere_clerkhome/metatiles.delta1.lz"
	.balign 4, 0
.LField_EditorBlackmereClerkHome_SHAPES:
	.incbin "games/tbs/src/map/map_editor_blackmere_clerkhome/shapes.table.lz"
	.balign 4, 0
.LField_EditorBlackmereClerkHome_GRID:
	.incbin "games/tbs/src/map/map_editor_blackmere_clerkhome/map.grid.lz"
	.balign 4, 0
.LField_EditorBlackmereClerkHome_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Tileset_EditorBlackmereClerkHomePalette
Tileset_EditorBlackmereClerkHomePalette:
	.incbin "games/tbs/src/map/map_editor_blackmere_clerkhome/palette.gbapal.lz"
	.balign 4, 0
