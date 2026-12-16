@ Formation 428: native TLA BGM 54 tone map. Unused program rows are inert.
@ Read original TLA editable samples through the existing ags-audio conversion.
	.macro voice kind:req, key:req, length:req, pan:req, target:req, attack:req, decay:req, sustain:req, release:req
	.byte \kind, \key, \length, \pan
	.4byte \target
	.byte \attack, \decay, \sustain, \release
	.endm
	.section .rodata
	.balign 4
	.global AnotherVale_DoomVoices
AnotherVale_DoomVoices:
	.rept 33
	voice 0x01, 60, 0, 0, 2, 0, 0, 15, 0
	.endr
	voice 0x00, 60, 0, 0, AnotherVale_DoomWave02, 255, 0, 255, 165 @ program 33
	.rept 14
	voice 0x01, 60, 0, 0, 2, 0, 0, 15, 0
	.endr
	voice 0x00, 60, 0, 0, AnotherVale_DoomWave06, 255, 0, 255, 216 @ program 48
	.rept 3
	voice 0x01, 60, 0, 0, 2, 0, 0, 15, 0
	.endr
	voice 0x00, 60, 0, 0, AnotherVale_DoomWave07, 255, 0, 255, 165 @ program 52
	.rept 8
	voice 0x01, 60, 0, 0, 2, 0, 0, 15, 0
	.endr
	voice 0x00, 60, 0, 0, AnotherVale_DoomWave09, 255, 0, 255, 165 @ program 61
	.rept 18
	voice 0x01, 60, 0, 0, 2, 0, 0, 15, 0
	.endr
	voice 0x00, 60, 0, 0, Sound_SynthPulse0, 85, 165, 193, 178 @ program 80
	.rept 2
	voice 0x01, 60, 0, 0, 2, 0, 0, 15, 0
	.endr
	voice 0x00, 60, 0, 0, Sound_SynthSaw, 85, 165, 167, 178 @ program 83
	.rept 43
	voice 0x01, 60, 0, 0, 2, 0, 0, 15, 0
	.endr
	voice 0x80, 0, 0, 0, AnotherVale_DoomDrums - 35 * 12, 0, 0, 0, 0 @ program 127
AnotherVale_DoomDrums:
	voice 0x00, 60, 0, 192, AnotherVale_DoomWave25, 255, 0, 255, 165
	voice 0x08, 60, 0, 192, AnotherVale_DoomWave26, 255, 0, 255, 216
	voice 0x00, 60, 0, 197, AnotherVale_DoomWave27, 255, 0, 255, 165
	voice 0x08, 60, 0, 197, AnotherVale_DoomWave28, 255, 0, 255, 216
	voice 0x08, 60, 0, 192, AnotherVale_DoomWave29, 255, 0, 255, 216
	voice 0x08, 60, 0, 197, AnotherVale_DoomWave30, 255, 0, 255, 216
	voice 0x00, 50, 0, 152, AnotherVale_DoomWave31, 255, 0, 255, 216
	voice 0x08, 60, 0, 202, AnotherVale_DoomWave32, 128, 0, 255, 216
	voice 0x00, 55, 0, 172, AnotherVale_DoomWave31, 255, 0, 255, 216
	voice 0x08, 60, 0, 192, AnotherVale_DoomWave31, 255, 0, 255, 216
	voice 0x08, 60, 0, 192, AnotherVale_DoomWave31, 255, 0, 255, 216
	voice 0x08, 60, 0, 202, AnotherVale_DoomWave33, 255, 0, 255, 165
	voice 0x08, 60, 0, 192, AnotherVale_DoomWave31, 255, 0, 255, 216
	voice 0x00, 65, 0, 212, AnotherVale_DoomWave31, 255, 0, 255, 216
	voice 0x08, 60, 0, 202, AnotherVale_DoomWave34, 255, 252, 0, 165
	voice 0x00, 70, 0, 232, AnotherVale_DoomWave31, 255, 0, 255, 216
	voice 0x08, 60, 0, 172, AnotherVale_DoomWave35, 255, 249, 0, 165
	.balign 4
AnotherVale_DoomWave02:
	.incbin "games/tla/sound/sample/wave_02.pcm8.bin"
	.balign 4
AnotherVale_DoomWave06:
	.incbin "games/tla/sound/sample/wave_06.pcm8.bin"
	.balign 4
AnotherVale_DoomWave07:
	.incbin "games/tla/sound/sample/wave_07.pcm8.bin"
	.balign 4
AnotherVale_DoomWave09:
	.incbin "games/tla/sound/sample/wave_09.pcm8.bin"
	.balign 4
AnotherVale_DoomWave25:
	.incbin "games/tla/sound/sample/wave_25.pcm8.bin"
	.balign 4
AnotherVale_DoomWave26:
	.incbin "games/tla/sound/sample/wave_26.pcm8.bin"
	.balign 4
AnotherVale_DoomWave27:
	.incbin "games/tla/sound/sample/wave_27.pcm8.bin"
	.balign 4
AnotherVale_DoomWave28:
	.incbin "games/tla/sound/sample/wave_28.pcm8.bin"
	.balign 4
AnotherVale_DoomWave29:
	.incbin "games/tla/sound/sample/wave_29.pcm8.bin"
	.balign 4
AnotherVale_DoomWave30:
	.incbin "games/tla/sound/sample/wave_30.pcm8.bin"
	.balign 4
AnotherVale_DoomWave31:
	.incbin "games/tla/sound/sample/wave_31.pcm8.bin"
	.balign 4
AnotherVale_DoomWave32:
	.incbin "games/tla/sound/sample/wave_32.pcm8.bin"
	.balign 4
AnotherVale_DoomWave33:
	.incbin "games/tla/sound/sample/wave_33.pcm8.bin"
	.balign 4
AnotherVale_DoomWave34:
	.incbin "games/tla/sound/sample/wave_34.pcm8.bin"
	.balign 4
AnotherVale_DoomWave35:
	.incbin "games/tla/sound/sample/wave_35.pcm8.bin"
