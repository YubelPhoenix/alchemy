	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
	.global Field_EditorNorthroadStorehouse
Field_EditorNorthroadStorehouse:
	map_header 0, 0, 36, 28, 3, 1, 2, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 36, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 28, 16, 16, 0, 0, 255, 255
	map_offset Field_EditorNorthroadStorehouse, .LField_EditorNorthroadStorehouse_METATILES
	map_offset Field_EditorNorthroadStorehouse, .LField_EditorNorthroadStorehouse_SHAPES
	map_offset Field_EditorNorthroadStorehouse, .LField_EditorNorthroadStorehouse_GRID
	map_offset Field_EditorNorthroadStorehouse, .LField_EditorNorthroadStorehouse_ANIMATION
	map_offset Field_EditorNorthroadStorehouse, .LField_EditorNorthroadStorehouse_BLEND
	map_offset Field_EditorNorthroadStorehouse, .LField_EditorNorthroadStorehouse_MARKERS
.LField_EditorNorthroadStorehouse_METATILES:
	.incbin "games/tbs/src/map/map_editor_northroadstorehouse/metatiles.delta1.lz"
	.balign 4, 0
.LField_EditorNorthroadStorehouse_SHAPES:
	.incbin "games/tbs/src/map/map_editor_northroadstorehouse/shapes.table.lz"
	.balign 4, 0
.LField_EditorNorthroadStorehouse_GRID:
	.incbin "games/tbs/src/map/map_editor_northroadstorehouse/map.grid.lz"
	.balign 4, 0
.LField_EditorNorthroadStorehouse_ANIMATION:
	.incbin "games/tbs/src/map/map_editor_northroadstorehouse/tileset_anims.script.lz"
	.balign 4, 0
.LField_EditorNorthroadStorehouse_BLEND:
	.incbin "games/tbs/src/map/map_editor_northroadstorehouse/blend.script.lz"
	.balign 4, 0
.LField_EditorNorthroadStorehouse_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Tileset_EditorNorthroadStorehousePalette
Tileset_EditorNorthroadStorehousePalette:
	.incbin "games/tbs/src/map/map_editor_northroadstorehouse/palette.gbapal.lz"
	.balign 4, 0
	.global Tileset_EditorNorthroadStorehouseTilesA
Tileset_EditorNorthroadStorehouseTilesA:
	.incbin "games/tbs/src/map/map_editor_northroadstorehouse/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorNorthroadStorehouseTilesB
Tileset_EditorNorthroadStorehouseTilesB:
	.incbin "games/tbs/src/map/map_editor_northroadstorehouse/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorNorthroadStorehouseTilesC
Tileset_EditorNorthroadStorehouseTilesC:
	.incbin "games/tbs/src/map/map_editor_northroadstorehouse/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorNorthroadStorehouseTilesD
Tileset_EditorNorthroadStorehouseTilesD:
	.incbin "games/tbs/src/map/map_editor_northroadstorehouse/tiles_d.4bpp.mtf"
	.balign 4, 0
