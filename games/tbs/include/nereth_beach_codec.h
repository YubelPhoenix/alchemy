#ifndef NERETH_BEACH_CODEC_H
#define NERETH_BEACH_CODEC_H
/* Four-pixel grid. Legacy 512x512 rectangle retains its original codes. */
#define NB_WIDTH 2304
#define NB_HEIGHT 1792
#define NB_X0 5120
#define NB_LX 632
#define NB_LZ 824
#define NB_LEGACY 1048576
static inline int NerethBeach_Encode(int x, int z, int dir) {
    int a, b, rank, skipped;
    if (x < NB_X0 || x >= NB_X0 + 4*NB_WIDTH || z < 0 || z >= 4*NB_HEIGHT || ((x|z)&3) || dir < 0 || dir > 3) return -1;
    a=(x-NB_X0)/4; b=z/4;
    if (a>=NB_LX && a<NB_LX+512 && b>=NB_LZ && b<NB_LZ+512)
        return (a-NB_LX) | ((b-NB_LZ)<<9) | (dir<<18);
    skipped=b<NB_LZ?0:b>=NB_LZ+512?262144:(b-NB_LZ)*512+(a>=NB_LX+512?512:0);
    rank=b*NB_WIDTH+a-skipped;
    return NB_LEGACY+rank*4+dir;
}
static inline int NerethBeach_Decode(int code, int *x, int *z, int *dir) {
    int rank,a,b;
    if(code<0 || code>=4*NB_WIDTH*NB_HEIGHT) return 0;
    if(code<NB_LEGACY) { a=NB_LX+(code&511); b=NB_LZ+((code>>9)&511); *dir=code>>18; }
    else {
        rank=(code-NB_LEGACY)/4; *dir=code&3;
        if(rank<NB_LZ*NB_WIDTH) { b=rank/NB_WIDTH; a=rank%NB_WIDTH; }
        else if((rank-=NB_LZ*NB_WIDTH)<512*(NB_WIDTH-512)) { b=NB_LZ+rank/(NB_WIDTH-512); a=rank%(NB_WIDTH-512); if(a>=NB_LX) a+=512; }
        else { rank-=512*(NB_WIDTH-512); b=NB_LZ+512+rank/NB_WIDTH; a=rank%NB_WIDTH; }
    }
    *x=NB_X0+4*a; *z=4*b; return 1;
}
#endif
