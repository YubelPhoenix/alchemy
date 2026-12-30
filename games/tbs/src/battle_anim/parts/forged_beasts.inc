/* The unleashes of Brenna's twelve weapons (Ashfall): each calls the monster
 * its material was taken from, which does one thing of its own and is gone.
 * Included by called_spirits.c, whose light and sparks it draws with. */

/// Which way it looks: to the left as it is drawn, or mirrored.
#define BEAST_BACK 0x0000
#define BEAST_HIDDEN -200
/// The attack animation of an enemy's battle sprite, and its idle one.
#define BEAST_IDLE 1
#define BEAST_ATTACK 2
#define BEAST_SPIN 3
#define BEAST_KEEP_ON 4
#define BEAST_KINDS 12
#define SCALE(tenths) (Q16_ONE * (tenths) / 10)

enum ForgedBeast {
  BEAST_LONGLEGS,
  BEAST_OLD_BRIAR,
  BEAST_GRUMM,
  BEAST_LINEN_JACK,
  BEAST_MARROW,
  BEAST_BRAND,
  BEAST_VERDIGRIS,
  BEAST_KINGSMANE,
  BEAST_HOBNAIL,
  BEAST_DEEPWING,
  BEAST_BURRTAIL,
  BEAST_OLD_GOLD
};

/// Each one's colours, how large it is drawn in tenths (as large as when it is
/// fought, never stretched: the author, 30 December 2026), how long it acts, the
/// sound it comes with and the tick of the blow that shows the damage.
static const struct {
  struct SpiritRamp ramp;
  u8 size, length, cry, blow;
} sBeasts[BEAST_KINDS] = {
    {{{9, 4, 15}, {24, 16, 28}, {31, 30, 31}}, 10, 74, SE_ENEMY_CRY, 58},
    {{{12, 3, 5}, {29, 13, 9}, {31, 30, 18}}, 11, 76, SE_RISE_WITH_SPARKS, 52},
    {{{8, 6, 3}, {22, 17, 9}, {31, 30, 24}}, 10, 70, SE_BEAST_CRY, 40},
    {{{8, 8, 9}, {21, 21, 20}, {31, 31, 29}}, 10, 84, SE_RATTLE, 62},
    {{{4, 3, 14}, {13, 14, 29}, {27, 31, 31}}, 9, 88, SE_CURSE, 70},
    {{{14, 2, 0}, {30, 13, 2}, {31, 30, 20}}, 11, 66, SE_MONSTER_ROAR, 40},
    {{{1, 9, 6}, {8, 24, 15}, {26, 31, 24}}, 10, 74, SE_WHOOSH, 50},
    {{{15, 3, 2}, {31, 17, 4}, {31, 31, 22}}, 11, 84, SE_BOSS_ROAR, 58},
    {{{7, 6, 10}, {27, 18, 8}, {31, 31, 27}}, 11, 72, SE_MONSTER_ROAR, 44},
    {{{1, 5, 16}, {5, 18, 30}, {25, 31, 31}}, 11, 84, SE_WAVE, 46},
    {{{13, 5, 1}, {25, 19, 4}, {30, 31, 20}}, 10, 74, SE_BEAST_CRY, 48},
    {{{15, 7, 0}, {31, 22, 3}, {31, 31, 24}}, 12, 104, SE_BOSS_ROAR, 82},
};

/// Shows the beast with its feet at `x`, `y`.
static void Beast_Place(struct SpiritStage *stage, s32 x, s32 y, s32 size,
                        s32 facing) {
  struct SpriteScale scale;
  struct SpritePlacement place;

  scale.values[0] = size;
  scale.values[1] = size;
  if (y < -20)
    x = BEAST_HIDDEN;
  place.x = x << 16;
  place.y = (y + 160) << 16;
  place.height = 159 << 16;
  place.groundHeight = 0;
  Actor_ApplyProjectedPlacementFar(stage->work->animations[0], &place, &scale,
                                   facing);
}

static s32 Beast_Between(s32 from, s32 to, s32 step, s32 steps) {
  return from + (to - from) * step / steps;
}

