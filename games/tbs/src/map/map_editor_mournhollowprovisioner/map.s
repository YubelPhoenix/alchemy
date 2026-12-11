	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
	.global Field_EditorMournhollowProvisioner
Field_EditorMournhollowProvisioner:
	map_header 0, 0, 52, 34, 3, 1, 2, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 52, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 34, 16, 16, 0, 0, 255, 255
	map_offset Field_EditorMournhollowProvisioner, .LField_EditorMournhollowProvisioner_METATILES
	map_offset Field_EditorMournhollowProvisioner, .LField_EditorMournhollowProvisioner_SHAPES
	map_offset Field_EditorMournhollowProvisioner, .LField_EditorMournhollowProvisioner_GRID
	map_offset Field_EditorMournhollowProvisioner, .LField_EditorMournhollowProvisioner_ANIMATION
	map_offset Field_EditorMournhollowProvisioner, .LField_EditorMournhollowProvisioner_BLEND
	map_offset Field_EditorMournhollowProvisioner, .LField_EditorMournhollowProvisioner_MARKERS
.LField_EditorMournhollowProvisioner_METATILES:
	.incbin "games/tbs/src/map/map_editor_mournhollowprovisioner/metatiles.delta1.lz"
	.balign 4, 0
.LField_EditorMournhollowProvisioner_SHAPES:
	.incbin "games/tbs/src/map/map_editor_mournhollowprovisioner/shapes.table.lz"
	.balign 4, 0
.LField_EditorMournhollowProvisioner_GRID:
	.incbin "games/tbs/src/map/map_editor_mournhollowprovisioner/map.grid.lz"
	.balign 4, 0
.LField_EditorMournhollowProvisioner_ANIMATION:
	.incbin "games/tbs/src/map/map_editor_mournhollowprovisioner/tileset_anims.script.lz"
	.balign 4, 0
.LField_EditorMournhollowProvisioner_BLEND:
	.incbin "games/tbs/src/map/map_editor_mournhollowprovisioner/blend.script.lz"
	.balign 4, 0
.LField_EditorMournhollowProvisioner_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Tileset_EditorMournhollowProvisionerPalette
Tileset_EditorMournhollowProvisionerPalette:
	.incbin "games/tbs/src/map/map_editor_mournhollowprovisioner/palette.gbapal.lz"
	.balign 4, 0
