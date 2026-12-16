	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
	.global Field_VeilrestKitchen
Field_VeilrestKitchen:
	map_header 0, 0, 40, 36, 3, 2, 1, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 36, 16, 16, 0, 0, 255, 255
	map_layer 40, 0, 16, 16, 0, 0, 255, 255
	map_offset Field_VeilrestKitchen, .LField_VeilrestKitchen_METATILES
	map_offset Field_VeilrestKitchen, .LField_VeilrestKitchen_SHAPES
	map_offset Field_VeilrestKitchen, .LField_VeilrestKitchen_GRID
	map_offset Field_VeilrestKitchen, .LField_VeilrestKitchen_ANIMATION
	map_offset Field_VeilrestKitchen, .LField_VeilrestKitchen_BLEND
	map_offset Field_VeilrestKitchen, .LField_VeilrestKitchen_MARKERS
.LField_VeilrestKitchen_METATILES:
	.incbin "games/tbs/src/map/map_editor_veilrestkitchen/metatiles.delta1.lz"
	.balign 4, 0
.LField_VeilrestKitchen_SHAPES:
	.incbin "games/tbs/src/map/map_editor_veilrestkitchen/shapes.table.lz"
	.balign 4, 0
.LField_VeilrestKitchen_GRID:
	.incbin "games/tbs/src/map/map_editor_veilrestkitchen/map.grid.lz"
	.balign 4, 0
.LField_VeilrestKitchen_ANIMATION:
	.incbin "games/tbs/src/map/map_editor_veilrestkitchen/tileset_anims.script.lz"
	.balign 4, 0
.LField_VeilrestKitchen_BLEND:
	.incbin "games/tbs/src/map/map_editor_veilrestkitchen/blend.script.lz"
	.balign 4, 0
.LField_VeilrestKitchen_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Tileset_VeilrestKitchenPalette
Tileset_VeilrestKitchenPalette:
	.incbin "games/tbs/src/map/map_editor_veilrestkitchen/palette.gbapal.lz"
	.balign 4, 0
