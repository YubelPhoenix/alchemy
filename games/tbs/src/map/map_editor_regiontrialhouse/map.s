	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
	.global Field_EditorRegionTrialHouse
Field_EditorRegionTrialHouse:
	map_header 0, 0, 30, 20, 3, 1, 1, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 30, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 20, 16, 16, 0, 0, 255, 255
	map_offset Field_EditorRegionTrialHouse, .LField_EditorRegionTrialHouse_METATILES
	map_offset Field_EditorRegionTrialHouse, .LField_EditorRegionTrialHouse_SHAPES
	map_offset Field_EditorRegionTrialHouse, .LField_EditorRegionTrialHouse_GRID
	map_offset Field_EditorRegionTrialHouse
	map_offset Field_EditorRegionTrialHouse
	map_offset Field_EditorRegionTrialHouse, .LField_EditorRegionTrialHouse_MARKERS
.LField_EditorRegionTrialHouse_METATILES:
	.incbin "games/tbs/src/map/map_editor_regiontrialhouse/metatiles.delta1.lz"
	.balign 4, 0
.LField_EditorRegionTrialHouse_SHAPES:
	.incbin "games/tbs/src/map/map_editor_regiontrialhouse/shapes.table.lz"
	.balign 4, 0
.LField_EditorRegionTrialHouse_GRID:
	.incbin "games/tbs/src/map/map_editor_regiontrialhouse/map.grid.lz"
	.balign 4, 0
.LField_EditorRegionTrialHouse_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Tileset_EditorRegionTrialHousePalette
Tileset_EditorRegionTrialHousePalette:
	.incbin "games/tbs/src/map/map_editor_regiontrialhouse/palette.gbapal.lz"
	.balign 4, 0
	.global Tileset_EditorRegionTrialHouseTilesA
Tileset_EditorRegionTrialHouseTilesA:
	.incbin "games/tbs/src/map/map_editor_regiontrialhouse/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorRegionTrialHouseTilesB
Tileset_EditorRegionTrialHouseTilesB:
	.incbin "games/tbs/src/map/map_editor_regiontrialhouse/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorRegionTrialHouseTilesC
Tileset_EditorRegionTrialHouseTilesC:
	.incbin "games/tbs/src/map/map_editor_regiontrialhouse/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorRegionTrialHouseTilesD
Tileset_EditorRegionTrialHouseTilesD:
	.incbin "games/tbs/src/map/map_editor_regiontrialhouse/tiles_d.4bpp.mtf"
	.balign 4, 0
