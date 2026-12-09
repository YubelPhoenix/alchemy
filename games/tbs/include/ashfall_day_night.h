#ifndef ASHFALL_DAY_NIGHT_H
#define ASHFALL_DAY_NIGHT_H

/* Experimental opt-in until native transitions, save/load and battles pass. */
#ifndef ASHFALL_DAY_NIGHT
#define ASHFALL_DAY_NIGHT 0
#endif

/* 30 minutes at the engine's nominal 60 ticks/second. No wall clock. The
 * original unused save word at 0x08 holds a tagged counter, not a new field.
 * Unknown/old saves start in daylight rather than interpreting garbage. */
#define ASHFALL_DAY_CYCLE 108000u
#define ASHFALL_DAWN_END 9000u
#define ASHFALL_DUSK_START 54000u
#define ASHFALL_NIGHT_START 63000u
#define ASHFALL_NIGHT_LEVEL 6u
#define ASHFALL_CLOCK_TAG 0xad4c0000u
#define ASHFALL_CLOCK_MASK 0x1ffffu
#define ASHFALL_CLOCK_INITIAL (ASHFALL_CLOCK_TAG | ASHFALL_DAWN_END)

static __inline__ unsigned AshfallClock_Phase(unsigned clock) {
  unsigned phase = clock & ASHFALL_CLOCK_MASK;
  if ((clock & ~ASHFALL_CLOCK_MASK) != ASHFALL_CLOCK_TAG ||
      phase >= ASHFALL_DAY_CYCLE)
    return ASHFALL_DAWN_END;
  return phase;
}
static __inline__ unsigned AshfallClock_Advance(unsigned clock) {
  unsigned phase = AshfallClock_Phase(clock) + 1;
  return ASHFALL_CLOCK_TAG | (phase == ASHFALL_DAY_CYCLE ? 0u : phase);
}
static __inline__ unsigned AshfallClock_Darkness(unsigned clock) {
  unsigned p = AshfallClock_Phase(clock);
  if (p < ASHFALL_DAWN_END)
    return ASHFALL_NIGHT_LEVEL - (p * ASHFALL_NIGHT_LEVEL / ASHFALL_DAWN_END);
  if (p < ASHFALL_DUSK_START) return 0;
  if (p < ASHFALL_NIGHT_START)
    return (p - ASHFALL_DUSK_START) * ASHFALL_NIGHT_LEVEL /
           (ASHFALL_NIGHT_START - ASHFALL_DUSK_START);
  return ASHFALL_NIGHT_LEVEL;
}

/* Interpolate two authored RGB555 palettes without crossing channel bits. */
static __inline__ unsigned AshfallClock_PaletteColor(unsigned day,
                                                      unsigned night,
                                                      unsigned amount) {
  unsigned r, g, b, d;
  if (amount > ASHFALL_NIGHT_LEVEL) amount = ASHFALL_NIGHT_LEVEL;
  d = ASHFALL_NIGHT_LEVEL - amount;
  r = ((day & 31)*d + (night & 31)*amount + 3) / ASHFALL_NIGHT_LEVEL;
  g = (((day >> 5)&31)*d + ((night >> 5)&31)*amount + 3) / ASHFALL_NIGHT_LEVEL;
  b = (((day >> 10)&31)*d + ((night >> 10)&31)*amount + 3) / ASHFALL_NIGHT_LEVEL;
  return r | (g << 5) | (b << 10);
}
#endif
