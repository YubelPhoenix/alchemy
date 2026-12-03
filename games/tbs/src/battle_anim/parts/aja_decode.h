#ifndef AJA_DECODE_H
#define AJA_DECODE_H
/* Compatible with the native Perfecti RLE control-byte format. */
static int AjaDecode(const unsigned char *in, const unsigned char *end,
                     unsigned char *out, unsigned int capacity) {
  unsigned int written = 0, count;
  unsigned char control, value;
  while (in < end) {
    control = *in++;
    count = (control & 127) + 1;
    if (count > capacity - written) return 0;
    if (control & 128) {
      if (in == end) return 0;
      value = *in++;
      if (value > 63) return 0;
      while (count--) out[written++] = value;
    } else {
      if ((unsigned int)(end - in) < count) return 0;
      while (count--) {
        value = *in++;
        if (value > 63) return 0;
        out[written++] = value;
      }
    }
  }
  return written == capacity;
}
#endif
