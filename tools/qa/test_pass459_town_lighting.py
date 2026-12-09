"""Compiled local day/night policy and real map lighting evidence (not native playback)."""
import ctypes
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab
COLOR=ROOT/'games/tbs/src/overworld/overworld/color.c'
HEADER=ROOT/'games/tbs/include'
TOWNS=('Blackmere','Mournhollow','Veilrest','ForsakenParish')
MAPS=('map_editor_blackmere','map_editor_mournhollow','map_editor_veilrestexterior','map_editor_parishexterior')

def compile_policy(path):
    p=Path(path); source=COLOR.read_text(); start=source.index('static unsigned AshfallTown_Policy'); end=source.index('\n#endif',start)
    code='''#include "ashfall_day_night.h"
typedef unsigned short u16; typedef short s16; typedef int s32;
#define COLOR_HALF 224
struct PaletteFade {u16 palette[448], current[1344], target[1344]; int duration;};
static struct PaletteFade work, *gPaletteFadeWork=&work;
static struct {s16 sceneId; unsigned ashfallDayClock;} gSaveBlock;
static unsigned count;
void PaletteFade_StartInterpolation(s32 n){count++;work.duration=n;}
'''
    code+='\n'.join('#define SceneId_'+s+' (*(char*)'+str(i+100)+')' for i,s in enumerate(TOWNS))+'\n'
    code+=source[start:end]+'''
static char *scenes[]={ &SceneId_Blackmere,&SceneId_Mournhollow,&SceneId_Veilrest,&SceneId_ForsakenParish };

#define other (*(char*)999)
unsigned color(unsigned c,unsigned n,unsigned e){return AshfallTown_Color(c,n,e);}
unsigned policy(int s){gSaveBlock.sceneId=(s16)(s32)(s<4?scenes[s]:&other);return AshfallTown_Policy();}
unsigned refresh(int scene,int override,int busy,unsigned old,unsigned phase){
  unsigned i;count=0;work.duration=busy;policy(scene);
  for(i=0;i<448;i++)work.palette[i]=(i*73+123)&32767;
  for(i=0;i<1344;i++)work.target[i]=0x1234;
  AshfallTown_BuildAmbient(&work,work.target,old,AshfallTown_Policy());
  if(override)work.target[3]=0x2222;
  gSaveBlock.ashfallDayClock=ASHFALL_CLOCK_TAG|phase;
  AshfallTown_RefreshPalette(&old);
  return count;
}
unsigned target(unsigned i){return work.target[i];}
unsigned original(unsigned i){return work.palette[i];}
'''
    (p/'test.c').write_text(code)
    subprocess.run(['cc','-shared','-fPIC','-O2','-Wall','-Werror','-Wno-pointer-to-int-cast','-I',str(HEADER),str(p/'test.c'),'-o',str(p/'test.so')],check=True)
    lib=ctypes.CDLL(str(p/'test.so'))
    for name,n in [('color',3),('policy',1),('refresh',5),('target',1),('original',1)]:
        f=getattr(lib,name);f.argtypes=[ctypes.c_uint]*n;f.restype=ctypes.c_uint
    return lib

def preview(lib,path):
    from PIL import Image,ImageDraw,ImageFont
    rows=[]
    for name,folder in zip(TOWNS,MAPS):
        s=mapfab.Source.get(folder);imgs=[]
        for level in (0,3,6):
            d=dict(s.d); pal=[]
            for i,(r,g,b) in enumerate(d['palette']):
                c=lib.color((r>>3)|((g>>3)<<5)|((b>>3)<<10),level,int(name=='Blackmere' and i==95))
                pal.append(((c&31)<<3,((c>>5)&31)<<3,((c>>10)&31)<<3))
            d['palette']=pal;im,missing,_=mapfab.project().render_detailed(s.row,scene_data=d)
            if missing: raise ValueError(missing)
            imgs.append(im.convert('RGB'))
        rows.append((name,imgs))
    width=max(i.width for _,ims in rows for i in ims);height=sum(ims[0].height+36 for _,ims in rows)+44
    canvas=Image.new('RGB',(3*width+32,height),(23,27,34));draw=ImageDraw.Draw(canvas)
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',18)
    for i,label in enumerate(('DAY','TWILIGHT','NIGHT')): draw.text((8+i*(width+8),12),label,font=font,fill='white')
    y=44
    for name,ims in rows:
        draw.text((8,y),name,font=font,fill='white');y+=27
        for i,im in enumerate(ims):canvas.paste(im,(8+i*(width+8),y))
        y+=ims[0].height+9
    canvas.save(path)

