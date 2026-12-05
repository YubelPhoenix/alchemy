	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
	.global Field_VeilrestProvisioner
Field_VeilrestProvisioner:
	map_header 0, 0, 40, 34, 3, 2, 1, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 34, 16, 16, 0, 0, 255, 255
	map_layer 40, 0, 16, 16, 0, 0, 255, 255
	map_offset Field_VeilrestProvisioner, .LField_VeilrestProvisioner_METATILES
	map_offset Field_VeilrestProvisioner, .LField_VeilrestProvisioner_SHAPES
	map_offset Field_VeilrestProvisioner, .LField_VeilrestProvisioner_GRID
	map_offset Field_VeilrestProvisioner, .LField_VeilrestProvisioner_ANIMATION
	map_offset Field_VeilrestProvisioner, .LField_VeilrestProvisioner_BLEND
	map_offset Field_VeilrestProvisioner, .LField_VeilrestProvisioner_MARKERS
.LField_VeilrestProvisioner_METATILES:
	.incbin "games/tbs/src/map/map_editor_veilrestprovisioner/metatiles.delta1.lz"
	.balign 4, 0
.LField_VeilrestProvisioner_SHAPES:
	.incbin "games/tbs/src/map/map_editor_veilrestprovisioner/shapes.table.lz"
	.balign 4, 0
.LField_VeilrestProvisioner_GRID:
	.incbin "games/tbs/src/map/map_editor_veilrestprovisioner/map.grid.lz"
	.balign 4, 0
.LField_VeilrestProvisioner_ANIMATION:
	.incbin "games/tbs/src/map/map_editor_veilrestprovisioner/tileset_anims.script.lz"
	.balign 4, 0
.LField_VeilrestProvisioner_BLEND:
	.incbin "games/tbs/src/map/map_editor_veilrestprovisioner/blend.script.lz"
	.balign 4, 0
.LField_VeilrestProvisioner_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Tileset_VeilrestProvisionerPalette
Tileset_VeilrestProvisionerPalette:
	.incbin "games/tbs/src/map/map_editor_veilrestprovisioner/palette.gbapal.lz"
	.balign 4, 0
