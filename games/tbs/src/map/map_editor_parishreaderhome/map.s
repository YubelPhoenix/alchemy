	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
	.global Field_ParishReaderHome
Field_ParishReaderHome:
	map_header 0, 0, 32, 38, 3, 2, 0, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 32, 0, 16, 16, 0, 0, 255, 255
	map_layer 64, 0, 16, 16, 0, 0, 255, 255
	map_offset Field_ParishReaderHome, .LField_ParishReaderHome_METATILES
	map_offset Field_ParishReaderHome, .LField_ParishReaderHome_SHAPES
	map_offset Field_ParishReaderHome, .LField_ParishReaderHome_GRID
	map_offset Field_ParishReaderHome, .LField_ParishReaderHome_ANIMATION
	map_offset Field_ParishReaderHome, .LField_ParishReaderHome_BLEND
	map_offset Field_ParishReaderHome, .LField_ParishReaderHome_MARKERS
.LField_ParishReaderHome_METATILES:
	.incbin "games/tbs/src/map/map_editor_parishreaderhome/metatiles.delta1.lz"
	.balign 4, 0
.LField_ParishReaderHome_SHAPES:
	.incbin "games/tbs/src/map/map_editor_parishreaderhome/shapes.table.lz"
	.balign 4, 0
.LField_ParishReaderHome_GRID:
	.incbin "games/tbs/src/map/map_editor_parishreaderhome/map.grid.lz"
	.balign 4, 0
.LField_ParishReaderHome_ANIMATION:
	.incbin "games/tbs/src/map/map_editor_parishreaderhome/tileset_anims.script.lz"
	.balign 4, 0
.LField_ParishReaderHome_BLEND:
	.incbin "games/tbs/src/map/map_editor_parishreaderhome/blend.script.lz"
	.balign 4, 0
.LField_ParishReaderHome_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Tileset_ParishReaderHomePalette
Tileset_ParishReaderHomePalette:
	.incbin "games/tbs/src/map/map_editor_parishreaderhome/palette.gbapal.lz"
	.balign 4, 0
