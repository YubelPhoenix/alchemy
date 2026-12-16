	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
	.global Field_AqueductRegulator
Field_AqueductRegulator:
	map_header 0, 0, 48, 40, 3, 1, 1, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 48, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 40, 16, 16, 0, 0, 255, 255
	map_offset Field_AqueductRegulator, .LField_AqueductRegulator_METATILES
	map_offset Field_AqueductRegulator, .LField_AqueductRegulator_SHAPES
	map_offset Field_AqueductRegulator, .LField_AqueductRegulator_GRID
	map_offset Field_AqueductRegulator, .LField_AqueductRegulator_ANIMATION
	map_offset Field_AqueductRegulator, .LField_AqueductRegulator_BLEND
	map_offset Field_AqueductRegulator, .LField_AqueductRegulator_MARKERS
.LField_AqueductRegulator_METATILES:
	.incbin "games/tbs/src/map/map_editor_aqueductregulator/metatiles.delta1.lz"
	.balign 4, 0
.LField_AqueductRegulator_SHAPES:
	.incbin "games/tbs/src/map/map_editor_aqueductregulator/shapes.table.lz"
	.balign 4, 0
.LField_AqueductRegulator_GRID:
	.incbin "games/tbs/src/map/map_editor_aqueductregulator/map.grid.lz"
	.balign 4, 0
.LField_AqueductRegulator_ANIMATION:
	.incbin "games/tbs/src/map/map_editor_aqueductregulator/tileset_anims.script.lz"
	.balign 4, 0
.LField_AqueductRegulator_BLEND:
	.incbin "games/tbs/src/map/map_editor_aqueductregulator/blend.script.lz"
	.balign 4, 0
.LField_AqueductRegulator_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Tileset_AqueductRegulatorPalette
Tileset_AqueductRegulatorPalette:
	.incbin "games/tbs/src/map/map_editor_aqueductregulator/palette.gbapal.lz"
	.balign 4, 0
