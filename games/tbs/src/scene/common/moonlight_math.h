#ifndef ASHFALL_MOONLIGHT_MATH_H
#define ASHFALL_MOONLIGHT_MATH_H

/* Garoh's two-wave reflection, from TLA garoh.c at
 * d2b512611d2aeab7a6ab097ba8372799513cb9f7. Keep this pure so the same
 * calculation can be tested on a host without touching GBA registers. */
#define MOONLIGHT_VISIBLE_LINES 160
/* One extra HBlank after the last visible line is harmless. */
#define MOONLIGHT_DMA_LINES 161

static void Moonlight_BuildOffsets(unsigned short *dst, int x, int y,
                                   unsigned tick, int (*sine)(int)) {
  unsigned a = (unsigned)y * 13056u + (tick & 255u) * 1024u;
  unsigned b = (unsigned)y * 4896u - (tick & 255u) * 1024u;
  int i;
  for (i = 0; i < MOONLIGHT_VISIBLE_LINES; ++i) {
    int wave = (3 * sine(a & 65535u) + 7 * sine(b & 65535u)) >> 3;
    dst[i] = (unsigned short)(x + (wave >> 16));
    a += 13056u;
    b += 4896u;
  }
  dst[MOONLIGHT_VISIBLE_LINES] = dst[MOONLIGHT_VISIBLE_LINES - 1];
}

/* The original custom tint is a weighted luminance multiplied by the chosen
 * 5-bit RGB channels. Keep zero black and use only native RGB555 values. */
static unsigned short Moonlight_BlueRgb555(unsigned short c) {
  unsigned brightness = 2u * (c & 31u) + 4u * ((c >> 5) & 31u) +
                        ((c >> 10) & 31u);
  unsigned luminance = (brightness * 1024u) / 96u;
  unsigned r = luminance * 5u / 1024u;
  unsigned g = luminance * 6u / 1024u;
  unsigned b = luminance * 12u / 1024u;
  if (b > 31u) b = 31u;
  return (unsigned short)(r | (g << 5) | (b << 10));
}
#endif
