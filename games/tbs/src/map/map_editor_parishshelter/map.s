	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
	.global Field_ParishShelter
Field_ParishShelter:
	map_header 0, 0, 36, 28, 3, 1, 2, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 36, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 28, 16, 16, 0, 0, 255, 255
	map_offset Field_ParishShelter, .LField_ParishShelter_METATILES
	map_offset Field_ParishShelter, .LField_ParishShelter_SHAPES
	map_offset Field_ParishShelter, .LField_ParishShelter_GRID
	map_offset Field_ParishShelter, .LField_ParishShelter_ANIMATION
	map_offset Field_ParishShelter, .LField_ParishShelter_BLEND
	map_offset Field_ParishShelter, .LField_ParishShelter_MARKERS
.LField_ParishShelter_METATILES:
	.incbin "games/tbs/src/map/map_editor_parishshelter/metatiles.delta1.lz"
	.balign 4, 0
.LField_ParishShelter_SHAPES:
	.incbin "games/tbs/src/map/map_editor_parishshelter/shapes.table.lz"
	.balign 4, 0
.LField_ParishShelter_GRID:
	.incbin "games/tbs/src/map/map_editor_parishshelter/map.grid.lz"
	.balign 4, 0
.LField_ParishShelter_ANIMATION:
	.incbin "games/tbs/src/map/map_editor_parishshelter/tileset_anims.script.lz"
	.balign 4, 0
.LField_ParishShelter_BLEND:
	.incbin "games/tbs/src/map/map_editor_parishshelter/blend.script.lz"
	.balign 4, 0
.LField_ParishShelter_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Tileset_ParishShelterPalette
Tileset_ParishShelterPalette:
	.incbin "games/tbs/src/map/map_editor_parishshelter/palette.gbapal.lz"
	.balign 4, 0
