	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
	.global Field_ParishPantry
Field_ParishPantry:
	map_header 0, 0, 32, 32, 3, 2, 1, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 32, 16, 16, 0, 0, 255, 255
	map_layer 32, 0, 16, 16, 0, 0, 255, 255
	map_offset Field_ParishPantry, .LField_ParishPantry_METATILES
	map_offset Field_ParishPantry, .LField_ParishPantry_SHAPES
	map_offset Field_ParishPantry, .LField_ParishPantry_GRID
	map_offset Field_ParishPantry, .LField_ParishPantry_ANIMATION
	map_offset Field_ParishPantry, .LField_ParishPantry_BLEND
	map_offset Field_ParishPantry, .LField_ParishPantry_MARKERS
.LField_ParishPantry_METATILES:
	.incbin "games/tbs/src/map/map_editor_parishpantry/metatiles.delta1.lz"
	.balign 4, 0
.LField_ParishPantry_SHAPES:
	.incbin "games/tbs/src/map/map_editor_parishpantry/shapes.table.lz"
	.balign 4, 0
.LField_ParishPantry_GRID:
	.incbin "games/tbs/src/map/map_editor_parishpantry/map.grid.lz"
	.balign 4, 0
.LField_ParishPantry_ANIMATION:
	.incbin "games/tbs/src/map/map_editor_parishpantry/tileset_anims.script.lz"
	.balign 4, 0
.LField_ParishPantry_BLEND:
	.incbin "games/tbs/src/map/map_editor_parishpantry/blend.script.lz"
	.balign 4, 0
.LField_ParishPantry_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Tileset_ParishPantryPalette
Tileset_ParishPantryPalette:
	.incbin "games/tbs/src/map/map_editor_parishpantry/palette.gbapal.lz"
	.balign 4, 0
