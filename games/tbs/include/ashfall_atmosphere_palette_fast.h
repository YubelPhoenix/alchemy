#ifndef ASHFALL_ATMOSPHERE_PALETTE_FAST_H
#define ASHFALL_ATMOSPHERE_PALETTE_FAST_H
/* Detached renderer candidate: exact RGB555 endpoints and 16-frame fade
 * steps. No renderer ownership, IRQ, palette RAM, save, or clock writes.
 * Callers must verify palette ownership before changing engine buffers.
 * Grade is 0..256; weight is calculated once per palette, not per entry. */
static __inline__ unsigned AfPaletteWeight(unsigned grade) {
  unsigned n = grade > 128u ? grade - 128u : grade;
  return (n*n*(384u-2u*n)+4096u)>>13;
}
static __inline__ unsigned AfPaletteMix(unsigned a,unsigned b,unsigned n) {
  unsigned d=256u-n;
  unsigned r=((a&31u)*d+(b&31u)*n+128u)>>8;
  unsigned g=(((a>>5)&31u)*d+((b>>5)&31u)*n+128u)>>8;
  unsigned bl=(((a>>10)&31u)*d+((b>>10)&31u)*n+128u)>>8;
  return r|(g<<5)|(bl<<10);
}
static __inline__ unsigned AfPaletteEntry(unsigned day,unsigned grade,unsigned weight,
                                          unsigned outdoor,unsigned emissive) {
  unsigned r,g,b,lum,sr,sg,sb,sunset,night;
  if(!grade) return day;
  r=day&31u; g=(day>>5)&31u; b=(day>>10)&31u;
  /* Exact floor(x/7) for 0 <= x <= 220, the full luminance numerator range. */
  lum=((2u*r+4u*g+b+3u)*293u)>>11;
  if(emissive && !outdoor) sunset=30u|(21u<<5)|(9u<<10);
  else {
    sr=(13u*r+4u*lum+8u)>>4; if(sr>31u) sr=31u;
    sg=(11u*g+lum+8u)>>4; sb=(9u*b+2u*lum+8u)>>4;
    sunset=sr|(sg<<5)|(sb<<10);
  }
  if(grade<=128u) return AfPaletteMix(day,sunset,weight);
  if(outdoor) night=((3u*r+3u*lum+8u)>>4)|(((4u*g+4u*lum+8u)>>4)<<5)|(((6u*b+8u*lum+8u)>>4)<<10);
  else if(emissive) night=31u|(25u<<5)|(11u<<10);
  else night=((r*9u+8u)>>4)|(((g*11u+8u)>>4)<<5)|(((b*12u+8u)>>4)<<10);
  return AfPaletteMix(sunset,night,weight);
}
/* Map-owned reflected illumination: preserve material contrast and daylight.
 * Separate from the source emitter; dusk is subtle, night stronger. */
static __inline__ unsigned AfLocalLightEntry(unsigned day,unsigned grade,unsigned weight) {
  unsigned r,g,b,lum,warm,sunset,night;
  if(!grade) return day;
  r=day&31u; g=(day>>5)&31u; b=(day>>10)&31u;
  lum=((2u*r+4u*g+b+3u)*293u)>>11;
  warm=(lum>27u?31u:lum+4u)|(lum<<5)|((lum>7u?lum-7u:0u)<<10);
  sunset=AfPaletteMix(AfPaletteEntry(day,128u,256u,0,0),warm,32u);
  if(grade<=128u) return AfPaletteMix(day,sunset,weight);
  night=AfPaletteMix(AfPaletteEntry(day,256u,256u,0,0),warm,112u);
  return AfPaletteMix(sunset,night,weight);
}
/* C signed division truncates toward zero. Negate before shifting so the
 * ARM arithmetic right shift never rounds a negative delta toward -infinity.
 * All signed 16-bit channel pairs produce differences in -65535..65535. */
static __inline__ int AfPaletteStep16(int delta) {
  return delta<0 ? -(int)((unsigned)(-delta)>>4) : (int)((unsigned)delta>>4);
}
#endif
