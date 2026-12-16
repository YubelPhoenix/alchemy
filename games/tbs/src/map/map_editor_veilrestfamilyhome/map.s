	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
	.global Field_VeilrestFamilyHome
Field_VeilrestFamilyHome:
	map_header 0, 0, 40, 34, 3, 2, 1, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 34, 16, 16, 0, 0, 255, 255
	map_layer 40, 0, 16, 16, 0, 0, 255, 255
	map_offset Field_VeilrestFamilyHome, .LField_VeilrestFamilyHome_METATILES
	map_offset Field_VeilrestFamilyHome, .LField_VeilrestFamilyHome_SHAPES
	map_offset Field_VeilrestFamilyHome, .LField_VeilrestFamilyHome_GRID
	map_offset Field_VeilrestFamilyHome, .LField_VeilrestFamilyHome_ANIMATION
	map_offset Field_VeilrestFamilyHome, .LField_VeilrestFamilyHome_BLEND
	map_offset Field_VeilrestFamilyHome, .LField_VeilrestFamilyHome_MARKERS
.LField_VeilrestFamilyHome_METATILES:
	.incbin "games/tbs/src/map/map_editor_veilrestfamilyhome/metatiles.delta1.lz"
	.balign 4, 0
.LField_VeilrestFamilyHome_SHAPES:
	.incbin "games/tbs/src/map/map_editor_veilrestfamilyhome/shapes.table.lz"
	.balign 4, 0
.LField_VeilrestFamilyHome_GRID:
	.incbin "games/tbs/src/map/map_editor_veilrestfamilyhome/map.grid.lz"
	.balign 4, 0
.LField_VeilrestFamilyHome_ANIMATION:
	.incbin "games/tbs/src/map/map_editor_veilrestfamilyhome/tileset_anims.script.lz"
	.balign 4, 0
.LField_VeilrestFamilyHome_BLEND:
	.incbin "games/tbs/src/map/map_editor_veilrestfamilyhome/blend.script.lz"
	.balign 4, 0
.LField_VeilrestFamilyHome_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Tileset_VeilrestFamilyHomePalette
Tileset_VeilrestFamilyHomePalette:
	.incbin "games/tbs/src/map/map_editor_veilrestfamilyhome/palette.gbapal.lz"
	.balign 4, 0
