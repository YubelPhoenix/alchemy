	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
	.global Field_EditorNorthroadRefuge
Field_EditorNorthroadRefuge:
	map_header 0, 0, 40, 32, 3, 1, 2, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 40, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 32, 16, 16, 0, 0, 255, 255
	map_offset Field_EditorNorthroadRefuge, .LField_EditorNorthroadRefuge_METATILES
	map_offset Field_EditorNorthroadRefuge, .LField_EditorNorthroadRefuge_SHAPES
	map_offset Field_EditorNorthroadRefuge, .LField_EditorNorthroadRefuge_GRID
	map_offset Field_EditorNorthroadRefuge, .LField_EditorNorthroadRefuge_ANIMATION
	map_offset Field_EditorNorthroadRefuge, .LField_EditorNorthroadRefuge_BLEND
	map_offset Field_EditorNorthroadRefuge, .LField_EditorNorthroadRefuge_MARKERS
.LField_EditorNorthroadRefuge_METATILES:
	.incbin "games/tbs/src/map/map_editor_northroadrefuge/metatiles.delta1.lz"
	.balign 4, 0
.LField_EditorNorthroadRefuge_SHAPES:
	.incbin "games/tbs/src/map/map_editor_northroadrefuge/shapes.table.lz"
	.balign 4, 0
.LField_EditorNorthroadRefuge_GRID:
	.incbin "games/tbs/src/map/map_editor_northroadrefuge/map.grid.lz"
	.balign 4, 0
.LField_EditorNorthroadRefuge_ANIMATION:
	.incbin "games/tbs/src/map/map_editor_northroadrefuge/tileset_anims.script.lz"
	.balign 4, 0
.LField_EditorNorthroadRefuge_BLEND:
	.incbin "games/tbs/src/map/map_editor_northroadrefuge/blend.script.lz"
	.balign 4, 0
.LField_EditorNorthroadRefuge_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Tileset_EditorNorthroadRefugePalette
Tileset_EditorNorthroadRefugePalette:
	.incbin "games/tbs/src/map/map_editor_northroadrefuge/palette.gbapal.lz"
	.balign 4, 0
	.global Tileset_EditorNorthroadRefugeTilesA
Tileset_EditorNorthroadRefugeTilesA:
	.incbin "games/tbs/src/map/map_editor_northroadrefuge/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorNorthroadRefugeTilesB
Tileset_EditorNorthroadRefugeTilesB:
	.incbin "games/tbs/src/map/map_editor_northroadrefuge/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorNorthroadRefugeTilesC
Tileset_EditorNorthroadRefugeTilesC:
	.incbin "games/tbs/src/map/map_editor_northroadrefuge/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorNorthroadRefugeTilesD
Tileset_EditorNorthroadRefugeTilesD:
	.incbin "games/tbs/src/map/map_editor_northroadrefuge/tiles_d.4bpp.mtf"
	.balign 4, 0
