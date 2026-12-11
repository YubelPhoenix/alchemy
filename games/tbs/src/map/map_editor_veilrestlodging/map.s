	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
	.global Field_VeilrestLodging
Field_VeilrestLodging:
	map_header 0, 0, 30, 36, 3, 2, 1, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 36, 16, 16, 0, 0, 255, 255
	map_layer 30, 0, 16, 16, 0, 0, 255, 255
	map_offset Field_VeilrestLodging, .LField_VeilrestLodging_METATILES
	map_offset Field_VeilrestLodging, .LField_VeilrestLodging_SHAPES
	map_offset Field_VeilrestLodging, .LField_VeilrestLodging_GRID
	map_offset Field_VeilrestLodging, .LField_VeilrestLodging_ANIMATION
	map_offset Field_VeilrestLodging, .LField_VeilrestLodging_BLEND
	map_offset Field_VeilrestLodging, .LField_VeilrestLodging_MARKERS
.LField_VeilrestLodging_METATILES:
	.incbin "games/tbs/src/map/map_editor_veilrestlodging/metatiles.delta1.lz"
	.balign 4, 0
.LField_VeilrestLodging_SHAPES:
	.incbin "games/tbs/src/map/map_editor_veilrestlodging/shapes.table.lz"
	.balign 4, 0
.LField_VeilrestLodging_GRID:
	.incbin "games/tbs/src/map/map_editor_veilrestlodging/map.grid.lz"
	.balign 4, 0
.LField_VeilrestLodging_ANIMATION:
	.incbin "games/tbs/src/map/map_editor_veilrestlodging/tileset_anims.script.lz"
	.balign 4, 0
.LField_VeilrestLodging_BLEND:
	.incbin "games/tbs/src/map/map_editor_veilrestlodging/blend.script.lz"
	.balign 4, 0
.LField_VeilrestLodging_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Tileset_VeilrestLodgingPalette
Tileset_VeilrestLodgingPalette:
	.incbin "games/tbs/src/map/map_editor_veilrestlodging/palette.gbapal.lz"
	.balign 4, 0
