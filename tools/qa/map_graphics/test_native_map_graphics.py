from pathlib import Path
from PIL import Image
import native_map_graphics as g

def fixture(d):
    for name in g.NAMES:
        im=Image.new('P',(16,14) if name=='palette.png' else (256,128))
        im.putpalette([0]*768)
        if name=='palette.png': im.putdata(list(range(224)))
        im.save(d/name)
    (d/'map.txt').write_text('grid:128x128\tat:0,0\tfill:0:ff:0\n')
    (d/'metatiles.tsv').write_text('top_left:u16\ttop_right:u16\tbottom_left:u16\tbottom_right:u16\n0\t0\t0\t0\n')

def test_valid(tmp_path):
    fixture(tmp_path); assert not g.check_map(tmp_path)
def test_missing_sheet(tmp_path):
    fixture(tmp_path); (tmp_path/'tiles_a.png').unlink(); assert any('tiles_a.png' in e for e in g.check_map(tmp_path))
def test_wrong_mode(tmp_path):
    fixture(tmp_path); Image.new('RGB',(256,128)).save(tmp_path/'tiles_a.png'); assert any('indexed' in e for e in g.check_map(tmp_path))
def test_bad_pixel_index(tmp_path):
    fixture(tmp_path); p=tmp_path/'tiles_a.png'; im=Image.open(p); im.putpixel((0,0),16); im.save(p); assert any('4bpp' in e for e in g.check_map(tmp_path))
def test_bad_palette_bank(tmp_path):
    fixture(tmp_path); p=tmp_path/'metatiles.tsv'; p.write_text(p.read_text().replace('0\t0\t0\t0','0xe000\t0\t0\t0')); assert any('bank 14/15' in e for e in g.check_map(tmp_path))
def test_unused_palette_bank_allowed(tmp_path):
    fixture(tmp_path); p=tmp_path/'metatiles.tsv'; p.write_text(p.read_text()+'0xe000\t0\t0\t0\n'); assert not g.check_map(tmp_path)
def test_missing_metatile(tmp_path):
    fixture(tmp_path); (tmp_path/'map.txt').write_text('grid:128x128\tat:0,0\tfill:1:ff:0\n'); assert any('missing metatile' in e for e in g.check_map(tmp_path))
def test_empty_tree_fails(tmp_path):
    assert not g.scan(tmp_path)['passed']

def test_all_local_graphics_deleted_still_detected(tmp_path):
    d=tmp_path/'map_local'; d.mkdir()
    (d/'map.s').write_text('.incbin "games/tbs/src/map/map_local/palette.gbapal.lz"\n')
    result=g.scan(tmp_path)
    assert result['checked']==1 and not result['passed']

def test_shared_only_not_misclassified(tmp_path):
    d=tmp_path/'map_local'; d.mkdir()
    (d/'map.s').write_text('.incbin "games/tbs/src/graphics/tileset/set_00/palette.gbapal.lz"\n')
    assert not g.owns_local_graphics(d)


def test_palette_preview_order_mismatch(tmp_path):
    fixture(tmp_path); p=tmp_path/'palette.png'; im=Image.open(p); im.putpixel((1,0),0); im.save(p)
    assert any('native index order' in e for e in g.check_map(tmp_path))

def test_zero_padded_256_palette_allowed(tmp_path):
    fixture(tmp_path); assert not g.check_map(tmp_path)

def test_nonzero_reserved_palette_storage_rejected(tmp_path):
    fixture(tmp_path); p=tmp_path/'palette.png'; im=Image.open(p); pal=im.getpalette(); pal[672]=8; im.putpalette(pal); im.save(p)
    assert any('unloaded banks' in e for e in g.check_map(tmp_path))

def test_invalid_rgb555_palette_rejected(tmp_path):
    fixture(tmp_path); p=tmp_path/'palette.png'; im=Image.open(p); pal=im.getpalette(); pal[0]=1; im.putpalette(pal); im.save(p)
    assert any('RGB555' in e for e in g.check_map(tmp_path))

def test_transparent_palette_rejected(tmp_path):
    fixture(tmp_path); p=tmp_path/'palette.png'; im=Image.open(p); im.save(p,transparency=0)
    assert any('transparent palette' in e for e in g.check_map(tmp_path))


def test_hybrid_map_owns_only_one_sheet(tmp_path):
    fixture(tmp_path)
    for name in g.NAMES:
        if name != 'tiles_c.png': (tmp_path/name).unlink()
    (tmp_path/'map.s').write_text('.incbin "games/tbs/src/map/'+tmp_path.name+'/tiles_c.4bpp.mtf"\n')
    assert g.required_names(tmp_path)==('tiles_c.png',)
    assert not g.check_map(tmp_path)
    (tmp_path/'tiles_c.png').unlink()
    assert g.owns_local_graphics(tmp_path)
    assert any('tiles_c.png' in x for x in g.check_map(tmp_path))


def test_shared_incbin_is_not_local(tmp_path):
    fixture(tmp_path)
    for name in g.NAMES:
        if name != 'palette.png': (tmp_path/name).unlink()
    (tmp_path/'map.s').write_text('.incbin "palette.gbapal.lz"\n.incbin "games/tbs/src/map/map_other/tiles_c.4bpp.mtf"\n')
    assert g.required_names(tmp_path)==('palette.png',)
    assert not g.check_map(tmp_path)

def _partial(tmp_path, keep):
    d=tmp_path/'map_part'; d.mkdir(); fixture(d)
    for n in g.NAMES:
        if n not in keep: (d/n).unlink()
    (d/'map.s').write_text('.incbin "games/tbs/src/map/map_part/tiles_c.4bpp.mtf"\n'
                           '.incbin "games/tbs/src/graphics/tileset/set_58/tiles_a.4bpp.mtf"\n')
    return d

def test_partial_embed_needs_only_its_own_sheet(tmp_path):
    # Pass 355 Ossuary Vault: its own tiles_c, palette and sheets A/B/D borrowed through gMaps.
    assert not g.check_map(_partial(tmp_path, {'tiles_c.png'}))

def test_partial_embed_missing_its_png_still_fails(tmp_path):
    assert any('tiles_c.png' in e for e in g.check_map(_partial(tmp_path, set())))