class TownLighting(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory();cls.lib=compile_policy(cls.tmp.name)
    @classmethod
    def tearDownClass(cls):cls.tmp.cleanup()
    def test_exact_scene_allowlist(self):
        self.assertEqual([self.lib.policy(i) for i in range(5)],[2,1,1,1,0])
    def test_all_day_colors_unchanged(self):
        for c in range(32768):self.assertEqual(self.lib.color(c,0,0),c);self.assertEqual(self.lib.color(c,0,1),c)
    def test_tint_monotone_channels(self):
        for c in range(32768):
            v=self.lib.color(c,6,0)
            for shift in (0,5,10):self.assertLessEqual((v>>shift)&31,(c>>shift)&31)
    def test_emissive_endpoints(self):
        c=24|(21<<5)|(12<<10)
        self.assertEqual(self.lib.color(c,6,1),31|(25<<5)|(11<<10))
        self.assertEqual(self.lib.color(c,0,1),c)
    def test_refresh_and_protected_targets(self):
        for scene in range(4):
            self.assertEqual(self.lib.refresh(scene,0,0,0,63000),1)
            self.assertEqual(self.lib.refresh(scene,1,0,0,63000),0)
            self.assertEqual(self.lib.target(3),0x2222)
            self.assertEqual(self.lib.refresh(scene,0,1,0,63000),0)
        self.assertEqual(self.lib.refresh(4,0,0,0,63000),0)
    def test_palette_preserves_original_and_obj_half(self):
        self.assertEqual(self.lib.refresh(0,0,0,0,63000),1)
        for i in range(448):self.assertEqual(self.lib.original(i),(i*73+123)&32767)
        for i in range(672,1344):self.assertEqual(self.lib.target(i),0x1234)
        c=self.lib.color(self.lib.original(95),6,1)
        self.assertEqual([self.lib.target(285+j) for j in range(3)],[c&0x7c00,(c&0x3e0)<<5,(c&31)<<10])
    def test_restoration(self):
        self.assertEqual(self.lib.refresh(0,0,0,6,9000),1)
        for i in range(224):
            c=self.lib.original(i)
            self.assertEqual([self.lib.target(3*i+j) for j in range(3)],[c&0x7c00,(c&0x3e0)<<5,(c&31)<<10])
    def test_static_donor_scripts(self):
        for folder in MAPS:
            p=ROOT/'games/tbs/src/map'/folder
            self.assertEqual((p/'tileset_anims.tsv').read_text().strip(),'end')
            self.assertEqual((p/'blend.tsv').read_text().strip(),'end')
    def test_lamp_pixel_ownership(self):
        s=mapfab.Source.get(MAPS[0]);d=dict(s.d);d['palette']=[(0,0,0)]*224;d['palette'][95]=(255,255,255)
        im,missing,_=mapfab.project().render_detailed(s.row,scene_data=d);self.assertFalse(missing)
        points={(x,y) for y in range(im.height) for x in range(im.width) if im.getpixel((x,y))[:3]==(255,255,255)}
        expected={(x,y) for ox,oy in ((118,291),(198,99),(198,339),(278,83),(278,339),(326,243),(438,131)) for x in range(ox,ox+4) for y in range(oy,oy+4)}
        self.assertEqual(points,expected)

if __name__=='__main__':
    if len(sys.argv)==3 and sys.argv[1]=='--preview':
        with tempfile.TemporaryDirectory() as td:preview(compile_policy(td),sys.argv[2])
    else:unittest.main()
