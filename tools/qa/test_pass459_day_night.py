"""Day/night clock, real backdrop palette and source integration contracts."""
import ctypes
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]
FORGE=ROOT/'tools/ashfall_devkit/battleforge'
sys.path.insert(0,str(FORGE))
import night_backdrops as art
HEADER=ROOT/'games/tbs/include/ashfall_day_night.h'
BATTLE=ROOT/'games/tbs/src/battle/battle/background.c'
LIGHTING=ROOT/'games/tbs/src/game/ashfall_lighting.c'
FIELD=ROOT/'games/tbs/src/overworld/overworld/scene_manager.c'
TAG=0xad4c0000

class DayNight(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        p=Path(cls.tmp.name)
        # Compile and call the actual clock and RGB555 mixer, not a Python copy.
        (p/'check.c').write_text('#include "ashfall_day_night.h"\n'
          'unsigned phase(unsigned a){return AshfallClock_Phase(a);}\n'
          'unsigned advance(unsigned a){return AshfallClock_Advance(a);}\n'
          'unsigned darkness(unsigned a){return AshfallClock_Darkness(a);}\n'
          'unsigned moonlight(int x,int z){return AshfallMoonlight_Darkness(x,z);}\n'
          'unsigned color(unsigned a,unsigned b,unsigned n){return AshfallClock_PaletteColor(a,b,n);}\n'
          'unsigned sunset(unsigned a,unsigned b,unsigned c,unsigned n){return AshfallClock_SunsetColor(a,b,c,n);}\n'
          'unsigned grade(unsigned a){return AshfallBattle_Grade(a);}\n'
          'unsigned mix(unsigned a,unsigned b,unsigned n){return AshfallBattle_Mix(a,b,n);}\n')
        subprocess.run(['cc','-std=c89','-Wall','-Werror','-shared','-fPIC','-O2','-I',str(HEADER.parent),str(p/'check.c'),'-o',str(p/'check.so')],check=True)
        cls.lib=ctypes.CDLL(str(p/'check.so'))
        for name,n in [('phase',1),('advance',1),('darkness',1),('color',3),('sunset',4),('grade',1),('mix',3)]:
            f=getattr(cls.lib,name); f.argtypes=[ctypes.c_uint]*n; f.restype=ctypes.c_uint
    @classmethod
    def tearDownClass(cls): cls.tmp.cleanup()
    def test_legacy_and_invalid_save_words(self):
        for x in [0,0xffffffff,0xdeadbeef,TAG|108000,TAG|131071]:
            self.assertEqual(self.lib.phase(x),10800)
            self.assertEqual(self.lib.darkness(x),0)
            self.assertEqual(self.lib.advance(x),TAG|10801)
    def test_moonlit_valley_bounded_darkness(self):
        f=self.lib.moonlight; f.argtypes=[ctypes.c_int,ctypes.c_int]; f.restype=ctypes.c_uint
        self.assertEqual(f(6208,1392),9)
        self.assertEqual(f(6192,1432),9)
        for dx,dz in ((1,0),(-1,0),(0,1),(0,-1),(1,1)):
            vals=[f(6208+dx*n,1392+dz*n) for n in range(300)]
            self.assertEqual(vals,sorted(vals,reverse=True))
            self.assertEqual(vals[-1],0)
            self.assertLessEqual(max(abs(a-b) for a,b in zip(vals,vals[1:])),1)
    def test_complete_cycle(self):
        x=TAG
        for i in range(108000):
            self.assertEqual(self.lib.phase(x),i)
            x=self.lib.advance(x)
        self.assertEqual(x,TAG)
    def test_day_night_boundaries(self):
        for p,d in [(0,6),(10799,1),(10800,0),(64799,0),(64800,0),(66600,1),(75599,5),(75600,6),(107999,6)]:
            self.assertEqual(self.lib.darkness(TAG|p),d)
    def test_gradual_fades(self):
        dusk=[self.lib.darkness(TAG|p) for p in range(64800,75601)]
        dawn=[self.lib.darkness(TAG|p) for p in range(10801)]
        self.assertEqual(sorted(set(dusk)),list(range(7)))
        self.assertEqual(dusk,sorted(dusk)); self.assertEqual(dawn,sorted(dawn,reverse=True))
        self.assertLessEqual(max(abs(a-b) for a,b in zip(dusk,dusk[1:])),1)
    def test_rgb555_endpoints_and_midpoints(self):
        for n in range(7):
            self.assertEqual(self.lib.color(0x001f,0x7c00,n),(round(31*(6-n)/6)) | (round(31*n/6)<<10) if n!=3 else (16|(16<<10)))
        for c in range(0x8000):
            self.assertEqual(self.lib.color(c,0,0),c)
            self.assertEqual(self.lib.color(0,c,6),c)
    def test_sunset_path_exact_endpoints(self):
        day,sunset,night=0x7fff,0x293f,0x4408
        for i in range(7):
            expected=self.lib.color(day,sunset,i*2) if i<=3 else self.lib.color(sunset,night,(i-3)*2)
            self.assertEqual(self.lib.sunset(day,sunset,night,i),expected)
        self.assertEqual(self.lib.sunset(day,sunset,night,3),sunset)
    def test_live_grade_clock_and_rgb555(self):
        dusk=[self.lib.grade(TAG|p) for p in range(64800,75601)]
        self.assertEqual(sorted(set(dusk)),list(range(257)))
        self.assertEqual(dusk,sorted(dusk))
        self.assertEqual(self.lib.grade(TAG|70200),128)
        self.assertEqual(self.lib.grade(TAG|75600),256)
        dawn=[self.lib.grade(TAG|p) for p in range(10801)]
        self.assertEqual(dawn,sorted(dawn,reverse=True))
        self.assertEqual((self.lib.grade(TAG|107999),dawn[0],dawn[5400],dawn[-1]),(256,256,128,0))
        self.assertLessEqual(max(abs(a-b) for a,b in zip(dawn,dawn[1:])),1)
        for p in range(0x8000):
            self.assertEqual(self.lib.mix(p,0,0),p)
            self.assertEqual(self.lib.mix(0,p,256),p)
    def test_live_palette_ownership(self):
        p=Path(self.tmp.name)
        src=LIGHTING.read_text()
        fn=src[src.index('static unsigned AshfallBattle_GrasslandColor'):src.index('/* Appended to the battle-local EWRAM allocation')]
        (p/'live.c').write_text('typedef unsigned short u16;\n#include "ashfall_day_night.h"\n#include "night_backdrop_palettes.inc"\n'+fn+'\nunsigned commit(const u16 *expected, const u16 *pending, u16 *source, u16 *visible) {return AshfallBattle_CommitPrepared(expected, pending, source, visible); }\nvoid batch(const u16 *day, u16 *dst, unsigned grade, unsigned start, unsigned end) {AshfallBattle_GrasslandBatch(day,dst,grade,start,end); }\n')
        subprocess.run(['cc','-shared','-fPIC','-O2','-I',str(HEADER.parent),'-I',str(BATTLE.parent),str(p/'live.c'),'-o',str(p/'live.so')],check=True)
        lib=ctypes.CDLL(str(p/'live.so'));arr=ctypes.c_ushort*128
        ptr=ctypes.POINTER(ctypes.c_ushort)
        lib.AshfallBattle_GrasslandPalette.argtypes=[ptr,ptr,ctypes.c_uint]
        lib.commit.argtypes=[ptr,ptr,ptr,ptr]
        lib.batch.argtypes=[ptr,ptr,ctypes.c_uint,ctypes.c_uint,ctypes.c_uint]
        day=arr(*([0x7fff]*128)); source=arr(); visible=arr(); expected=arr(); pending=arr()
        lib.AshfallBattle_GrasslandPalette(day,source,128)
        self.assertEqual(list(source),art.sunset_palette_for('grassland'))
        visible[:]=source[:]
        expected[:]=source[:]
        lib.AshfallBattle_GrasslandPalette(day,pending,129)
        self.assertEqual(lib.commit(expected,pending,source,visible),0)
        self.assertEqual(list(source),list(pending))
        self.assertEqual(list(source),list(visible))
        # Check the compiled mixer across every grade and actual source art.
        im=Image.open(art.ART/'grassland.png'); rgb=im.getpalette()
        original=arr(*[sum((rgb[3*j+k]//8)<<(5*k) for k in range(3)) for j in range(128)])
        samples=[]
        for grade in range(257):
            lib.AshfallBattle_GrasslandPalette(original,source,grade)
            for start in range(0,128,32):
                lib.batch(original,pending,grade,start,start+32)
            self.assertEqual(list(source),list(pending))
            samples.append(list(source))
        self.assertEqual(samples[0],list(original))
        self.assertEqual(samples[128],art.sunset_palette_for('grassland'))
        self.assertEqual(samples[256],art.palette_for('grassland'))
        for a,b in zip(samples,samples[1:]):
            self.assertLessEqual(max(abs(((x>>k)&31)-((y>>k)&31))
                for x,y in zip(a,b) for k in (0,5,10)),1)
        for grade in range(161):
            for i,base in [(60,96),(127,96),(126,96),(99,95),(91,97),(92,94)]:
                self.assertEqual(samples[grade][i],samples[grade][base])
        lib.AshfallBattle_GrasslandPalette(day,source,129)
        visible[:]=source[:]
        # A spell may edit hardware or both source and hardware. Neither is ours.
        expected[:]=source[:]
        lib.AshfallBattle_GrasslandPalette(day,pending,130)
        visible[5]^=1;old=list(source);old_visible=list(visible)
        self.assertEqual(lib.commit(expected,pending,source,visible),2)
        self.assertEqual(list(source),old);self.assertEqual(list(visible),old_visible)
        source[5]=visible[5];old=list(source)
        self.assertEqual(lib.commit(expected,pending,source,visible),1)
        self.assertEqual(list(source),old)
        source[:]=expected[:]; visible[:]=expected[:]
        self.assertEqual(lib.commit(expected,pending,source,visible),0)
        self.assertEqual(list(source),list(pending))
        self.assertEqual(list(visible),list(pending))
        lib.AshfallBattle_GrasslandPalette(day,source,256)
        self.assertEqual(list(source),art.palette_for('grassland'))
    def test_sunset_art_palette_and_geometry(self):
        for name in art.BIOMES:
            with Image.open(art.ART/(name+'.png')) as im:
                dusk=art.sunset_image(name)
                self.assertEqual(dusk.tobytes(),im.tobytes())
                self.assertEqual(dusk.size,im.size)
                p=art.sunset_palette_for(name)
                self.assertEqual(len(p),128)
                self.assertTrue(all(0<=c<32768 for c in p))
                self.assertNotEqual(p,art.palette_for(name))
    def test_generated_palettes_reproducible(self):
        self.assertEqual(art.TABLE.read_text(),art.table_text())
    def test_native_dimensions_palette_indices_and_geometry(self):
        for name in art.BIOMES:
            with Image.open(art.ART/(name+'.png')) as im:
                night=art.night_image(name)
                self.assertEqual(night.size,(256,120)); self.assertEqual(night.tobytes(),im.tobytes())
                p=art.palette_for(name);self.assertEqual(len(p),128)
                self.assertTrue(all(0<=c<32768 for c in p))
                self.assertNotEqual(night.getpalette(),im.getpalette())
    def test_default_enabled_and_pause_scope(self):
        self.assertIn('#define ASHFALL_DAY_NIGHT 1',HEADER.read_text())
        s=FIELD.read_text();i=s.index('AshfallLighting_Tick(')
        # Shared field guard protects the default-on clock and local valley
        # update from menu, transition and scripted ownership.
        guard=s.rfind('if (actor && Field_CountRequests()',0,i)
        self.assertGreaterEqual(guard,0)
        self.assertIn('#if ASHFALL_DAY_NIGHT',s[guard:i])
        block=s[guard:s.index('#endif',i)]
        for term in ('Field_CountRequests() == 0','!work->busy','!work->revealActive','FLAG_MENU_OPEN','!gScreenFadeFrames','!gScreenFadeTargetLevel','ACTOR_SYSTEM_WORLD_MAP'):
            self.assertIn(term,block)
        tick=LIGHTING.read_text().split('void AshfallLighting_Tick(')[1].split('/* World-map')[0]
        for term in ('BLDCNT_TGT1_BG1','BLDCNT_TGT1_BG2','BLDCNT_TGT1_BG3'):
            self.assertIn(term,tick)
        self.assertNotIn('BLDCNT_TGT1_OBJ',tick);self.assertNotIn('BLDCNT_TGT1_BG0',tick)
        self.assertEqual(LIGHTING.read_text().count('AshfallClock_Advance('),2)
    def test_clock_not_limited_to_live_grassland_art(self):
        tick=LIGHTING.read_text().split("void AshfallBattle_StepAmbient(")[1]
        self.assertLess(tick.index("gSaveBlock.battleType != BATTLE_TYPE_NORMAL"),tick.index("AshfallClock_Advance("))
        self.assertLess(tick.index("AshfallClock_Advance("),tick.index("!AshfallBattle_GrasslandEligible("))
    def test_battle_allowlist(self):
        s=LIGHTING.read_text();block=s[s.index('void AshfallBattle_ApplyNightPalette'):s.rindex('#endif')]
        self.assertIn('SceneId_WorldMap',block);self.assertIn('BATTLE_TYPE_NORMAL',block)
        self.assertEqual(set(re.findall(r'&ResourceId_(\w+Backdrop)',block)),{''.join(v.capitalize() for v in n.split('_'))+'Backdrop' for n in art.BIOMES})
        self.assertIn('if (!amount) return;',block)
        self.assertIn('if (!night) return;',block)
    def test_compiled_battle_selector(self):
        p=Path(self.tmp.name)
        table_names=list(art.BIOMES)
        names=[''.join(v.capitalize() for v in n.split('_'))+'Backdrop' for n in table_names]+['HeartBackdrop','MysteryBackdrop','AjaBackdrop','ValeStormBackdrop','VioletSkyBackdrop']
        src=LIGHTING.read_text()
        fn=src[src.index('void AshfallBattle_ApplyNightPalette'):src.index('/* One environment only')]
        code=['typedef unsigned short u16; typedef short s16; typedef int s32;',
              '#define NULL ((void*)0)', '#define BATTLE_TYPE_NORMAL 0', '#define BATTLE_TYPE_SCRIPTED 3', '#define BATTLE_TYPE_NO_ESCAPE 2',
              '#include "ashfall_day_night.h"', '#include "night_backdrop_palettes.inc"',
              'static char SceneId_WorldMap; static char SceneId_LowerWorld; static char otherScene;',
              *['static char SceneId_'+n+';' for n in re.findall(r'&SceneId_(\w+)',HEADER.read_text())],
              'static struct {s16 returnScene; unsigned battleType,ashfallDayClock;} gSaveBlock;']
        code+=['static char ResourceId_'+name+';' for name in names]
        code+=[fn,'static char *resources[] = {'+', '.join('&ResourceId_'+name for name in names)+'};',
               'void apply(int id,int world,int type,unsigned clock,u16 *p) {gSaveBlock.returnScene=(s16)(s32)(world==1?&SceneId_WorldMap:world==2?&SceneId_ObservatoryExterior:world==3?&SceneId_LowerWorld:&otherScene); gSaveBlock.battleType=type;gSaveBlock.ashfallDayClock=clock;AshfallBattle_ApplyNightPalette((s32)resources[id],p);}']
        (p/'selector.c').write_text('\n'.join(code))
        subprocess.run(['cc','-shared','-fPIC','-O2','-Wno-pointer-to-int-cast','-I',str(HEADER.parent),'-I',str(BATTLE.parent),str(p/'selector.c'),'-o',str(p/'selector.so')],check=True)
        lib=ctypes.CDLL(str(p/'selector.so'));lib.apply.argtypes=[ctypes.c_int]*3+[ctypes.c_uint,ctypes.POINTER(ctypes.c_ushort)]
        for i in range(len(names)):
            for world,kind,phase in [(1,0,75600),(1,0,10800),(0,0,75600),(1,3,75600),(2,0,75600),(2,0,10800),(2,3,75600),(1,0,70200),(2,0,70200),(0,0,70200),(2,3,70200),(2,2,75600),(2,4,75600),(2,5,75600),(3,0,10800),(3,0,75600),(3,0,70200),(3,3,75600),(3,2,75600)]:
                values=[0x7fff]*128;arr=(ctypes.c_ushort*128)(*values)
                lib.apply(i,world,kind,TAG|phase,arr)
                want=art.palette_for(table_names[i]) if i<len(table_names) and world and kind==0 and phase==75600 else values
                if i<len(table_names) and world and kind==0 and phase==70200: want=art.sunset_palette_for(table_names[i])
                if world==3 and kind==0 and i<len(table_names):
                    want=art.palette_for(table_names[i])[:]
                    if table_names[i]=='grassland':
                        from grassland_sky import CELESTIAL
                        for slot,(base,_,_) in CELESTIAL.items(): want[slot]=want[base]
                self.assertEqual(list(arr),want,(i,world,kind,phase))
    def test_all_backgrounds_accounted_for(self):
        self.assertEqual(set(art.BIOMES)|set(art.PROTECTED),{p.stem for p in art.ART.glob("*.png")})
        self.assertFalse(set(art.BIOMES)&set(art.PROTECTED))
    def test_save_abi(self):
        s=(HEADER.parent/'save_block.h').read_text()
        self.assertIn('offsetof(struct SaveBlock, ashfallDayClock) == 8',s)
        self.assertIn('sizeof(struct SaveBlock) == 0xd20',s)
        self.assertIn('offsetof(struct SaveBlock, units) == 0x2c0',s)

if __name__=='__main__': unittest.main()
