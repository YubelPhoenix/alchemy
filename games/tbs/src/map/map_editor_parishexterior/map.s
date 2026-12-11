	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
	.global Field_EditorParishExterior
Field_EditorParishExterior:
	map_header 0, 0, 72, 64, 3, 1, 2, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 64, 16, 16, 0, 0, 255, 255
	map_layer 72, 0, 16, 16, 0, 0, 255, 255
	map_offset Field_EditorParishExterior, .LField_EditorParishExterior_METATILES
	map_offset Field_EditorParishExterior, .LField_EditorParishExterior_SHAPES
	map_offset Field_EditorParishExterior, .LField_EditorParishExterior_GRID
	map_offset Field_EditorParishExterior, .LField_EditorParishExterior_ANIMATION
	map_offset Field_EditorParishExterior, .LField_EditorParishExterior_BLEND
	map_offset Field_EditorParishExterior, .LField_EditorParishExterior_MARKERS
.LField_EditorParishExterior_METATILES:
	.incbin "games/tbs/src/map/map_editor_parishexterior/metatiles.delta1.lz"
	.balign 4, 0
.LField_EditorParishExterior_SHAPES:
	.incbin "games/tbs/src/map/map_editor_parishexterior/shapes.table.lz"
	.balign 4, 0
.LField_EditorParishExterior_GRID:
	.incbin "games/tbs/src/map/map_editor_parishexterior/map.grid.lz"
	.balign 4, 0
.LField_EditorParishExterior_ANIMATION:
	.incbin "games/tbs/src/map/map_editor_parishexterior/tileset_anims.script.lz"
	.balign 4, 0
.LField_EditorParishExterior_BLEND:
	.incbin "games/tbs/src/map/map_editor_parishexterior/blend.script.lz"
	.balign 4, 0
.LField_EditorParishExterior_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Tileset_EditorParishExteriorPalette
Tileset_EditorParishExteriorPalette:
	.incbin "games/tbs/src/map/map_editor_parishexterior/palette.gbapal.lz"
	.balign 4, 0
	.global Tileset_EditorParishExteriorTilesA
Tileset_EditorParishExteriorTilesA:
	.incbin "games/tbs/src/map/map_editor_parishexterior/tiles_a.4bpp.mtf"
	.balign 4, 0
