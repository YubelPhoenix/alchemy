	.section .rodata
	.balign 4, 0
	.global Field_PerspectiveDataA
Field_PerspectiveDataA:
	.incbin "games/tbs/src/map/world/blocks.blocks"
	.balign 4, 0
	.global Field_DefaultGridCells
Field_DefaultGridCells:
	.incbin "games/tbs/src/map/default/metatiles.table.lz"
	.byte 0x01	@ PACKER: left in the buffer by Field_PerspectiveDataA+0x39eb
	.balign 4, 0
	.global Field_DefaultTileAnimation
Field_DefaultTileAnimation:
	.incbin "games/tbs/src/map/default/tileset_anims.table.lz"
	.byte 0x6b, 0x4e, 0xad	@ PACKER: left in the buffer by Field_DefaultGridCells+0x151
	.balign 4, 0
	.global Field_DefaultMetatileAttributes
Field_DefaultMetatileAttributes:
	.incbin "games/tbs/src/map/default/collision.collision.lz"
	.byte 0xfa, 0x60	@ PACKER: left in the buffer by Field_DefaultGridCells+0x48e
	.balign 4, 0
