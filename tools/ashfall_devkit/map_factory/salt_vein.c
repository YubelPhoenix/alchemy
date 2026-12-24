/* Which square of the source goes on each square of the plan: annealed, neighbours judged by how the source itself continues. */
#include <stdlib.h>
#include <math.h>
static unsigned long long s_; static double rnd(void){ s_^=s_<<13; s_^=s_>>7; s_^=s_<<17; return (s_>>11)*(1.0/9007199254740992.0); }
/* cost[H*W][K], fr[K][K] this|its right neighbour, fd[K][K] this|its lower neighbour */
double solve(int H,int W,int K,const float*cost,const float*fr,const float*fd,int*pick,int sweeps,double t0,unsigned long long seed){
  s_=seed*2654435761ULL+88172645463325252ULL; float*e=malloc(K*sizeof*e); int n=H*W;
  for(int i=0;i<n;i++){ int b=0; for(int k=1;k<K;k++) if(cost[(long)i*K+k]<cost[(long)i*K+b]) b=k; pick[i]=b; }
  for(int it=0;it<sweeps;it++){ double t=it<sweeps*8/10? t0*pow(0.02,(double)it/(sweeps*8/10)) : 0;
    for(int z=0;z<H;z++) for(int x=0;x<W;x++){ int i=z*W+x; const float*c=cost+(long)i*K; for(int k=0;k<K;k++) e[k]=c[k];
      if(x) { const float*f=fr+(long)pick[i-1]*K; for(int k=0;k<K;k++) e[k]+=f[k]; }
      if(z) { const float*f=fd+(long)pick[i-W]*K; for(int k=0;k<K;k++) e[k]+=f[k]; }
      if(x+1<W) { int j=pick[i+1]; for(int k=0;k<K;k++) e[k]+=fr[(long)k*K+j]; }
      if(z+1<H) { int j=pick[i+W]; for(int k=0;k<K;k++) e[k]+=fd[(long)k*K+j]; }
      int b=0; double bv=1e30; for(int k=0;k<K;k++){ double v=e[k]; if(t>0&&v<bv+t*12) v-=t*-log(rnd()+1e-12)*1.0; if(v<bv){bv=v;b=k;} } pick[i]=b; } }
  double tot=0; for(int z=0;z<H;z++) for(int x=0;x<W;x++){ int i=z*W+x; tot+=cost[(long)i*K+pick[i]]; if(x+1<W) tot+=fr[(long)pick[i]*K+pick[i+1]]; if(z+1<H) tot+=fd[(long)pick[i]*K+pick[i+W]]; }
  free(e); return tot; }
