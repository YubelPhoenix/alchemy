	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
	.global Field_EditorRegionTrialOutpost
Field_EditorRegionTrialOutpost:
	map_header 0, 0, 40, 30, 3, 1, 1, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 40, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 30, 16, 16, 0, 0, 255, 255
	map_offset Field_EditorRegionTrialOutpost, .LField_EditorRegionTrialOutpost_METATILES
	map_offset Field_EditorRegionTrialOutpost, .LField_EditorRegionTrialOutpost_SHAPES
	map_offset Field_EditorRegionTrialOutpost, .LField_EditorRegionTrialOutpost_GRID
	map_offset Field_EditorRegionTrialOutpost
	map_offset Field_EditorRegionTrialOutpost
	map_offset Field_EditorRegionTrialOutpost, .LField_EditorRegionTrialOutpost_MARKERS
.LField_EditorRegionTrialOutpost_METATILES:
	.incbin "games/tbs/src/map/map_editor_regiontrialoutpost/metatiles.delta1.lz"
	.balign 4, 0
.LField_EditorRegionTrialOutpost_SHAPES:
	.incbin "games/tbs/src/map/map_editor_regiontrialoutpost/shapes.table.lz"
	.balign 4, 0
.LField_EditorRegionTrialOutpost_GRID:
	.incbin "games/tbs/src/map/map_editor_regiontrialoutpost/map.grid.lz"
	.balign 4, 0
.LField_EditorRegionTrialOutpost_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Tileset_EditorRegionTrialOutpostPalette
Tileset_EditorRegionTrialOutpostPalette:
	.incbin "games/tbs/src/map/map_editor_regiontrialoutpost/palette.gbapal.lz"
	.balign 4, 0
	.global Tileset_EditorRegionTrialOutpostTilesA
Tileset_EditorRegionTrialOutpostTilesA:
	.incbin "games/tbs/src/map/map_editor_regiontrialoutpost/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorRegionTrialOutpostTilesB
Tileset_EditorRegionTrialOutpostTilesB:
	.incbin "games/tbs/src/map/map_editor_regiontrialoutpost/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorRegionTrialOutpostTilesC
Tileset_EditorRegionTrialOutpostTilesC:
	.incbin "games/tbs/src/map/map_editor_regiontrialoutpost/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorRegionTrialOutpostTilesD
Tileset_EditorRegionTrialOutpostTilesD:
	.incbin "games/tbs/src/map/map_editor_regiontrialoutpost/tiles_d.4bpp.mtf"
	.balign 4, 0
