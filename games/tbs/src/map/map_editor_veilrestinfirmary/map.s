	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
	.global Field_EditorVeilrestInfirmary
Field_EditorVeilrestInfirmary:
	map_header 0, 0, 44, 36, 3, 1, 2, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 44, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 36, 16, 16, 0, 0, 255, 255
	map_offset Field_EditorVeilrestInfirmary, .LField_EditorVeilrestInfirmary_METATILES
	map_offset Field_EditorVeilrestInfirmary, .LField_EditorVeilrestInfirmary_SHAPES
	map_offset Field_EditorVeilrestInfirmary, .LField_EditorVeilrestInfirmary_GRID
	map_offset Field_EditorVeilrestInfirmary, .LField_EditorVeilrestInfirmary_ANIMATION
	map_offset Field_EditorVeilrestInfirmary, .LField_EditorVeilrestInfirmary_BLEND
	map_offset Field_EditorVeilrestInfirmary, .LField_EditorVeilrestInfirmary_MARKERS
.LField_EditorVeilrestInfirmary_METATILES:
	.incbin "games/tbs/src/map/map_editor_veilrestinfirmary/metatiles.delta1.lz"
	.balign 4, 0
.LField_EditorVeilrestInfirmary_SHAPES:
	.incbin "games/tbs/src/map/map_editor_veilrestinfirmary/shapes.table.lz"
	.balign 4, 0
.LField_EditorVeilrestInfirmary_GRID:
	.incbin "games/tbs/src/map/map_editor_veilrestinfirmary/map.grid.lz"
	.balign 4, 0
.LField_EditorVeilrestInfirmary_ANIMATION:
	.incbin "games/tbs/src/map/map_editor_veilrestinfirmary/tileset_anims.script.lz"
	.balign 4, 0
.LField_EditorVeilrestInfirmary_BLEND:
	.incbin "games/tbs/src/map/map_editor_veilrestinfirmary/blend.script.lz"
	.balign 4, 0
.LField_EditorVeilrestInfirmary_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Tileset_EditorVeilrestInfirmaryPalette
Tileset_EditorVeilrestInfirmaryPalette:
	.incbin "games/tbs/src/map/map_editor_veilrestinfirmary/palette.gbapal.lz"
	.balign 4, 0
