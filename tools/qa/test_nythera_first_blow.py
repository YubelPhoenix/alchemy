"""Jezera's first blow: everything lands on one frame, the damage is real, and Isaac always lives."""
import re, subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
TEXT = (ROOT / 'games/tbs/src/scene/nythera.c').read_text()
BLOW = re.search(r'static void Northroad_MoonlightHitIsaac\(void\) \{.*?\n\}', TEXT, re.S)[0]


def test_damage_is_real_and_never_fatal(tmp_path):
    src = tmp_path / 'blow.c'
    src.write_text('''#include <assert.h>
#include <stddef.h>
typedef int s32; typedef short s16;
enum { ISAAC, ACTOR_PARTY_LEADER = 0, ACTOR_MOONLIGHT_BURGUNDY, SE_IMPACT, PALETTES_ALL = 0, ANIM_STAND = 1, ANIM_COLLAPSE = 19, ANIM_LEADER_LEAN_BACK = 22, ANIM_LEADER_CROUCH = 35, ACTOR_FACES_MOTION = 1, Q16_ONE = 65536 };
#define PIXELS(v) ((v) << 16)
#define RGB(r, g, b) ((r) | (g) << 5 | (b) << 10)
struct Unit { s16 hp, hpMax; } unit; struct Actor { int steeringFlags; } leader = {1};
int frame, sound = -1, flash = -1, shake = -1, hurt = -1, jump = -1, moved;
struct Unit *Unit_Get(int i) { return &unit; } struct Actor *Actor_Get(int i) { return &leader; }
int Unit_AddHp(int i, int d) { hurt = frame; unit.hp += d; return unit.hp; }
void Event_PlaySong(int s) { sound = frame; } void PaletteFade_SetSource(int c, int m) { assert(c == 31); flash = frame; } void PaletteFade_StartInterpolation(int f) { assert(f > 8); }
void MapGrid_SetShake(int x, int y, int d) { if (x) { assert(d < Q16_ONE); shake = frame; } }
void Import_ActorSetAnimation(int a, int n) {} void Actor_SetSpeed(int a, int b, int c) {} void Actor_Jump(int a, int s, int f) { jump = frame; }
void Actor_MoveToAndWait(int a, int x, int z) { assert(!(leader.steeringFlags & 1)); assert(z == 800); moved = 1; frame += 8; }
void Event_WaitFrames(int n) { frame += n; } void Actor_SetAnimationAndWait(int a, int n) { frame++; } void Actor_FaceActor(int a, int b, int c) {}
''' + BLOW + '''
int main(void) { for (int max = 1; max < 1000; max++) for (int hp = 1; hp <= max; hp++) { unit.hp = hp; unit.hpMax = max; leader.steeringFlags = 1; frame = 0; moved = 0; hurt = -1; Northroad_MoonlightHitIsaac();
  assert(unit.hp >= 1 && moved && (leader.steeringFlags & 1)); if (max >= 5 && hp > 1) assert(unit.hp < hp && hurt == 0); assert(!sound && !flash && !shake && !jump); } return 0; }''')
    exe = tmp_path / 'blow'; subprocess.run(['cc', '-w', str(src), '-o', str(exe)], check=True); subprocess.run([str(exe)], check=True)


def test_it_replaces_the_old_hit_and_happens_once():
    scene = TEXT[TEXT.index('static void Northroad_MoonlightFirstArrival'):]; scene = scene[:scene.index('\n}\n')]
    assert scene.count('Northroad_MoonlightHitIsaac();') == 1 and 'SE_IMPACT' not in scene
    assert scene.index('GameFlag_Get(FLAG_MOONLIGHT_ATTACK_SEEN)') < scene.index('Northroad_MoonlightHitIsaac') < scene.index('GameFlag_Set(FLAG_MOONLIGHT_ATTACK_SEEN)')
