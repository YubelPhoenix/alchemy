	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
	.global Field_ParishMenderHome
Field_ParishMenderHome:
	map_header 0, 0, 32, 32, 3, 2, 1, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 32, 16, 16, 0, 0, 255, 255
	map_layer 32, 0, 16, 16, 0, 0, 255, 255
	map_offset Field_ParishMenderHome, .LField_ParishMenderHome_METATILES
	map_offset Field_ParishMenderHome, .LField_ParishMenderHome_SHAPES
	map_offset Field_ParishMenderHome, .LField_ParishMenderHome_GRID
	map_offset Field_ParishMenderHome, .LField_ParishMenderHome_ANIMATION
	map_offset Field_ParishMenderHome, .LField_ParishMenderHome_BLEND
	map_offset Field_ParishMenderHome, .LField_ParishMenderHome_MARKERS
.LField_ParishMenderHome_METATILES:
	.incbin "games/tbs/src/map/map_editor_parishmenderhome/metatiles.delta1.lz"
	.balign 4, 0
.LField_ParishMenderHome_SHAPES:
	.incbin "games/tbs/src/map/map_editor_parishmenderhome/shapes.table.lz"
	.balign 4, 0
.LField_ParishMenderHome_GRID:
	.incbin "games/tbs/src/map/map_editor_parishmenderhome/map.grid.lz"
	.balign 4, 0
.LField_ParishMenderHome_ANIMATION:
	.incbin "games/tbs/src/map/map_editor_parishmenderhome/tileset_anims.script.lz"
	.balign 4, 0
.LField_ParishMenderHome_BLEND:
	.incbin "games/tbs/src/map/map_editor_parishmenderhome/blend.script.lz"
	.balign 4, 0
.LField_ParishMenderHome_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Tileset_ParishMenderHomePalette
Tileset_ParishMenderHomePalette:
	.incbin "games/tbs/src/map/map_editor_parishmenderhome/palette.gbapal.lz"
	.balign 4, 0
