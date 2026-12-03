#!/usr/bin/env python3
"""Corruption tests on disposable in-memory ROM copies only."""
import argparse,struct
from pathlib import Path
from audit_compiled_dialogue import Archive, audit, symbols_from_elf, ROM_BASE, require

def main():
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('--dump',type=Path,required=True);p.add_argument('--nm',default='arm-none-eabi-nm');a=p.parse_args()
    stats,rows,good=audit(a.root,a.dump,a.nm)
    syms=symbols_from_elf(a.root/'out/tbs-en/tbs-en.elf',a.nm)
    rom=good.rom;count=len(rows);alphabet=good.alphabet
    def copy_patch(offset,value,fmt='<I'):
        b=bytearray(rom);struct.pack_into(fmt,b,offset,value);return bytes(b)
    def reject(label,fn):
        try: fn()
        except ValueError as e:
            print(f'PASS {label}: {e}');return
        raise RuntimeError('Undetected corruption: '+label)
    reject('context base outside ROM',lambda:Archive(copy_patch(good.contexts,0x09000000),syms,count,alphabet))
    reject('context offset-table misalignment',lambda:Archive(copy_patch(good.contexts+4,good.model_end+ROM_BASE+1),syms,count,alphabet))
    reject('invalid model tree pointer',lambda:Archive(copy_patch(good.model_end,0xffff,'<H'),syms,count,alphabet))
    reject('bank directory pointer outside ROM',lambda:Archive(copy_patch(good.banks,0x09000000),syms,count,alphabet))
    reject('invalid bank length table',lambda:Archive(copy_patch(good.banks+4,good.ptr(good.banks)+ROM_BASE-1),syms,count,alphabet))
    reject('truncated bank directory',lambda:Archive(rom[:good.banks+8],syms,count,alphabet))
    reject('wrong compiled message count',lambda:Archive(rom,syms,count-1,alphabet))
    # Try one actual compressed data-bit flip per representative category.
    # All bits tested must be rejected as a decoding error OR a symbol mismatch.
    indexes=[1,50,1000,5000,10000,11737,11744,11751]
    for i in indexes:
        null,name,expected=rows[i];off,n=good.messages[i]
        require(not null and n>0,f'bad test fixture {i}')
        def check_flip():
            corrupted=copy_patch(off,rom[off]^1,'<B')
            arc=Archive(corrupted,syms,count,alphabet)
            require(arc.decode(i,len(expected),False)==expected,'decoded symbol mismatch')
        reject(f'compressed first-bit flip at {i} {name}',check_flip)
    # Verify the lone explicit null entry is rejected when interpreted as a normal message.
    null_id=next(i for i,v in rows.items() if v[0]);reject('null decoded as ordinary text',lambda:good.decode(null_id,0,False))
    # Existing nonempty entry must not be silently accepted as null.
    reject('ordinary text decoded as null',lambda:good.decode(11744,0,True))
    print('17/17 corruption/negative cases rejected; intact catalogue audit passed.')
if __name__=='__main__':main()
