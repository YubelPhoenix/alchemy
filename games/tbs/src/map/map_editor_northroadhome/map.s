	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
	.global Field_EditorNorthroadHome
Field_EditorNorthroadHome:
	map_header 0, 0, 36, 28, 3, 1, 2, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 36, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 28, 16, 16, 0, 0, 255, 255
	map_offset Field_EditorNorthroadHome, .LField_EditorNorthroadHome_METATILES
	map_offset Field_EditorNorthroadHome, .LField_EditorNorthroadHome_SHAPES
	map_offset Field_EditorNorthroadHome, .LField_EditorNorthroadHome_GRID
	map_offset Field_EditorNorthroadHome, .LField_EditorNorthroadHome_ANIMATION
	map_offset Field_EditorNorthroadHome, .LField_EditorNorthroadHome_BLEND
	map_offset Field_EditorNorthroadHome, .LField_EditorNorthroadHome_MARKERS
.LField_EditorNorthroadHome_METATILES:
	.incbin "games/tbs/src/map/map_editor_northroadhome/metatiles.delta1.lz"
	.balign 4, 0
.LField_EditorNorthroadHome_SHAPES:
	.incbin "games/tbs/src/map/map_editor_northroadhome/shapes.table.lz"
	.balign 4, 0
.LField_EditorNorthroadHome_GRID:
	.incbin "games/tbs/src/map/map_editor_northroadhome/map.grid.lz"
	.balign 4, 0
.LField_EditorNorthroadHome_ANIMATION:
	.incbin "games/tbs/src/map/map_editor_northroadhome/tileset_anims.script.lz"
	.balign 4, 0
.LField_EditorNorthroadHome_BLEND:
	.incbin "games/tbs/src/map/map_editor_northroadhome/blend.script.lz"
	.balign 4, 0
.LField_EditorNorthroadHome_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Tileset_EditorNorthroadHomePalette
Tileset_EditorNorthroadHomePalette:
	.incbin "games/tbs/src/map/map_editor_northroadhome/palette.gbapal.lz"
	.balign 4, 0
	.global Tileset_EditorNorthroadHomeTilesA
Tileset_EditorNorthroadHomeTilesA:
	.incbin "games/tbs/src/map/map_editor_northroadhome/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorNorthroadHomeTilesB
Tileset_EditorNorthroadHomeTilesB:
	.incbin "games/tbs/src/map/map_editor_northroadhome/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorNorthroadHomeTilesC
Tileset_EditorNorthroadHomeTilesC:
	.incbin "games/tbs/src/map/map_editor_northroadhome/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorNorthroadHomeTilesD
Tileset_EditorNorthroadHomeTilesD:
	.incbin "games/tbs/src/map/map_editor_northroadhome/tiles_d.4bpp.mtf"
	.balign 4, 0
