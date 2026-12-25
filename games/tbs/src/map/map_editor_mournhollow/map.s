	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own empty village, from pieces of The Broken Seal: tools/ashfall_devkit/map_factory/mournhollow.py
	.global Field_EditorMournhollow
Field_EditorMournhollow:
	map_header 0, 0, 92, 84, 2, 1, 3, 1, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 92, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 84, 16, 16, 0, 0, 255, 255
	map_offset Field_EditorMournhollow, .LField_EditorMournhollow_METATILES
	map_offset Field_EditorMournhollow, .LField_EditorMournhollow_SHAPES
	map_offset Field_EditorMournhollow, .LField_EditorMournhollow_GRID
	map_offset Field_EditorMournhollow
	map_offset Field_EditorMournhollow
	map_offset Field_EditorMournhollow, .LField_EditorMournhollow_MARKERS
.LField_EditorMournhollow_METATILES:
	.incbin "games/tbs/src/map/map_editor_mournhollow/metatiles.delta1.lz"
	.balign 4, 0
.LField_EditorMournhollow_SHAPES:
	.incbin "games/tbs/src/map/map_editor_mournhollow/shapes.table.lz"
	.balign 4, 0
.LField_EditorMournhollow_GRID:
	.incbin "games/tbs/src/map/map_editor_mournhollow/map.grid.lz"
	.balign 4, 0
.LField_EditorMournhollow_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Tileset_EditorMournhollowPalette
Tileset_EditorMournhollowPalette:
	.incbin "games/tbs/src/map/map_editor_mournhollow/palette.gbapal.lz"
	.balign 4, 0
	.global Tileset_EditorMournhollowTilesA
Tileset_EditorMournhollowTilesA:
	.incbin "games/tbs/src/map/map_editor_mournhollow/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorMournhollowTilesB
Tileset_EditorMournhollowTilesB:
	.incbin "games/tbs/src/map/map_editor_mournhollow/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorMournhollowTilesC
Tileset_EditorMournhollowTilesC:
	.incbin "games/tbs/src/map/map_editor_mournhollow/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorMournhollowTilesD
Tileset_EditorMournhollowTilesD:
	.incbin "games/tbs/src/map/map_editor_mournhollow/tiles_d.4bpp.mtf"
	.balign 4, 0
