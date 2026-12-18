#ifndef ASHFALL_ATMOSPHERE_GOVERNOR_H
#define ASHFALL_ATMOSPHERE_GOVERNOR_H
/* Detached fixed-capacity allocator. No game state, dynamic allocation, OAM,
 * palettes, sound engine, IRQ or frame-counter writes. Runtime integration must
 * supply measured safe incremental budgets and pre-filter visibility/conditions.
 * Order: descending priority, ascending stable ID (compiled plan order).
 * Work units are an estimate, never a measured CPU-cycle budget. */
#define AF_RESOURCE_COUNT 6
#define AF_MAX_EFFECTS 64
struct AfDemand { unsigned char count, priority, eligible; unsigned short cost[AF_RESOURCE_COUNT]; };
struct AfAllocation { unsigned char granted[AF_MAX_EFFECTS]; unsigned short remaining[AF_RESOURCE_COUNT]; };
static int AfAllocate(const struct AfDemand *effects, unsigned n, const unsigned short *budget,
                      unsigned load, unsigned ambientOwner, struct AfAllocation *out) {
  unsigned i,j,k,best,c,used[AF_MAX_EFFECTS];
  if(n>AF_MAX_EFFECTS || load>2 || ambientOwner>1) return 0;
  for(k=0;k<AF_RESOURCE_COUNT;k++) out->remaining[k]=ambientOwner ? (load==0?budget[k]:(load==1?budget[k]/2:0)):0;
  for(i=0;i<AF_MAX_EFFECTS;i++){out->granted[i]=0;used[i]=0;}
  for(i=0;i<n;i++){
    best=n;
    for(j=0;j<n;j++) if(!used[j] && effects[j].eligible && (best==n || effects[j].priority>effects[best].priority)) best=j;
    if(best==n) break;
    used[best]=1;
    c=effects[best].count;
    if(!ambientOwner || load==2) c=0;
    for(k=0;k<AF_RESOURCE_COUNT;k++) if(effects[best].cost[k] && c>out->remaining[k]/effects[best].cost[k]) c=out->remaining[k]/effects[best].cost[k];
    out->granted[best]=(unsigned char)c;
    for(k=0;k<AF_RESOURCE_COUNT;k++) out->remaining[k]-=(unsigned short)(c*effects[best].cost[k]);
  }
  return 1;
}
/* 0..255 intensity, smoothstep in fixed point. */
static unsigned AfTransition(unsigned a,unsigned b,unsigned t,unsigned duration){
  unsigned q,w;
  if(!duration || t>=duration) return b;
  q=t*256u/duration; w=q*q*(768u-2u*q)/65536u;
  return (a*(256u-w)+b*w+128u)/256u;
}
#endif
