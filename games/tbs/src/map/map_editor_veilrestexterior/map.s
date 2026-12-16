	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
	.global Field_EditorVeilrestExterior
Field_EditorVeilrestExterior:
	map_header 0, 0, 68, 60, 3, 2, 1, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 68, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 60, 16, 16, 0, 0, 255, 255
	map_offset Field_EditorVeilrestExterior, .LField_EditorVeilrestExterior_METATILES
	map_offset Field_EditorVeilrestExterior, .LField_EditorVeilrestExterior_SHAPES
	map_offset Field_EditorVeilrestExterior, .LField_EditorVeilrestExterior_GRID
	map_offset Field_EditorVeilrestExterior, .LField_EditorVeilrestExterior_ANIMATION
	map_offset Field_EditorVeilrestExterior, .LField_EditorVeilrestExterior_BLEND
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
.LField_EditorVeilrestExterior_ANIMATION:
	.incbin "games/tbs/src/map/map_editor_veilrestexterior/tileset_anims.script.lz"
	.balign 4, 0
.LField_EditorVeilrestExterior_BLEND:
	.incbin "games/tbs/src/map/map_editor_veilrestexterior/blend.script.lz"
	.balign 4, 0
.LField_EditorVeilrestExterior_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Tileset_EditorVeilrestExteriorPalette
Tileset_EditorVeilrestExteriorPalette:
	.incbin "games/tbs/src/map/map_editor_veilrestexterior/palette.gbapal.lz"
	.balign 4, 0
