	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
	.global Field_EditorNorthroadWaystation
Field_EditorNorthroadWaystation:
	map_header 0, 0, 60, 52, 3, 2, 1, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 60, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 52, 16, 16, 0, 0, 255, 255
	map_offset Field_EditorNorthroadWaystation, .LField_EditorNorthroadWaystation_METATILES
	map_offset Field_EditorNorthroadWaystation, .LField_EditorNorthroadWaystation_SHAPES
	map_offset Field_EditorNorthroadWaystation, .LField_EditorNorthroadWaystation_GRID
	map_offset Field_EditorNorthroadWaystation
	map_offset Field_EditorNorthroadWaystation, .LField_EditorNorthroadWaystation_BLEND
	map_offset Field_EditorNorthroadWaystation, .LField_EditorNorthroadWaystation_MARKERS
.LField_EditorNorthroadWaystation_METATILES:
	.incbin "games/tbs/src/map/map_editor_northroadwaystation/metatiles.delta1.lz"
	.balign 4, 0
.LField_EditorNorthroadWaystation_SHAPES:
	.incbin "games/tbs/src/map/map_editor_northroadwaystation/shapes.table.lz"
	.balign 4, 0
.LField_EditorNorthroadWaystation_GRID:
	.incbin "games/tbs/src/map/map_editor_northroadwaystation/map.grid.lz"
	.balign 4, 0
.LField_EditorNorthroadWaystation_BLEND:
	.incbin "games/tbs/src/map/map_editor_northroadwaystation/blend.script.lz"
	.balign 4, 0
.LField_EditorNorthroadWaystation_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Tileset_EditorNorthroadWaystationPalette
Tileset_EditorNorthroadWaystationPalette:
	.incbin "games/tbs/src/map/map_editor_northroadwaystation/palette.gbapal.lz"
	.balign 4, 0
	.global Tileset_EditorNorthroadWaystationTilesA
Tileset_EditorNorthroadWaystationTilesA:
	.incbin "games/tbs/src/map/map_editor_northroadwaystation/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorNorthroadWaystationTilesB
Tileset_EditorNorthroadWaystationTilesB:
	.incbin "games/tbs/src/map/map_editor_northroadwaystation/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorNorthroadWaystationTilesC
Tileset_EditorNorthroadWaystationTilesC:
	.incbin "games/tbs/src/map/map_editor_northroadwaystation/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorNorthroadWaystationTilesD
Tileset_EditorNorthroadWaystationTilesD:
	.incbin "games/tbs/src/map/map_editor_northroadwaystation/tiles_d.4bpp.mtf"
	.balign 4, 0
