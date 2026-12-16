	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
	.global Field_EditorBlackmere
Field_EditorBlackmere:
	map_header 0, 0, 60, 48, 3, 2, 1, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 80, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 80, 16, 16, 0, 0, 255, 255
	map_offset Field_EditorBlackmere, .LField_EditorBlackmere_METATILES
	map_offset Field_EditorBlackmere, .LField_EditorBlackmere_SHAPES
	map_offset Field_EditorBlackmere, .LField_EditorBlackmere_GRID
	map_offset Field_EditorBlackmere, .LField_EditorBlackmere_ANIMATION
	map_offset Field_EditorBlackmere, .LField_EditorBlackmere_BLEND
	map_offset Field_EditorBlackmere, .LField_EditorBlackmere_MARKERS
.LField_EditorBlackmere_METATILES:
	.incbin "games/tbs/src/map/map_editor_blackmere/metatiles.delta1.lz"
	.balign 4, 0
.LField_EditorBlackmere_SHAPES:
	.incbin "games/tbs/src/map/map_editor_blackmere/shapes.table.lz"
	.balign 4, 0
.LField_EditorBlackmere_GRID:
	.incbin "games/tbs/src/map/map_editor_blackmere/map.grid.lz"
	.balign 4, 0
.LField_EditorBlackmere_ANIMATION:
	.incbin "games/tbs/src/map/map_editor_blackmere/tileset_anims.script.lz"
	.balign 4, 0
.LField_EditorBlackmere_BLEND:
	.incbin "games/tbs/src/map/map_editor_blackmere/blend.script.lz"
	.balign 4, 0
.LField_EditorBlackmere_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Tileset_EditorBlackmerePalette
Tileset_EditorBlackmerePalette:
	.incbin "games/tbs/src/map/map_editor_blackmere/palette.gbapal.lz"
	.balign 4, 0
	.global Tileset_EditorBlackmereTilesA
Tileset_EditorBlackmereTilesA:
	.incbin "games/tbs/src/map/map_editor_blackmere/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorBlackmereTilesB
Tileset_EditorBlackmereTilesB:
	.incbin "games/tbs/src/map/map_editor_blackmere/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorBlackmereTilesC
Tileset_EditorBlackmereTilesC:
	.incbin "games/tbs/src/map/map_editor_blackmere/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorBlackmereTilesD
Tileset_EditorBlackmereTilesD:
	.incbin "games/tbs/src/map/map_editor_blackmere/tiles_d.4bpp.mtf"
	.balign 4, 0
