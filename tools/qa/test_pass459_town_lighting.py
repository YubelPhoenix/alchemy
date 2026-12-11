"""Compiled local day/night policy and real map lighting evidence (not native playback)."""
import ctypes
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab
COLOR=ROOT/'games/tbs/src/game/ashfall_lighting.c'
HEADER=ROOT/'games/tbs/include'
PREVIEW_TOWNS=('Blackmere','Mournhollow','Veilrest','ForsakenParish')
POLICY=(HEADER/'ashfall_day_night.h').read_text()
TOWNS=('Blackmere',)+tuple(n for n in re.findall(r'&SceneId_(\w+)',POLICY.split('#define ASHFALL_OUTDOOR_TOWN')[1]) if n!='Blackmere')
OUTDOORS=tuple(re.findall(r'&SceneId_(\w+)',POLICY.split('#define ASHFALL_OUTDOOR_TOWN')[0]))
PROTECTED=('ObservatoryHall','LamakanDesertCave','SuhallaDesertCaves','MercuryLighthouseAerie','VenusLighthouseAerie')
SCENES=TOWNS+OUTDOORS+PROTECTED
MAPS=('map_editor_blackmere','map_editor_mournhollow','map_editor_veilrestexterior','map_editor_parishexterior')

def compile_policy(path):
    p=Path(path); source=COLOR.read_text(); start=source.index('static unsigned AshfallTown_Policy'); end=source.index('\nvoid AshfallTown_ApplyAmbient',start)
    code='''#include "ashfall_day_night.h"
typedef unsigned short u16; typedef short s16; typedef int s32;
#define COLOR_HALF 224
struct PaletteFade {u16 palette[448], current[1344], target[1344]; int duration;};
static struct PaletteFade work, *gPaletteFadeWork=&work;
static struct {s16 sceneId; unsigned ashfallDayClock;} gSaveBlock;
static unsigned count;
void PaletteFade_StartInterpolation(s32 n){count++;work.duration=n;}
'''
    code+='\n'.join('#define SceneId_'+s+' (*(char*)'+str(i+100)+')' for i,s in enumerate(SCENES))+'\n'
    code+=source[start:end]+'\nstatic char *scenes[]={'+','.join('&SceneId_'+s for s in SCENES)+'};'+'''

#define other (*(char*)999)
unsigned color(unsigned c,unsigned n,unsigned e){return AshfallTown_Color(c,n,e);}
unsigned outdoor(unsigned c,unsigned n){return AshfallOutdoor_Color(c,n);}
unsigned policy(int s){gSaveBlock.sceneId=(s16)(s32)(s<sizeof(scenes)/sizeof(*scenes)?scenes[s]:&other);return AshfallTown_Policy();}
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
unsigned live(unsigned c,unsigned grade,unsigned policy,unsigned index){work.palette[index]=c;return AshfallTown_PaletteEntry(&work,index,grade,policy);}
'''
    (p/'test.c').write_text(code)
    subprocess.run(['cc','-shared','-fPIC','-O2','-Wall','-Werror','-Wno-pointer-to-int-cast','-I',str(HEADER),str(p/'test.c'),'-o',str(p/'test.so')],check=True)
    lib=ctypes.CDLL(str(p/'test.so'))
    for name,n in [('color',3),('outdoor',2),('policy',1),('refresh',5),('target',1),('original',1),('live',4)]:
        f=getattr(lib,name);f.argtypes=[ctypes.c_uint]*n;f.restype=ctypes.c_uint
    return lib

def preview(lib,path):
    from PIL import Image,ImageDraw,ImageFont
    rows=[]
    for name,folder in zip(PREVIEW_TOWNS,MAPS):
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
    for i,label in enumerate(('DAY','SUNSET','NIGHT')): draw.text((8+i*(width+8),12),label,font=font,fill='white')
    y=44
    for name,ims in rows:
        draw.text((8,y),name,font=font,fill='white');y+=27
        for i,im in enumerate(ims):canvas.paste(im,(8+i*(width+8),y))
        y+=ims[0].height+9
    canvas.save(path)

def preview_outdoors(lib,path):
    """Render exact registered maps with the compiled palette transformation."""
    from PIL import Image,ImageDraw,ImageFont
    project=mapfab.project(); rows=[]
    for name,row,protected in [('Kolima Forest glade',0x2c,False),
                               ('Suhalla Desert',0x97,False),
                               ('Observatory summit',0x100,False),
                               ('Observatory hall (protected)',0xff,True)]:
        data=project.load(row); images=[]
        for level in (0,3,6):
            d=dict(data); pal=[]
            for r,g,b in data['palette']:
                c=lib.outdoor((r>>3)|((g>>3)<<5)|((b>>3)<<10),0 if protected else level)
                pal.append(((c&31)<<3,((c>>5)&31)<<3,((c>>10)&31)<<3))
            d['palette']=pal; im,missing,_=project.render_detailed(row,scene_data=d)
            if missing: raise ValueError((name,missing))
            im=im.convert('RGB'); im.thumbnail((330,330)); images.append(im)
        rows.append((name,images))
    w=330; height=50+sum(max(i.height for i in ims)+38 for _,ims in rows)
    out=Image.new('RGB',(3*w+32,height),(24,27,34)); draw=ImageDraw.Draw(out)
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
    small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
    for i,label in enumerate(('DAY','SUNSET','NIGHT')): draw.text((10+i*(w+8),12),label,font=font,fill='white')
    y=50
    for name,ims in rows:
        draw.text((10,y),name,font=small,fill='white'); y+=27
        for i,im in enumerate(ims):out.paste(im,(10+i*(w+8),y))
        y+=max(i.height for i in ims)+11
    out.save(path)

