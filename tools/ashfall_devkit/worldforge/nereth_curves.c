/* nereth_curves: choose the few tiles a set of curves can be drawn with, and draw the curves with them.
   Corner steps 0..3 on a lattice; a tile is its four corners (NW + 4 NE + 16 SE + 64 SW). See nereth_curves.py. */
#include <stdlib.h>
#include <string.h>
static unsigned rs = 1; static unsigned rnd(void) { rs ^= rs << 13; rs ^= rs >> 17; rs ^= rs << 5; return rs; }
static int H, W; static unsigned char *L; static const float *cost; static const unsigned char *ok;
#define AT(y, x) L[(y) * W + (x)]
static int code(int y, int x) { return AT(y, x) + 4 * AT(y, x + 1) + 16 * AT(y + 1, x + 1) + 64 * AT(y + 1, x); }
static int badn(void) { int n = 0; for (int y = 0; y < H - 1; y++) for (int x = 0; x < W - 1; x++) n += !ok[code(y, x)]; return n; }
/* best 2 x 2 block of corners at (y, x), everything else held */
static int block(int y, int x, float price) {
    int k = code(y, x), old = k; float top = 1e30f; if (y < 1 || x < 1 || y > H - 3 || x > W - 3) return 0;
    for (int c = 0; c < 256; c++) {
        int a = c & 3, b = c >> 2 & 3, d = c >> 4 & 3, e = c >> 6; float s = cost[(y * W + x) * 4 + a] + cost[(y * W + x + 1) * 4 + b] + cost[((y + 1) * W + x + 1) * 4 + d] + cost[((y + 1) * W + x) * 4 + e];
        if (s >= top) continue;
        AT(y, x) = a; AT(y, x + 1) = b; AT(y + 1, x + 1) = d; AT(y + 1, x) = e;
        for (int j = -1; j < 2; j++) for (int i = -1; i < 2; i++) if (!ok[code(y + j, x + i)]) s += price;
        if (s < top) { top = s; k = c; }
    }
    AT(y, x) = k & 3; AT(y, x + 1) = k >> 2 & 3; AT(y + 1, x + 1) = k >> 4 & 3; AT(y + 1, x) = k >> 6; return k != old;
}
/* repair every tile not allowed; returns how many are left */
static int repair(int its) {
    float price = 8; for (int it = 0; it < its; it++) {
        int n = 0, flip = rnd() & 1;
        for (int q = 0; q < (H - 1) * (W - 1); q++) {
            int p = flip ? (H - 1) * (W - 1) - 1 - q : q, y = p / (W - 1), x = p % (W - 1); if (ok[code(y, x)]) continue;
            n++; for (int t = 0; t < 5; t++) block(y - 1 + (int)(rnd() % 3), x - 1 + (int)(rnd() % 3), price * (.7f + (rnd() % 60) / 100.f));
        }
        if (!n) return 0; price *= 1.12f; if (price > 3000) price = 3000;
    }
    return badn();
}
static void polish(int its, const unsigned char *edge) { while (its--) for (int y = 1; y < H - 2; y++) for (int x = 1; x < W - 2; x++) if (edge[y * W + x]) block(y, x, 1e6f); }
int fit(int h, int w, unsigned char *l, const float *c, const unsigned char *o, const unsigned char *edge, int its, int pol, unsigned seed) {
    H = h; W = w; L = l; cost = c; ok = o; rs = seed * 2654435761u + 1; int b = repair(its); if (!b) polish(pol, edge); return badn(); }
static double total(void) { double s = 0; for (int p = 0; p < H * W; p++) s += cost[p * 4 + L[p]]; return s; }
/* take tiles out of `o` one at a time: of the rarest dozen, the one the curves miss least; returns tiles left */
int choose(int h, int w, unsigned char *l, const float *c, unsigned char *o, const unsigned char *fixed, const unsigned char *edge, int size, unsigned seed) {
    H = h; W = w; L = l; cost = c; ok = o; rs = seed * 2654435761u + 1; unsigned char *save = malloc(h * w), *best = malloc(h * w); int left;
    for (;;) {
        int n[256] = {0}, tried[256] = {0}, pick = -1, good = 0; double top = 1e30; left = 0; for (int y = 0; y < H - 1; y++) for (int x = 0; x < W - 1; x++) n[code(y, x)]++;
        for (int i = 0; i < 256; i++) left += o[i] && !fixed[i];
        if (left <= size) break;
        memcpy(save, l, h * w);
        while (good < 14) {
            int k = -1; for (int i = 0; i < 256; i++) if (o[i] && !fixed[i] && !tried[i] && (k < 0 || n[i] < n[k])) k = i;
            if (k < 0) break;
            tried[k] = 1; o[k] = 0;
            if (!n[k] || !repair(60)) { double e = total(); good++; if (e < top) { top = e; pick = k; memcpy(best, l, h * w); } }
            o[k] = 1; memcpy(l, save, h * w); if (!n[k]) break;
        }
        if (pick < 0) break;
        o[pick] = 0; memcpy(l, best, h * w); if (left % 4 == 0) polish(1, edge);
    }
    polish(4, edge); free(save); free(best); return left; }
