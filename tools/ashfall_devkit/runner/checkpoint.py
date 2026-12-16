"""Hash-bound mGBA checkpoints. This does not certify the provenance of a save."""
import hashlib
import json
import re
from pathlib import Path


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def capture_files(out, name, slot, save, report, conditions, observed):
    if not isinstance(name, str) or not re.fullmatch(r'[A-Za-z0-9_-]+', name):
        raise ValueError('invalid checkpoint name')
    target = Path(out) / (name + '.checkpoint')
    if not slot.is_file() or not slot.stat().st_size or not save.is_file():
        raise ValueError('emulator did not write checkpoint files')
    target.mkdir(exist_ok=False)
    files = {}
    for key, source, filename in [('state', slot, 'state.ss1'), ('save', save, 'cartridge.sav')]:
        dest = target / filename
        dest.write_bytes(source.read_bytes())
        files[key] = dict(file=filename, sha256=digest(dest))
    manifest = dict(version=1, rom_sha256=report['rom_sha256'], elf_sha256=report['elf_sha256'],
                    runner_sha256=report.get('runner_sha256'), scenario_sha256=report.get('scenario_sha256'),
                    source_evidence=report['evidence'], source_start=report['start'],
                    parent=report.get('checkpoint_parent'), conditions=conditions, observed=observed, files=files)
    p = target / 'manifest.json'
    p.write_text(json.dumps(manifest, indent=2))
    return p


def validate_files(path, rom_hash, elf_hash):
    path = Path(path).resolve()
    m = json.loads(path.read_text())
    if m.get('version') != 1 or m.get('rom_sha256') != rom_hash or m.get('elf_sha256') != elf_hash:
        raise ValueError('checkpoint ROM/ELF mismatch or unknown version')
    if 'scene' not in m.get('conditions', {}):
        raise ValueError('checkpoint lacks scene assertion')
    out = {'manifest': m}
    for key, filename in [('state', 'state.ss1'), ('save', 'cartridge.sav')]:
        entry = m['files'][key]
        if entry['file'] != filename:
            raise ValueError('invalid checkpoint file name')
        p = path.parent / filename
        if not p.is_file() or p.is_symlink() or digest(p) != entry['sha256']:
            raise ValueError(f'checkpoint {key} integrity mismatch')
        out[key + '_path'] = p
    return out
