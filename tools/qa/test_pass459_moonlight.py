"""Host/source tests for the opt-in Garoh pond and nighttime rendering port."""
import ctypes
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from PIL import Image

ROOT=Path(__file__).resolve().parents[2]
FORGE=ROOT/'tools/ashfall_devkit/map_factory'
COMMON=ROOT/'games/tbs/src/scene/common'
sys.path.insert(0,str(FORGE))
import tla_moonlight as moon
import viewer


class Moonlight(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        cls.out=Path(cls.tmp.name)
        cls.d=moon.load()
        cls.data=moon.harvest(cls.d,cls.out)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_exact_source_art_after_repacking(self):
        palette=list(Image.open(self.out/'palette.png').convert('RGB').getdata())
        art=[]
        for sheet in ('a','b','c'):
            with Image.open(self.out/f'tiles_{sheet}.png') as im:
                art.append((im.width,[i&15 for i in im.getdata()]))
        original=moon.night_palette(self.d['palette'])
        initial=moon.first_frames(self.d)
        x,y,w,h=moon.POND
        def pixels(pal,art,base,word,overrides=None):
            v=viewer.tile_pixels(art,base*512+(word&1023),word,overrides)
            return [pal[(word>>12)*16+i] if i else None for i in v]
        for li,layer in enumerate(self.data['metatile_words']):
            for yy in range(h):
                for xx in range(w):
                    for src,dst in zip(moon.metatile(self.d,li,x+xx,y+yy),layer[yy][xx]):
                        self.assertEqual(pixels(original,self.d['art'],self.d['header'][7+li],src,initial),
                                         pixels(palette,art,1,dst), (li,xx,yy,src,dst))

    def test_budget_and_three_layers(self):
        report=self.data['report']
        self.assertEqual(self.data['layers'],['BG3','BG2','BG1'])
        self.assertLessEqual(report['tiles'],1024)
        self.assertLessEqual(report['palette_rows'],14)
        self.assertLessEqual(report['animation_frames_in_sheet_d'],512)
        self.assertEqual(report['colour_merge_steps'],0)
        self.assertEqual(report['unresolved_tile_words'],0)
        self.assertGreater(report['animated_tiles'],0)
        self.assertEqual(len(self.data['metatile_words']),3)

    def test_animation_references(self):
        text=(self.out/'tileset_anims.tsv').read_text()
        frames=[]
        for line in text.splitlines():
            p=line.split('\t')
            if p[0]=='frame':
                a,n,b,wait=map(lambda x:int(x,0),p[1:]);self.assertEqual(n,1)
                self.assertTrue(a==b==0 or 1536<=a<2048)
                self.assertLess(b,self.data['report']['tiles'])
                frames.append(b)
        self.assertEqual(len(set(frames)-{0}),self.data['report']['animated_tiles'])

    def test_night_highlights(self):
        p=moon.night_palette(self.d['palette'])
        self.assertEqual(p[97:106],[tuple(i*8 for i in row) for row in moon.MOON])
        self.assertEqual(p[97],(248,248,248))
        self.assertTrue(all(c%8==0 and 0<=c<=248 for row in p for c in row))
        self.assertEqual(moon.native_sin(0),0)
        self.assertEqual(moon.native_sin(16384),65536)
        self.assertEqual(moon.native_sin(49152),-65536)

    def test_ripple_changes_only_bg2(self):
        layers=moon.render_layers(self.d,True)
        self.assertNotEqual(moon.frame(layers,0).tobytes(),moon.frame(layers,8).tobytes())
        moon_only=layers[1].getbbox()
        a=moon.frame(layers,0); b=moon.frame(layers,8)
        for p,q in [((0,0),(0,0)),((0,159),(0,159)),((239,0),(239,0))]:
            self.assertEqual(a.getpixel(p),b.getpixel(q))
        self.assertIsNotNone(moon_only)
        self.assertEqual(moon.offsets(64,0),moon.offsets(64,64))

    def test_c_formula_against_native_lut(self):
        if not shutil.which('cc'): self.skipTest('host C compiler unavailable')
        table=','.join(map(str,moon.sine_table()))
        code=f'''#include "moonlight_math.h"
static unsigned short lut[256]={{{table}}};
static int sine(int angle) {{
 unsigned n=((unsigned)(angle+32)&65535)>>6, q=n>>8, i=n&255;
 int v=i?lut[(q&1)?256-i:i]:(q&1?65536:0);
 return q>=2?-v:v;
}}
void build(unsigned short *dst,int x,int y,unsigned t) {{Moonlight_BuildOffsets(dst,x,y,t,sine);}}
unsigned short tint(unsigned short c) {{return Moonlight_BlueRgb555(c);}}
'''
        src=self.out/'host.c';src.write_text(code)
        lib=self.out/'host.so'
        subprocess.run(['cc','-shared','-fPIC','-O2','-I',str(COMMON),str(src),'-o',str(lib)],check=True)
        dll=ctypes.CDLL(str(lib))
        dll.build.argtypes=[ctypes.POINTER(ctypes.c_ushort),ctypes.c_int,ctypes.c_int,ctypes.c_uint]
        dll.tint.argtypes=[ctypes.c_ushort];dll.tint.restype=ctypes.c_ushort
        for x in (0,160,511):
            for y in (-40,0,64,256):
                for tick in (0,8,31,63,255,256):
                    arr=(ctypes.c_ushort*161)();dll.build(arr,x,y,tick)
                    expected=[(x+d)&65535 for d in moon.offsets(y,tick)]
                    self.assertEqual(list(arr)[:160],expected)
                    self.assertEqual(arr[160],arr[159])
                    self.assertTrue(all(-2<=v<=1 for v in moon.offsets(y,tick)))
        for c in range(32768):
            lum=(2*(c&31)+4*((c>>5)&31)+((c>>10)&31))*1024//96
            r,g,b=(min(31,lum*t//1024) for t in (5,6,12))
            self.assertEqual(dll.tint(c),r|g<<5|b<<10)

    def test_scene_guard(self):
        s=(COMMON/'moonlight.h').read_text()
        self.assertIn('gFieldWork->revealActive',s)
        self.assertIn('gSaveBlock.sceneId == sMoonlightScene',s)
        self.assertIn('Task_Remove(Moonlight_BuildPage);',s)
        self.assertIn('Task_Remove(Moonlight_ArmDma);',s)
        self.assertIn('REG_DMA0DAD = (u32)&REG_BG2HOFS;',s)
        self.assertIn('PALETTES_BG',s)
        self.assertNotIn('PALETTES_ALL',s)

if __name__=='__main__': unittest.main()
