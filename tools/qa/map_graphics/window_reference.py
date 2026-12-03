"""A conditional reference for Window_LoadGraphics, NOT a runtime VRAM snapshot.
Only initial character tiles 0..255 and BG bank 15 are modeled. Bank 14 and
all subsequent writes remain unknown. Map classifications remain independent.
"""
import re
from PIL import Image


def memory_region(tile):
    if 0 <= tile < 128: return 'initial-window-frame/font (0–127)'
    if 128 <= tile < 256: return 'initial-window/text-allocation (128–255)'
    if 256 <= tile < 320: return 'BG0 screen block 4 / other UI memory (256–319)'
    if 320 <= tile < 512: return f'field screen block {tile//64} ({tile//64*64}–{tile//64*64+63})'
    return 'outside loaded map character memory'


def load(project):
    # Import late to avoid a module import cycle.
    from viewer import SRC, english, require, pixels
    ui=SRC+'/graphics/ui/ui.s'; syspal=SRC+'/system/syspal.s'
    runtime=SRC+'/runtime/runtime/text.c'; window=SRC+'/../include/unit/window/window.h'
    reg=SRC+'/../include/game/ed_asm.h'
    ed=project.read(reg)
    require(re.search(r'\.ifdef TBS_EDITION_EN\s+\.ifdef EDITION_SELECTED.*?\.set EDITION_INTERNATIONAL, 1\s+\.endif',ed,re.S),'English edition selector changed')
    asm=english(project.read(ui).split('Text_SmallFont:',1)[0])
    m=re.search(r'^Window_Tiles:\s*\n\s*\.incbin\s+"([^"]+\.4bpp)"',asm,re.M)
    require(m,'Window_Tiles assembly reference unavailable')
    tile_path=m[1].removesuffix('.4bpp')+'.png'
    m=re.search(r'gWindow_Palette:\s*\n\s*\.incbin\s+"([^"]+\.gbapal)"',project.read(syspal))
    require(m,'Window palette assembly reference unavailable'); pal_path=m[1].removesuffix('.gbapal')+'.png'
    header=project.read(window)
    require(re.search(r'^#define WINDOW_PALETTE 15\s*$',header,re.M),'Window palette bank changed')
    # Parse the actual writes; reject changed/extra operations rather than assuming.
    m=re.search(r'void Window_LoadGraphics\(void\)\s*\{(.*?)\n\}',project.read(runtime),re.S)
    require(m,'Window_LoadGraphics unavailable')
    code=re.sub(r'//[^\n]*|/\*.*?\*/','',m[1],flags=re.S)
    statements=[' '.join(s.split()) for s in code.split(';') if s.strip()]
    require(len(statements)==11,'Window_LoadGraphics statement count changed')
    require(re.fullmatch(r'Dma_Set\(Resource_GetTableEntry\(\(s32\)&ResourceId_WindowTiles\), BG_CHAR_BLOCK\(0\), DMA_COPY_WORDS\(0x800\), REG_DMA3\)',statements[0]),'Window tiles transfer changed')
    require(re.fullmatch(r'Dma_Set\(gWindow_Palette, \(void \*\)&BG_PLTT_COLOR\(WINDOW_PALETTE, 0\), DMA_ENABLE << 16 \| 0x10, REG_DMA3\)',statements[1]),'Window palette transfer changed')
    require(statements[2]=='Io_Write16(0, &PLTT_BACKDROP)','Window backdrop setup changed')
    require(statements[-1]=='Dma_Set(gBasicSpritePalettes, (void *)OBJ_PLTT, DMA_ENABLE << 16 | 0xe0, REG_DMA3)','Window sprite palette transfer changed')
    with Image.open(project.path(tile_path)) as im:
        require(im.mode=='P' and im.width%8==0 and im.height%8==0 and im.width*im.height==16384,'Expected 256 indexed window tiles')
        width=im.width; data=[c&15 for c in pixels(im)]
    with Image.open(project.path(pal_path)) as im:
        require(im.size==(16,1),'Expected 16-color window palette')
        palette=pixels(im.convert('RGB'))
        require(all(c%8==0 for rgb in palette for c in rgb),'Window palette not RGB555-compatible')
    writes={}
    for s in statements[3:-1]:
        m=re.fullmatch(r'Io_Write16\(RGB\((\d+), (\d+), (\d+)\), &BG_PLTT_COLOR\(WINDOW_PALETTE, (\d+)\)\)',s)
        require(m,'Unrecognized window palette write')
        r,g,b,i=map(int,m.groups());require(0<=i<16 and i not in writes and max(r,g,b)<=31,'Invalid window palette write');writes[i]=(r*8,g*8,b*8);palette[i]=writes[i]
    require(set(writes)==set(range(4,11)),'Window gradient write set changed')
    return dict(width=width,indices=data,palette=palette,metadata=dict(tileSource=tile_path,paletteSource=pal_path,engineSource=runtime,tileRange=[0,255],paletteBank=15,gradientWrites=writes,assumption='Window_LoadGraphics initial values only; not a field-scene snapshot. Text, menus, transitions and other runtime writes may change them. Bank 14 and tiles 256+ remain unknown.'))


def tile_indices(reference,absolute,entry):
    if not 0<=absolute<256:return None
    w=reference['width']; cols=w//8; x0=absolute%cols*8; y0=absolute//cols*8; a=reference['indices']
    return [a[(y0+(7-y if entry&2048 else y))*w+x0+(7-x if entry&1024 else x)] for y in range(8) for x in range(8)]


def preview_tile(reference,absolute,entry,map_palette,map_indices):
    """Return conditional RGBA tile, or None if required bytes are not initialized.
    Known transparent indices need no palette. Map indices supplied by caller
    include animation overrides; the source reference never modifies them.
    """
    idx=tile_indices(reference,absolute,entry) if absolute<512 else map_indices
    if idx is None:return None
    bank=entry>>12
    if not any(idx):return Image.new('RGBA',(8,8))
    if bank==14:return None
    palette=reference['palette'] if bank==15 else map_palette[bank*16:bank*16+16]
    im=Image.new('RGBA',(8,8));im.putdata([(*palette[c],255) if c else (0,0,0,0) for c in idx]);return im