class TownLighting(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory();cls.lib=compile_policy(cls.tmp.name)
    @classmethod
    def tearDownClass(cls):cls.tmp.cleanup()
    def test_exact_scene_allowlist(self):
        self.assertEqual([self.lib.policy(i) for i in range(len(SCENES)+1)],[2]+[1]*(len(TOWNS)-1)+[3]*len(OUTDOORS)+[0]*(len(PROTECTED)+1))
    def test_all_day_colors_unchanged(self):
        for c in range(32768):self.assertEqual(self.lib.color(c,0,0),c);self.assertEqual(self.lib.color(c,0,1),c)
    def test_outdoor_palette_blue_readable_and_day_exact(self):
        for c in range(32768):
            self.assertEqual(self.lib.outdoor(c,0),c)
            self.assertLess(self.lib.outdoor(c,6),32768)
        sand=29|(25<<5)|(12<<10)
        night=self.lib.outdoor(sand,6)
        self.assertGreater((night>>10)&31, night&31)
        self.assertGreater((night>>5)&31,4)
        self.assertEqual(self.lib.outdoor(0,6),0)
    def test_sunset_amber_midpoint_and_refresh(self):
        sand=29|(25<<5)|(12<<10)
        dusk=self.lib.outdoor(sand,3)
        self.assertGreater(dusk&31,(dusk>>5)&31)
        self.assertGreater((dusk>>5)&31,(dusk>>10)&31)
        for scene in range(len(TOWNS)+len(OUTDOORS)):
            self.assertEqual(self.lib.refresh(scene,0,0,0,70200),1)
            self.assertEqual(self.lib.refresh(scene,0,0,128,75600),1)
            self.assertEqual(self.lib.refresh(scene,0,0,256,5400),1)
            self.assertEqual(self.lib.refresh(scene,0,0,128,10800),1)
        for c in range(32768):
            self.assertEqual(self.lib.outdoor(c,3),self.lib.color(c,3,0))
            self.assertLess(self.lib.outdoor(c,3),32768)
    def test_live_field_grades(self):
        for policy in (1,2,3):
            for i in (0,95):
                for c in (0,0x7fff,0x1234,0x3e0,0x1f,0x7c00,0x339d):
                    endpoint=lambda n: self.lib.outdoor(c,n) if policy==3 else self.lib.color(c,n,int(policy==2 and i==95))
                    vals=[self.lib.live(c,g,policy,i) for g in range(257)]
                    self.assertEqual([vals[g] for g in (0,128,256)],[endpoint(n) for n in (0,3,6)])
                    for a,b in zip(vals,vals[1:]):
                        self.assertLessEqual(max(abs(((a>>k)&31)-((b>>k)&31)) for k in (0,5,10)),1)
    def test_tint_monotone_channels(self):
        for c in range(32768):
            v=self.lib.color(c,6,0)
            for shift in (0,5,10):self.assertLessEqual((v>>shift)&31,(c>>shift)&31)
    def test_emissive_endpoints(self):
        c=24|(21<<5)|(12<<10)
        self.assertEqual(self.lib.color(c,6,1),31|(25<<5)|(11<<10))
        self.assertEqual(self.lib.color(c,0,1),c)
    def test_refresh_and_protected_targets(self):
        for scene in range(len(TOWNS)+len(OUTDOORS)):
            self.assertEqual(self.lib.refresh(scene,0,0,0,75600),1)
            self.assertEqual(self.lib.refresh(scene,1,0,0,75600),0)
            self.assertEqual(self.lib.target(3),0x2222)
            self.assertEqual(self.lib.refresh(scene,0,1,0,75600),0)
        for scene in range(len(TOWNS)+len(OUTDOORS),len(SCENES)+1):
            self.assertEqual(self.lib.refresh(scene,0,0,0,75600),0)
    def test_palette_preserves_original_and_obj_half(self):
        self.assertEqual(self.lib.refresh(0,0,0,0,75600),1)
        for i in range(448):self.assertEqual(self.lib.original(i),(i*73+123)&32767)
        for i in range(672,1344):self.assertEqual(self.lib.target(i),0x1234)
        c=self.lib.color(self.lib.original(95),6,1)
        self.assertEqual([self.lib.target(285+j) for j in range(3)],[c&0x7c00,(c&0x3e0)<<5,(c&31)<<10])
    def test_restoration(self):
        self.assertEqual(self.lib.refresh(0,0,0,256,10800),1)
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
    elif len(sys.argv)==3 and sys.argv[1]=='--outdoor-preview':
        with tempfile.TemporaryDirectory() as td:preview_outdoors(compile_policy(td),sys.argv[2])
    else:unittest.main()
