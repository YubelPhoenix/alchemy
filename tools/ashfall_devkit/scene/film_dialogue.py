"""Render the Eventforge confrontation pages with the native dialogue font.

The full-screen sky shot owns BG0/2. BG1 uses only the measured free gap
between the 600-tile foreground picture and its map, plus screen block 23.
No alternate text catalogue: the checked English message IDs are authoritative.
"""
import argparse
import json
import re
import struct
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
TBS = ROOT / 'games/tbs'
PLAN = ROOT / 'tools/ashfall_devkit/scene/plans/another_vale_watch.json'
OUT = TBS / 'src/field/another_vale_watch_dialogue.inc'
TILE_START = (0x9600 - 0x8000) // 32
TILE_LIMIT = (0xa000 - 0x9600) // 32


def pages(plan_path=PLAN):
    text = (TBS / 'text/en.po').read_text()
    plan = json.loads(Path(plan_path).read_text())
    from eventforge import check
    problems = check(plan)
    if problems:
        raise ValueError(problems)
    for beat in plan['beats']:
        name = beat['field_message']
        match = re.search(r'^msgctxt "' + name + r'"\nmsgid "\d+"\nmsgstr ("[^\n]*")$', text, re.M)
        assert match, name
        message = json.loads(match[1])
        assert message.endswith('{end_wait}')
        lines = message.removesuffix('{end_wait}').split('\n')
        assert not any(line.startswith(('The Wise One:', 'Ash Jenna:')) for line in lines), name
        assert 1 <= len(lines) <= 3 and all(len(line) <= 27 for line in lines), name
        yield name, lines


def native_font():
    root = TBS / 'src/graphics/font'
    sheet = Image.open(root / 'text.png')
    rows = (root / 'text.tsv').read_text().splitlines()
    widths = {int(code, 16): int(width, 16) for code, width in
              (row.split('\t') for row in rows[3:])}
    assert sheet.size == (256, 224) and sheet.mode == 'P'
    return sheet, widths


