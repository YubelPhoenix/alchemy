	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own refuge, from pieces of The Broken Seal: tools/ashfall_devkit/map_factory/veilrest.py
	.global Field_EditorVeilrestExterior
Field_EditorVeilrestExterior:
	map_header 0, 0, 84, 80, 2, 1, 3, 1, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 84, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 80, 16, 16, 0, 0, 255, 255
	map_offset Field_EditorVeilrestExterior, .LField_EditorVeilrestExterior_METATILES
	map_offset Field_EditorVeilrestExterior, .LField_EditorVeilrestExterior_SHAPES
	map_offset Field_EditorVeilrestExterior, .LField_EditorVeilrestExterior_GRID
	map_offset Field_EditorVeilrestExterior
	map_offset Field_EditorVeilrestExterior
	map_offset Field_EditorVeilrestExterior, .LField_EditorVeilrestExterior_MARKERS
.LField_EditorVeilrestExterior_METATILES:
	.incbin "games/tbs/src/map/map_editor_veilrestexterior/metatiles.delta1.lz"
	.balign 4, 0
.LField_EditorVeilrestExterior_SHAPES:
	.incbin "games/tbs/src/map/map_editor_veilrestexterior/shapes.table.lz"
	.balign 4, 0
.LField_EditorVeilrestExterior_GRID:
	.incbin "games/tbs/src/map/map_editor_veilrestexterior/map.grid.lz"
	.balign 4, 0
.LField_EditorVeilrestExterior_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Tileset_EditorVeilrestExteriorPalette
Tileset_EditorVeilrestExteriorPalette:
	.incbin "games/tbs/src/map/map_editor_veilrestexterior/palette.gbapal.lz"
	.balign 4, 0
	.global Tileset_EditorVeilrestExteriorTilesA
Tileset_EditorVeilrestExteriorTilesA:
	.incbin "games/tbs/src/map/map_editor_veilrestexterior/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorVeilrestExteriorTilesB
Tileset_EditorVeilrestExteriorTilesB:
	.incbin "games/tbs/src/map/map_editor_veilrestexterior/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorVeilrestExteriorTilesC
Tileset_EditorVeilrestExteriorTilesC:
	.incbin "games/tbs/src/map/map_editor_veilrestexterior/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorVeilrestExteriorTilesD
Tileset_EditorVeilrestExteriorTilesD:
	.incbin "games/tbs/src/map/map_editor_veilrestexterior/tiles_d.4bpp.mtf"
	.balign 4, 0
