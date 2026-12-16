#!/usr/bin/env python3
"""Read-only linked field graphics audit. Requires the recovered editor viewer,
Pillow, an exact matching ROM/ELF, and the native ags-graphics encoder. No game
writes. Checks source/resource/ROM agreement, not visual or gameplay approval.
Legacy high-index source pixels are reported, never changed or silently waived.
"""
import argparse, collections, concurrent.futures, hashlib, json, re, struct, subprocess, tempfile
from pathlib import Path
from PIL import Image
import viewer
import native_map_graphics

def sha(data): return hashlib.sha256(data).hexdigest()

def audit(root, rompath, elf, nm, jobs):
    root=Path(root).resolve(); rom=Path(rompath).read_bytes()
    p=viewer.Project(root)
    symbols={}; sizes={}
    for line in subprocess.check_output([nm,'-S',str(elf)],text=True).splitlines():
        m=re.fullmatch(r'([0-9a-fA-F]+)(?:\s+([0-9a-fA-F]+))?\s+\w\s+(\S+)',line)
        if m:
            symbols[m[3]]=int(m[1],16)
            if m[2]: sizes[m[3]]=int(m[2],16)
    errors=[]; row_checks=0; linked_refs=0
    if p.errors: errors.append({'source_parser':p.errors})
    local=native_map_graphics.scan(root)
    if not local['passed']: errors.append({'local_graphics':local})
    base=symbols['ResourceId_Map001']; directory=symbols['Resource_DirectoryTable']; start=symbols['gMaps']
    def read(addr,n):
        off=addr-0x08000000
        if off<0 or off+n>len(rom): raise ValueError(f'ROM address outside file: {addr:#x}+{n:#x}')
        return rom[off:off+n]
    if sizes.get('gMaps') != 12*len(p.rows): errors.append({'gMaps_size':sizes.get('gMaps'),'expected':12*len(p.rows)})
    for i,row in enumerate(p.rows):
        try:
            offsets=struct.unpack('<6H',read(start+12*i,12))
            actual=[struct.unpack('<I',read(directory+4*(base+x),4))[0] for x in offsets]
            expected=[symbols[label] for label in row]
            if actual!=expected: raise ValueError(f'linked pointers {actual} != source symbols {expected}')
            source_ids=[p.entries[base+x] for x in offsets]
            if source_ids!=row: raise ValueError('compiled resource IDs disagree with source rows')
            row_checks+=1; linked_refs+=6
        except Exception as e: errors.append({'map_row':i,'error':str(e)})
    labels=sorted(set(label for row in p.rows for label in row[1:]))
    asset_labels=collections.defaultdict(list)
    for label in labels:
        if label not in p.labels: errors.append({'unresolved_graphics_label':label})
        else: asset_labels[p.labels[label]].append(label)
    def inspect(pair):
        asset, names=pair; record={'asset':asset,'labels':names,'errors':[]}; bad=record['errors'].append
        kind='PALETTE' if asset.endswith('.gbapal.lz') else 'TILE'
        try:
            path=p.path(asset); src=p.path(p.source(asset,kind)); data=path.read_bytes()
            with Image.open(src) as im:
                im.load(); record['dimensions']=list(im.size); record['mode']=im.mode
                if im.mode!='P': raise ValueError('expected indexed PNG')
                lo,hi=im.getextrema(); record['max_index']=hi
                if kind=='PALETTE':
                    if im.size!=(16,14) or hi>=224: bad('palette geometry/index out of range')
                    pal=im.getpalette() or []
                    if list(im.getdata())!=list(range(224)): bad('palette preview index order differs from native PLTE order')
                    if len(pal)==768 and not any(pal[672:]): record['zero_padded_entries']=32
                    elif len(pal)!=672: bad(f'unexpected palette storage length {len(pal)}')
                    if any(x&7 for x in pal): bad('palette channel not exactly representable in RGB555')
                    if 'transparency' in im.info: bad('palette transparency requires review')
                else:
                    if im.width%8 or im.height%8 or im.width*im.height!=32768: bad('expected 512 complete 8x8 tiles')
                    if hi>15: record['high_index_pixels']=sum(x>15 for x in im.getdata())
                record['source_sha256']=sha(src.read_bytes())
            # Regenerate from PNG into a temporary directory, not the source tree.
            with tempfile.TemporaryDirectory() as td:
                output=Path(td)/path.name
                subprocess.run([str(root/'tools/out/ags-graphics'),str(src),str(output)],cwd=root,check=True,capture_output=True,timeout=40)
                regenerated=output.read_bytes()
            if data!=regenerated: bad('generated binary differs from freshly encoded PNG')
            record['encoded_bytes']=len(data); record['encoded_sha256']=sha(data)
            for label in names:
                if read(symbols[label],len(data))!=data: bad(f'ROM bytes differ for {label}')
            record['map_rows']=sorted(set(i for label in names for i in p.users[label]))
            if record.get('high_index_pixels') and '/src/map/' in asset: bad('local tileset has indices above 15')
        except Exception as e: bad(str(e))
        return record
    with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as pool:
        records=list(pool.map(inspect,sorted(asset_labels.items())))
    for r in records:
        if r['errors']: errors.append({'asset':r['asset'],'errors':r['errors']})
    return {'rom_sha256':sha(rom),'source_map_rows':len(p.rows),'linked_map_rows_passed':row_checks,'linked_resource_references_passed':linked_refs,'graphics_labels':len(labels),'unique_graphics_assets':len(records),'assets_passed':sum(not r['errors'] for r in records),'local_graphics':local,'legacy_high_index_assets':[r for r in records if r.get('high_index_pixels')],'assets':records,'errors':errors,'passed_except_review_findings':not errors,'scope':'field gMaps resource table, source PNG encoding and linked bytes; separate world map loader and visual/runtime acceptance not checked'}

if __name__=='__main__':
    a=argparse.ArgumentParser(); a.add_argument('root');a.add_argument('rom');a.add_argument('elf');a.add_argument('--nm',default='arm-none-eabi-nm');a.add_argument('--jobs',type=int,default=4);a.add_argument('--json',required=True);x=a.parse_args()
    r=audit(x.root,x.rom,x.elf,x.nm,x.jobs);Path(x.json).write_text(json.dumps(r,indent=2));print({k:r[k] for k in ('source_map_rows','linked_map_rows_passed','linked_resource_references_passed','graphics_labels','unique_graphics_assets','assets_passed','passed_except_review_findings')});print('review high-index assets:',len(r['legacy_high_index_assets']));print('errors:',len(r['errors']));print(json.dumps(r['errors'][:20],indent=2));raise SystemExit(0 if r['passed_except_review_findings'] else 1)