def window_bounds(lines, widths):
    width = max(8, (max(sum(widths[ord(c)] for c in line) for line in lines)+16+7)//8)
    height = len(lines)*2+2
    return (30-width)//2, 19-height, width, height


def render(lines, font):
    sheet, widths = font
    px = [[0] * 256 for _ in range(256)]
    # Use the actual native Window_DrawFrame tile IDs and the same 8px
    # grid as the field engine. The sky occupies indices 240..247; map
    # the native palette to the eight remaining entries, preserving
    # white/black/gray trim and four teal grades.
    raw = (TBS / 'src/graphics/ui/window_tiles.4bpp').read_bytes()
    remap = {0:0, 1:9, 3:8, 4:12, 5:13, 6:13, 7:14,
             8:15, 9:15, 10:15, 11:10, 12:11}
    left, top, width, height = window_bounds(lines, widths)
    assert 0<=left and 0<=top and left+width<=30
    for ty in range(height):
        for tx in range(width):
            column = 0 if tx==0 else 2 if tx==width-1 else 1
            row = (0x10,0x11,0x12) if ty==0 else (0x13,0x14,0x15) if ty==height-1 else (0x16,0x20,0x17)
            offset=row[column]*32
            tile=[v for b in raw[offset:offset+32] for v in (b&15,b>>4)]
            for i,v in enumerate(tile):
                px[(top+ty)*8+i//8][(left+tx)*8+i%8]=remap[v]
    # All prefixes share the exact final window layout and tile map. Give
    # each changing cell its own slot; unchanged frame tiles are deduplicated.
    def tile_at(tx, ty):
        return bytes(px[ty*8+y][tx*8+x] | (px[ty*8+y][tx*8+x+1] << 4)
                     for y in range(8) for x in range(0,8,2))
    blank = [tile_at(tx,ty) for ty in range(32) for tx in range(32)]
    steps = []
    dynamic = set()
    def capture(points, code):
        changed = sorted({(y//8)*32+x//8 for x,y in points})
        dynamic.update(changed)
        steps.append((code, [(i, tile_at(i%32,i//32)) for i in changed]))
    for n,line in enumerate(lines):
        x=left*8+8
        y=top*8+8+n*16
        for c in line:
            index=ord(c)-32
            gx,gy=index%16*16,index//16*16
            mask=[(xx,yy) for yy in range(14) for xx in range(14) if sheet.getpixel((gx+xx,gy+yy))]
            for xx,yy in mask:
                px[y+yy+1][x+xx+1]=8
            for xx,yy in mask:
                px[y+yy][x+xx]=9
            capture([(x+xx+dx,y+yy+dy) for xx,yy in mask for dx,dy in ((0,0),(1,1))],ord(c) if c!=' ' else 0)
            x+=widths[ord(c)]
        assert x <= (left+width)*8-8, line
    # Show the advance marker only when the page is fully typed.
    bottom=(top+height)*8
    right=(left+width)*8
    marker=[]
    for yy,span in enumerate((5,3,1)):
        for xx in range(span):
            x,y=right-13+yy+xx,bottom-7+yy
            px[y][x]=9
            marker.append((x,y))
    capture(marker,0)
    tiles,lookup,indices=[],{},[]
    for i,tile in enumerate(blank):
        key=('dynamic',i) if i in dynamic else tile
        if key not in lookup:
            lookup[key]=len(tiles)
            tiles.append(tile)
        indices.append(lookup[key])
    assert len(tiles)<=TILE_LIMIT, len(tiles)
    patches,glyphs=[],[]
    for code,changes in steps:
        glyphs.append((len(patches),len(changes),code))
        patches.extend((indices[i],tile) for i,tile in changes)
    return b''.join(tiles),struct.pack('<1024H',*((TILE_START+i)|(15<<12) for i in indices)),patches,glyphs


def array(name, data):
    values = struct.unpack('<' + 'I' * (len(data) // 4), data)
    rows = [', '.join(f'0x{v:08x}' for v in values[i:i + 8]) for i in range(0, len(values), 8)]
    return f'static const u32 {name}[] = {{\n  ' + ',\n  '.join(rows) + '\n};\n'


def generate(plan_path=PLAN):
    font = native_font()
    result = ('/* Generated from the Eventforge watch plan and English catalogue. */\n'
              'struct WatchTilePatch { u32 slot; u32 words[8]; };\n'
              'struct WatchGlyph { u16 first; u8 count; u8 code; };\n')
    entries = []
    for i, (name, lines) in enumerate(pages(plan_path)):
        tiles, tilemap, patches, glyphs = render(lines, font)
        print(name, len(tiles)//32, 'tiles', len(glyphs), 'typing steps')
        result += array(f'sWatchTiles{i}', tiles) + array(f'sWatchMap{i}', tilemap)
        result += f'static const struct WatchTilePatch sWatchPatches{i}[] = {{\n'
        for slot,raw in patches:
            result += '  {'+str(slot)+', {'+', '.join(f'0x{x:08x}' for x in struct.unpack('<8I',raw))+'}},\n'
        result += '};\n'
        result += f'static const struct WatchGlyph sWatchGlyphs{i}[] = {{\n'
        result += ''.join(f'  {{{first}, {count}, {code}}},\n' for first,count,code in glyphs)+'};\n'
        # Wise One's reply stays distinct from the original young woman's voice.
        voice='SE_VOICE_OLD_MAN_1' if name=='MsgAnotherValeWatchReply' else 'SE_VOICE_YOUNG_WOMAN_1'
        left, top, width, height = window_bounds(lines, font[1])
        win_h = (left*8 << 8) | ((left+width)*8)
        win_v = (top*8 << 8) | ((top+height)*8)
        entries.append(f'  {{sWatchTiles{i}, sizeof(sWatchTiles{i}), sWatchMap{i}, sWatchPatches{i}, sWatchGlyphs{i}, {len(glyphs)}, {voice}, 0x{win_h:04x}, 0x{win_v:04x}}}')
    result += ('static const struct WatchPage {\n  const u32 *tiles;\n  u32 bytes;\n  const u32 *map;\n'
               '  const struct WatchTilePatch *patches;\n  const struct WatchGlyph *glyphs;\n  u16 count, voice, winH, winV;\n'
               '} sWatchPages[] = {\n' + ',\n'.join(entries) + '\n};\n')
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--plan',type=Path,default=PLAN)
    parser.add_argument('--out',type=Path,default=OUT)
    args = parser.parse_args(argv)
    result = generate(args.plan)
    if args.check:
        assert args.out.read_text() == result, 'stale watch dialogue'
    else:
        args.out.write_text(result)


if __name__=='__main__':
    main()
