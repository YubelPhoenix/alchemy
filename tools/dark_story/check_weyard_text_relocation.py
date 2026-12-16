#!/usr/bin/env python3
"""Verify relocated English message archive and decoder literals in the linked ROM.
Does not execute the native decoder or verify text rendering.
"""
import re, subprocess, struct
from pathlib import Path
from check_story_contract import ROOT
build=ROOT/'out/tbs-en'; rom=(build/'tbs-en.gba').read_bytes(); link=(build/'tbs-en.map').read_text()
obj=build/'obj/games/tbs/text/messages.o'; decoder=build/'obj/games/tbs/src/graphics/text/decode_symbol.o'
def section(path,name):
 data=path.read_bytes();off=struct.unpack_from('<I',data,32)[0];size,num,st=struct.unpack_from('<HHH',data,46);assert size==40
 rows=[struct.unpack_from('<10I',data,off+i*size) for i in range(num)];names=rows[st];strings=data[names[4]:names[4]+names[5]]
 for r in rows:
  if strings[r[0]:].split(b'\0',1)[0].decode()==name:return data[r[4]:r[4]+r[5]]
 raise AssertionError(name)
def relocations(path):
 s=subprocess.check_output(['arm-none-eabi-readelf','-r',str(path)],text=True)
 return [(int(m[1],16),m[2]) for m in re.finditer(r'^([0-9a-f]+)\s+\S+\s+R_ARM_ABS32\s+\S+\s+(\w+)',s,re.M)]
nm=subprocess.check_output(['arm-none-eabi-nm',str(build/'tbs-en.elf')],text=True)
syms={m[2]:int(m[1],16) for m in re.finditer(r'^([0-9a-f]+)\s+\w\s+(\w+)$',nm,re.M)}
archive=bytearray(section(obj,'.rodata'));start=syms['Text_MessageModels'];assert start>=0x08800000 and start+len(archive)<=0x08000000+len(rom)
fix=relocations(obj);assert fix and all(n=='Text_MessageModels' for _,n in fix)
for o,n in fix:
 raw=struct.unpack_from('<I',archive,o)[0];assert raw<len(archive)
 struct.pack_into('<I',archive,o,raw+syms[n])
assert archive==rom[start-0x08000000:start-0x08000000+len(archive)]
for symbol in ('Text_MessageModels','Text_MessageContexts','Text_MessageBanks'):assert start<=syms[symbol]<start+len(archive)
decbase=syms['Text_DecodeSymbol'];r=relocations(decoder);assert {name for _,name in r}=={'Text_MessageContexts','Text_MessageBanks'}
for o,n in r: assert struct.unpack_from('<I',rom,decbase-0x08000000+o)[0]==syms[n]
assert len(rom)<=32*1024*1024
assert ((-sum(rom[0xa0:0xbd])-0x19)&255)==rom[0xbd]
registry=(ROOT/'games/tbs/objects.tsv').read_text();assert 'main\trom_main_02\tgames/tbs/text/messages\t.rodata\tja de es fr it\n' in registry and 'main\trom_tail_03\tgames/tbs/text/messages\t.rodata\ten\n' in registry
print(f'Archive {len(archive):,} B at {start:#010x}: all {len(fix)} internal pointer relocations and every ROM byte verified.')
print(f'Both native ARM decoder literal pointers resolve into the relocated archive. ROM header checksum valid; ROM size {len(rom):,} B.')