/// A light on its way from `x`, `y` to the first target, `step` of `steps`,
/// `lift` pixels higher in the middle.
static void Beast_Send(struct SpiritStage *stage, s32 x, s32 y, s32 step,
                       s32 steps, s32 lift, s32 size) {
  s32 rise;

  if (step < 0 || step > steps)
    return;
  rise = lift * 4 * step * (steps - step) / (steps * steps);
  Spirit_Draw(stage, stage->light, &sGlow[size],
              Beast_Between(x, stage->x, step, steps),
              Beast_Between(y, stage->middle, step, steps) - rise);
}

static void Beast_Flash(struct SpiritStage *stage, s32 level) {
  Iwram_FillWords(stage->canvas, CANVAS_BYTES, CANVAS_FILL_WORD(level));
}

void BattleAnim_RunForgedBeast(struct BattleAnimArgs *args) {
  struct SpiritStage stage;
  s32 beast = (args->kind - BATTLE_ANIM_LONG_KICK) % BEAST_KINDS;
  s32 tick, i, x, y, size, facing, homeX, homeY, step, blow, full;

  if (beast < 0)
    beast = 0;
  Spirit_Start(args, &stage, &sBeasts[beast].ramp);
  blow = sBeasts[beast].blow;
  full = SCALE(sBeasts[beast].size);
  // It stands where the party stood, its back to us.
  homeX = stage.x < 120 ? stage.x + 56 : stage.x - 56;
  homeY = stage.feet + 30;
  if (homeY > 112)
    homeY = 112;
  if (beast == BEAST_OLD_BRIAR) { // it comes up under the enemy instead
    homeX = stage.x;
    homeY = stage.feet + 8;
  }
  Sound_PlaySongFar(SE_POWER_UP);
  for (tick = 0; tick < 22; tick++) {
    for (i = 0; i < 6; i++) {
      s32 angle = (i * 0x2AAB + tick * 0x280) & 0xFFFF;
      s32 far = 56 - tick * 5 / 2;

      Spirit_Draw(&stage, stage.light, &sGlow[1 + (i & 1)],
                  homeX + ((Trig_Sin(angle) * far) >> 16),
                  homeY - 22 + ((Trig_Cos(angle) * far) >> 17));
    }
    Spirit_Draw(&stage, stage.light, &sGlow[tick / 4], homeX, homeY - 22);
    Spirit_EndFrame(&stage);
  }
  BattleAnim_SpawnObjects(1, SPRITE_CALLED_LONGLEGS + beast, 2);
  Sprite_StartAnimFar(stage.work->animations[0], BEAST_IDLE);
  Sound_PlaySongFar(sBeasts[beast].cry);
  if (beast != BEAST_OLD_BRIAR)
    Beast_Flash(&stage, 50);
  for (tick = 0; tick < sBeasts[beast].length; tick++) {
    x = homeX;
    y = homeY;
    size = full;
    facing = BEAST_BACK;
    switch (beast) {
    case BEAST_LONGLEGS: // three kicks from above, the last the hardest
      if (tick < 16)
        break;
      if (tick == 16)
        Sprite_StartAnimFar(stage.work->animations[0], BEAST_ATTACK);
      if (tick < 26) {
        x = Beast_Between(homeX, stage.x + 10, tick - 16, 10);
        y = Beast_Between(homeY, stage.feet - 34, tick - 16, 10);
      } else if (tick < 64) {
        step = (tick - 26) % 16;
        x = stage.x + 10;
        y = stage.feet - 34 - (step < 8 ? step * 3 : (16 - step) * 3);
        if (step == 0)
          Sprite_StartAnimFar(stage.work->animations[0], BEAST_ATTACK);
        if ((tick == 26 || tick == 42)) {
          Spirit_Hit(&stage, KNOCKBACK_JOLT, 8, 0);
          Spirit_Throw(&stage, stage.x, stage.middle, 10, 0x280);
        }
      } else {
        x = Beast_Between(stage.x + 10, homeX, tick - 64, 10);
        y = stage.feet - 34 - (tick - 64) * 12;
      }
      Spirit_Ripple(&stage, tick - 27);
      Spirit_Ripple(&stage, tick - 43);
      break;
    case BEAST_OLD_BRIAR: // it opens under them, and the air is full of it
      size = tick < 20 ? full * (tick + 1) / 20
             : tick > 64 ? full * (76 - tick) / 12
                         : full + ((Trig_Sin((tick * 0xC00) & 0xFFFF) * (full >> 8)) >> 12);
      if (tick == 30)
        Sprite_StartAnimFar(stage.work->animations[0], BEAST_ATTACK);
      if (tick > 18 && tick < 60)
        for (i = 0; i < 5; i++)
          Spirit_Draw(&stage, stage.light, &sGlow[(i + tick / 8) & 3],
                      homeX - 72 + (i * 37 + tick * 3) % 144,
                      homeY - 12 - (i * 23 + tick * 2) % 74);
      if (tick < 24)
        Spirit_Ripple(&stage, tick - 2);
      break;
    case BEAST_GRUMM: // up out of sight, and down with the club
      if (tick >= 14 && tick < 26)
        y = homeY - (tick - 14) * 14;
      else if (tick >= 26 && tick < 40) {
        x = stage.x + 12;
        y = stage.feet + 6 - (39 - tick) * (39 - tick);
      } else if (tick >= 40) {
        x = stage.x + 12;
        y = stage.feet + 6;
        if (tick > 58)
          y -= (tick - 58) * (tick - 58) * 2;
      }
      if (tick == 14)
        Sound_PlaySongFar(SE_HIGH_JUMP);
      if (tick == 34)
        Sprite_StartAnimFar(stage.work->animations[0], BEAST_ATTACK);
      if (tick > 40 && tick < 56 && (tick & 1))
        Spirit_Throw(&stage, stage.x, stage.feet, 4, 0x380);
      Spirit_Ripple(&stage, tick - 41);
      Spirit_Ripple(&stage, tick - 47);
      break;
    case BEAST_LINEN_JACK: // the bandage goes round and round, and is pulled
      if (tick == 14)
        Sprite_StartAnimFar(stage.work->animations[0], BEAST_ATTACK);
      if (tick >= 14 && tick < blow)
        for (i = 0; i <= (tick - 14) / 6 && i < 7; i++) {
          s32 angle = (tick * 0xA00 + i * 0x4000) & 0xFFFF;
          s32 at = stage.feet - 6 - i * 7;

          Spirit_Draw(&stage, stage.solid, &sRipple[1], stage.x, at);
          Spirit_Draw(&stage, stage.light, &sGlow[2],
                      stage.x + ((Trig_Sin(angle) * 26) >> 16),
                      at + ((Trig_Cos(angle) * 6) >> 16));
        }
      if ((tick == 20 || tick == 34 || tick == 48))
        Sound_PlaySongFar(SE_WHOOSH);
      if (tick >= blow - 6 && tick < blow + 6)
        x += homeX > stage.x ? tick - blow + 6 : blow - 6 - tick;
      break;
    case BEAST_MARROW: // three lights out of the staff, one after another
      if (tick == 12 || tick == 30 || tick == 48)
        Sprite_StartAnimFar(stage.work->animations[0], BEAST_ATTACK);
      for (i = 0; i < 3; i++) {
        step = tick - 18 - i * 18;
        Beast_Send(&stage, homeX + 11, homeY - 40, step, 16, 26 - i * 22, 4);
        Beast_Send(&stage, homeX + 11, homeY - 40, step - 2, 16, 26 - i * 22, 2);
        if (step == 0)
          Sound_PlaySongFar(SE_FLAME_FLARE);
        if (step == 16 && i < 2) {
          Spirit_Hit(&stage, KNOCKBACK_JOLT, 8, 0);
          Spirit_Throw(&stage, stage.x, stage.middle, 12, 0x300);
        }
      }
      break;
    case BEAST_BRAND: // paws the ground, and goes through them
      if (tick < 26) {
        if ((tick & 7) == 4) {
          Sound_PlaySongFar(SE_SCUFFLE);
          Spirit_Throw(&stage, homeX, homeY, 5, 0x200);
        }
        x = homeX + (tick > 18 ? (homeX > stage.x ? tick - 18 : 18 - tick) : 0);
      } else {
        x = homeX + (stage.x - homeX) * (tick - 26) / 14;
        y = homeY + (stage.feet - homeY) * (tick - 26) / 14;
        if (y < 40)
          y = 40;
        Spirit_Throw(&stage, x, y - 10, 3, 0x180);
        if (tick < blow + 6)
          Spirit_Draw(&stage, stage.light, &sGlow[4], x, y - 24);
      }
      if (tick == 26) {
        Sprite_StartAnimFar(stage.work->animations[0], BEAST_ATTACK);
        Sound_PlaySongFar(SE_RUSH);
      }
      Spirit_Ripple(&stage, tick - blow - 1);
      break;
    case BEAST_VERDIGRIS: // there, two cuts, and what he touched goes green
      if (tick >= 14 && tick < 60) {
        x = tick < 22 ? Beast_Between(homeX, stage.x, tick - 14, 8)
                      : stage.x + (tick < 40 ? 22 : -22);
        y = tick < 22 ? Beast_Between(homeY, stage.feet + 10, tick - 14, 8)
                      : stage.feet + 10;
      } else if (tick >= 60)
        y = homeY - (tick - 60) * 14;
      if (tick == 22 || tick == 42)
        Sprite_StartAnimFar(stage.work->animations[0], BEAST_ATTACK);
      if (tick == 30) {
        Spirit_Hit(&stage, KNOCKBACK_JOLT, 10, 0);
        Spirit_Throw(&stage, stage.x, stage.middle, 14, 0x300);
      }
      if ((tick >= 28 && tick < 34) || (tick >= 48 && tick < 54))
        Spirit_Draw(&stage, stage.solid, &sArc[0],
                    stage.x + (tick < 40 ? 18 : -6), stage.middle);
      if (tick > 32 && (tick & 1))
        Spirit_Throw(&stage, stage.x, stage.middle - 10, 2, 0x60);
      break;
    case BEAST_KINGSMANE: // he only opens his mouth
      if (tick == 12)
        Sprite_StartAnimFar(stage.work->animations[0], BEAST_ATTACK);
      for (i = 0; i < 5; i++) {
        step = tick - 14 - i * 8;
        if (step >= 0 && step < 24) {
          Spirit_Draw(&stage, stage.solid, &sRipple[step / 4],
                      Beast_Between(homeX, stage.x, step, 24),
                      Beast_Between(homeY - 26, stage.middle, step, 24));
          if (step == 0)
            stage.work->shakeFrames = 6;
        }
      }
      if (tick == 34)
        Sound_PlaySongFar(SE_MONSTER_ROAR);
      break;
    case BEAST_HOBNAIL: // hooked in, then the hammer hand
      if (tick >= 12 && tick < 20) {
        x = Beast_Between(homeX, stage.x + 16, tick - 12, 8);
        y = Beast_Between(homeY, stage.feet + 10, tick - 12, 8);
      } else if (tick >= 20) {
        x = stage.x + 16;
        y = stage.feet + 10 - (tick > 60 ? (tick - 60) * (tick - 60) * 2 : 0);
      }
      if (tick == 18 || tick == 36)
        Sprite_StartAnimFar(stage.work->animations[0], BEAST_ATTACK);
      if (tick == 26) {
        Spirit_Hit(&stage, KNOCKBACK_JOLT, 10, 0);
        Spirit_Throw(&stage, stage.x, stage.middle, 12, 0x300);
      }
      if (tick >= 24 && tick < 30)
        Spirit_Draw(&stage, stage.solid, &sArc[0], stage.x + 12, stage.middle);
      if (tick >= blow && tick < blow + 12) {
        Spirit_Draw(&stage, stage.light, &sGlow[5], stage.x, stage.middle);
        Spirit_Throw(&stage, stage.x, stage.middle, 4, 0x500);
      }
      Spirit_Ripple(&stage, tick - blow - 1);
      break;
    case BEAST_DEEPWING: // over the top of them, and the water comes after
      if (tick >= 12 && tick < 28)
        y = homeY - (tick - 12) * 12;
      else if (tick >= 28) {
        step = tick - 28;
        x = homeX > stage.x ? 270 - step * 9 : step * 9 - 30;
        y = 40 + ((Trig_Sin((step * 0x400) & 0x7FFF) * 34) >> 16);
      }
      if (tick == 12 || tick == 28)
        Sound_PlaySongFar(SE_WHOOSH);
      if (tick == 28)
        Sprite_StartAnimFar(stage.work->animations[0], BEAST_ATTACK);
      if (tick == 40)
        Sound_PlaySongFar(SE_WAVE);
      if (tick >= 36 && tick < 76) {
        Spirit_Ripple(&stage, (tick - 36) % 18);
        for (i = 0; i < 5; i++)
          Spirit_Draw(&stage, stage.light, &sGlow[3 + (i & 1)],
                      stage.x - 60 + (i * 29 + tick * 7) % 120,
                      stage.feet - (i * 17 + tick * 5) % 64);
        if (tick & 1)
          Spirit_Throw(&stage, stage.x, stage.feet, 3, 0x380);
      }
      break;
    case BEAST_BURRTAIL: // turns right round, and the tail comes with it
      if (tick >= 14 && tick < 26) {
        x = Beast_Between(homeX, stage.x + 18, tick - 14, 12);
        y = Beast_Between(homeY, stage.feet + 14, tick - 14, 12);
      } else if (tick >= 26) {
        x = stage.x + 18;
        y = stage.feet + 14 - (tick > 62 ? (tick - 62) * (tick - 62) * 2 : 0);
      }
      if (tick >= 30 && tick < 54) {
        if (tick == 30)
          Sprite_StartAnimFar(stage.work->animations[0], BEAST_SPIN);
        facing = (tick - 30) / 6 & 1 ? 0x8000 : BEAST_BACK;
        Spirit_Throw(&stage, x, y - 20, 2, 0x480);
        if ((tick - 30) % 8 == 0)
          Sound_PlaySongFar(SE_WHOOSH);
      }
      if (tick >= 46 && tick < 52)
        Spirit_Draw(&stage, stage.solid, &sArc[0], stage.x + 6, stage.middle);
      if (tick == 54)
        Sprite_StartAnimFar(stage.work->animations[0], BEAST_IDLE);
      if (tick == 38) {
        Spirit_Hit(&stage, KNOCKBACK_JOLT, 8, 0);
        Spirit_Throw(&stage, stage.x, stage.middle, 10, 0x300);
      }
      Spirit_Ripple(&stage, tick - blow - 1);
      break;
    case BEAST_OLD_GOLD: // breathes in, and then does not stop
    default:
      if (tick == 22)
        Sprite_StartAnimFar(stage.work->animations[0], BEAST_KEEP_ON);
      if (tick < 26)
        Spirit_Draw(&stage, stage.light, &sGlow[tick / 5], homeX,
                    homeY - 34);
      if (tick >= 26 && tick < 86) {
        for (i = 0; i < 9; i++)
          Beast_Send(&stage, homeX, homeY - 34,
                     (tick * 2 + i * 2 + Spirit_Random(&stage, 2)) % 18, 18,
                     Spirit_Random(&stage, 17) - 8, 2 + i % 3);
        if (tick % 12 == 2)
          Sound_PlaySongFar(SE_FLAME_FLARE);
        if (tick % 14 == 12 && tick < 76) {
          Spirit_Hit(&stage, -1, 6, 0);
          Spirit_Throw(&stage, stage.x, stage.middle, 10, 0x380);
        }
        if (tick > 40)
          Spirit_Draw(&stage, stage.light, &sGlow[5], stage.x, stage.middle);
      }
      break;
    }
    if (tick == blow) {
      Spirit_Hit(&stage, KNOCKBACK_JOLT, 26, 1);
      Beast_Flash(&stage, 46);
      Spirit_Throw(&stage, stage.x, stage.middle, 40, 0x480);
    }
    // Those that stay where they stood go as they came, in a light.
    if (tick >= sBeasts[beast].length - 5 && y == homeY &&
        beast != BEAST_OLD_BRIAR) {
      Beast_Flash(&stage, 44);
      if (tick >= sBeasts[beast].length - 2)
        x = BEAST_HIDDEN;
    }
    Beast_Place(&stage, x, y, size, facing);
    Spirit_EndFrame(&stage);
  }
  Sprite_DestroyFar(stage.work->animations[0]);
  for (tick = 0; tick < SPIRIT_FADE_FRAMES; tick++)
    Spirit_EndFrame(&stage);
  ANIM_FINISH_CANVAS();
}
#undef SCALE
