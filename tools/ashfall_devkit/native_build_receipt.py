#!/usr/bin/env python3
"""Verify a local TBS English ROM against its ELF using the original packaging rule.
This proves artifact pairing, not provenance of a cold build or gameplay acceptance.
The caller records the actual build command, exit code and source before/after.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
from runner.save_patch import rom_build_stamp

ROOT = Path(__file__).resolve().parents[2]


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def identity(root):
    def git(*args):
        return subprocess.check_output(['git', *args], cwd=root, text=True).strip()
    if git('status', '--porcelain', '--untracked-files=normal'):
        raise ValueError('tracked or untracked source changes; require clean checkout')
    return {'commit': git('rev-parse', 'HEAD'), 'tree': git('rev-parse', 'HEAD^{tree}'),
            'games_tree': git('rev-parse', 'HEAD:games')}


def header_checks(rom, elf):
    if len(elf) < 52 or elf[:6] != b'\x7fELF\x01\x01' or int.from_bytes(elf[16:18], 'little') != 2 or int.from_bytes(elf[18:20], 'little') != 40:
        raise ValueError('expected executable ARM ELF32 little endian')
    if not 8 * 1024**2 <= len(rom) <= 32 * 1024**2 or rom[0xac:0xb0] != b'AGSE' or rom[0xb2] != 0x96:
        raise ValueError('expected TBS English cartridge header and valid size')
    if ((-sum(rom[0xa0:0xbd]) - 0x19) & 255) != rom[0xbd]:
        raise ValueError('invalid cartridge header checksum')


def verify(rom, elf, objcopy, header, nm, root=ROOT):
    paths = {k: Path(v).resolve(strict=True) for k, v in locals().copy().items()
             if k in ('rom', 'elf', 'objcopy', 'header', 'nm')}
    before = identity(root)
    hashes = {k: digest(v) for k,v in paths.items()}
    data = paths['rom'].read_bytes()
    header_checks(data, paths['elf'].read_bytes())
    with tempfile.TemporaryDirectory(prefix='ashfall-pair-') as tmp:
        out = Path(tmp)/'reconstructed.gba'
        subprocess.run([str(paths['objcopy']), '-O', 'binary', '--pad-to', '0x08800000', str(paths['elf']), str(out)], check=True, timeout=30)
        subprocess.run([str(paths['header']), str(out), '--silent'], check=True, timeout=30)
        if out.read_bytes() != data:
            raise ValueError('ROM does not equal packaged ELF bytes')
    symbols = subprocess.check_output([str(paths['nm']), str(paths['elf'])], text=True, timeout=30)
    stamp = [int(p[0],16) for line in symbols.splitlines() if len(p:=line.split()) == 3 and p[2]=='Resource_BuildStamp']
    if len(stamp) != 1:
        raise ValueError('expected unique linked Resource_BuildStamp')
    if identity(root) != before or any(digest(v) != hashes[k] for k,v in paths.items()):
        raise ValueError('source or artifact changed during verification')
    return {'schema':1,'status':'paired','scope':'ELF packaging equality only; not clean-build or native acceptance',
            'source':before,'sha256':hashes,'rom_bytes':len(data), 'stamp_address':hex(stamp[0]),
            'build_stamp':hex(rom_build_stamp(data,stamp[0]))}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('rom','elf','objcopy','header','nm','out'): p.add_argument('--'+key, required=True)
    a=p.parse_args(); out=Path(a.out)
    if out.exists(): p.error('receipt destination already exists')
    try:
        result=verify(a.rom,a.elf,a.objcopy,a.header,a.nm)
    except (ValueError,OSError,subprocess.SubprocessError) as e:
        result={'schema':1,'status':'failed','error':str(e)}
    out.write_text(json.dumps(result,indent=2)+'\n')
    return 0 if result['status']=='paired' else 1


if __name__=='__main__': raise SystemExit(main())
