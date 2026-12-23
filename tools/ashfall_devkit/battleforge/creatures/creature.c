#include <math.h>
#include <stdio.h>
#include <stdlib.h>
typedef struct{float x,y,z;}V; static V v(float x,float y,float z){V r={x,y,z};return r;}
static V add(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);} static V sub(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);} static V mul(V a,float s){return v(a.x*s,a.y*s,a.z*s);}
static float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;} static float len(V a){return sqrtf(dot(a,a));} static V nrm(V a){float l=len(a);return mul(a,1/(l>1e-6f?l:1));}
static V cross(V a,V b){return v(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static float cl(float x,float a,float b){return x<a?a:x>b?b:x;} static float mx(float a,float b){return a>b?a:b;}
static float D;static int M; static void U(float d,int m){if(d<D){D=d;M=m;}}
static float sm(float a,float b,float k){float h=cl(.5f+.5f*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h);}
static float ell(V p,V c,V r){p=sub(p,c);V a=v(p.x/r.x,p.y/r.y,p.z/r.z),b=v(a.x/r.x,a.y/r.y,a.z/r.z);float k0=len(a),k1=len(b);return k1<1e-6f?-r.x:k0*(k0-1)/k1;}
static float cap(V p,V a,V b,float r0,float r1){V pa=sub(p,a),ba=sub(b,a);float h=cl(dot(pa,ba)/dot(ba,ba),0,1);return (len(sub(pa,mul(ba,h)))-(r0+(r1-r0)*h))*.8f;}
/* a six-sided crystal from a to b, widest at w of its length */
static float cry(V p,V a,V b,float r,float w){V ax=sub(b,a);float L=len(ax);ax=mul(ax,1/L);V up=fabsf(ax.y)<.9f?v(0,1,0):v(1,0,0);V s=nrm(cross(up,ax)),t=cross(ax,s);V q=sub(p,a);float h=dot(q,ax),x=dot(q,s),y=dot(q,t);
 float rh=mx(fabsf(x),mx(fabsf(.5f*x+.866f*y),fabsf(.5f*x-.866f*y)));float u=h/L;float wd=r*(u<w?u/w:(1-u)/(1-w));if(wd<0)wd=wd*3;wd=wd>r*.82f?r*.82f:wd;return (rh-wd)*.5f;}
static float T; static int K;
static V rx(V p,float a){float c=cosf(a),s=sinf(a);return v(p.x,c*p.y-s*p.z,s*p.y+c*p.z);}
static void shard(V p){ /* 1 a piece of the crystal roof that fell and got up. mats: 1 crystal 2 dark crystal 3 core 4 stone */
 float b=.04f*sinf(T); p.y-=b;
 U(ell(p,v(0,1.05f,.12f),v(.17f,.17f,.17f)),3);
 U(cry(p,v(0,.55f,-.02f),v(0,1.95f,-.16f),.36f,.45f),1); U(cry(p,v(-.02f,.8f,-.1f),v(-.42f,1.95f,-.25f),.2f,.35f),2); U(cry(p,v(.05f,.8f,-.1f),v(.44f,1.8f,-.25f),.19f,.35f),2);
 U(cry(p,v(-.3f,.75f,.0f),v(-.12f,1.55f,.1f),.15f,.5f),1); U(cry(p,v(.3f,.75f,.0f),v(.13f,1.5f,.12f),.15f,.5f),1);
 U(cry(p,v(-.3f,1.45f,0),v(-.86f,1.22f+b,.06f),.2f,.35f),1); U(cry(p,v(.3f,1.45f,0),v(.86f,1.22f+b,.06f),.2f,.35f),1);
 U(cry(p,v(-.78f,1.2f,.05f),v(-.9f,.2f+b*2,.42f),.24f,.62f),2); U(cry(p,v(.78f,1.2f,.05f),v(.92f,.25f+b*2,.42f),.24f,.62f),2);
 U(cry(p,v(-.88f,.5f,.3f),v(-1.f,.0f+b*2,.62f),.12f,.3f),1); U(cry(p,v(.9f,.55f,.3f),v(1.02f,.05f+b*2,.62f),.12f,.3f),1);
 p.y+=b; U(cry(p,v(-.12f,.85f,0),v(-.36f,-.05f,.08f),.2f,.55f),2); U(cry(p,v(.12f,.85f,0),v(.36f,-.05f,.08f),.2f,.55f),2);
 U(cry(p,v(-.36f,.2f,-.05f),v(-.4f,-.03f,.42f),.15f,.4f),1); U(cry(p,v(.36f,.2f,-.05f),v(.4f,-.03f,.42f),.15f,.4f),1);}
static void lamp(V p){ /* 2 one who keeps a light for the dead. 5 cloak 6 lining 7 dark 8 eye 9 bone 10 wood 3 flame 11 metal */
 float sw=.05f*sinf(T); V q=p; q.x-=sw*(1.2f-p.y)*.4f; float a=atan2f(q.x,q.z),R=sqrtf(q.x*q.x+q.z*q.z);
 float r=.13f+.5f*powf(cl((1.62f-q.y)/1.62f,0,1),.75f); r*=1+.09f*sinf(a*9+q.y*2)*cl(1.5f-q.y,0,1);
 float hem=.05f*sinf(a*7+T); float c=mx((R-r)*.55f,mx(-(q.y-.04f-hem),q.y-1.62f)); 
 float cape=ell(q,v(0,1.36f,-.02f),v(.44f,.22f,.3f)); c=sm(c,cape,.1f); 
 float hood=ell(q,v(0,1.68f,-.02f),v(.27f,.34f,.29f)); hood=sm(hood,cap(q,v(0,1.9f,-.1f),v(0,2.02f,-.42f),.13f,.03f),.12f); c=sm(c,hood,.08f);
 float hole=ell(q,v(0,1.64f,.24f),v(.17f,.23f,.2f)); if(-hole>c)c=-hole; U(c,5);
 U(ell(q,v(0,1.64f,.04f),v(.2f,.24f,.16f)),7); U(ell(q,v(-.075f,1.69f,.2f),v(.04f,.028f,.03f)),8); U(ell(q,v(.075f,1.69f,.2f),v(.04f,.028f,.03f)),8);
 float trim=fabsf(q.y-.13f-hem)<.035f&&c<.05f?c-.012f:9; U(trim,6);
 U(cap(q,v(-.36f,1.36f,.05f),v(-.52f,1.02f,.4f),.13f,.17f),5); U(cap(q,v(.36f,1.36f,.05f),v(.6f,1.12f,.42f),.13f,.18f),5);
 U(ell(q,v(.63f,1.1f,.55f),v(.07f,.08f,.07f)),9); U(ell(q,v(-.54f,.98f,.53f),v(.08f,.06f,.09f)),9);
 for(int i=0;i<3;i++)U(cap(q,v(-.6f+.06f*i,.97f,.58f),v(-.62f+.07f*i,.84f,.72f),.025f,.012f),9);
 V s0=v(.66f,.02f,.6f),s1=v(.62f,2.0f,.5f); U(cap(q,s0,s1,.04f,.035f),10); U(cap(q,s1,v(.78f,2.12f,.62f),.035f,.03f),10); U(cap(q,v(.78f,2.12f,.62f),v(.93f,1.98f,.72f),.03f,.025f),10);
 V l=v(.95f+sw,1.68f,.74f); U(cap(q,v(.93f,1.98f,.72f),add(l,v(0,.2f,0)),.012f,.012f),11); U(ell(q,l,v(.1f,.13f,.1f)),3);
 U(cap(q,add(l,v(0,.15f,0)),add(l,v(0,.22f,0)),.12f,.02f),11); U(cap(q,add(l,v(0,-.17f,0)),add(l,v(0,-.14f,0)),.09f,.11f),11);
 for(int i=0;i<4;i++){float g=i*1.57f+.6f;U(cap(q,add(l,v(.115f*cosf(g),-.14f,.115f*sinf(g))),add(l,v(.115f*cosf(g),.15f,.115f*sinf(g))),.016f,.016f),11);}}
static void maw(V p){ /* 3 what eats the ground from below. 12 hide 13 belly 14 gum 7 throat 9 teeth 4 stone 1 crystal */
 float w=.05f*sinf(T); V c[9]; for(int i=0;i<9;i++){float u=i/8.f; c[i]=v(.05f*sinf(u*3)+w*u,.0f+1.62f*sinf(u*1.75f),-.62f+1.05f*u*u+.1f*u);} 
 for(int i=0;i<8;i++){float r=.36f+.1f*sinf(i*.45f); V m=mul(add(c[i],c[i+1]),.5f); V ax=nrm(sub(c[i+1],c[i])); V q=sub(p,m); float h=dot(q,ax); V rr=sub(q,mul(ax,h)); float R=len(rr); 
  float d=sqrtf((R/r)*(R/r)+(h/.185f)*(h/.185f)); float e=(d-1)*.15f; V f=nrm(cross(ax,v(1,0,0))); U(e,dot(nrm(rr),f)>.45f?12:dot(nrm(rr),f)<-.35f?13:12);
  if(i<7){V o=add(m,mul(f,r*.85f)); U(cry(p,o,add(o,add(mul(f,.34f),mul(ax,-.1f))),.09f,.25f),1);}
  if(i<7)for(int s=-1;s<2;s+=2){V o=add(m,v(s*r*.8f,0,0)); U(cry(p,add(o,mul(f,.12f)),add(add(o,mul(f,.25f)),v(s*.2f,0,0)),.06f,.25f),2);}}
 V hd=c[8]; V ax=nrm(v(w*.5f,-.38f,1)); hd=add(hd,mul(ax,.1f)); V q=sub(p,hd); float h=dot(q,ax); V rr=sub(q,mul(ax,h)); float R=len(rr); V s=v(1,0,0),t=cross(ax,s); float a=atan2f(dot(rr,t),dot(rr,s));
 float o=.42f+.16f*h; float sh=mx(fabsf(h)-.24f,R-o)*.7f; float in=(R-(.33f+.2f*h))*.7f; float k=mx(sh,-mx(in,-(h+.12f)));  U(k,R<o-.035f?14:12);
 U(mx(R-.36f,fabsf(h+.1f)-.03f)*.8f,7);
 for(int ring=0;ring<2;ring++){int n=ring?8:11;for(int i=0;i<n;i++){float g=6.2832f*(i+.5f*ring)/n;V d=add(mul(s,cosf(g)),mul(t,sinf(g)));float r0=ring?.33f:.42f,z=ring?.06f:.23f;V b=add(hd,add(mul(d,r0),mul(ax,z)));V e=add(b,add(mul(d,ring?-.17f:-.15f),mul(ax,ring?.05f:.17f)));U(cap(p,b,e,.05f,.006f),9);}}
 (void)a;
 for(int s2=-1;s2<2;s2+=2)for(int i=0;i<2;i++){V b=add(hd,v(s2*(.22f+.12f*i),.36f-.12f*i,.0f)); U(ell(p,b,v(.055f,.055f,.055f)),3);}
 for(int i=0;i<11;i++){float g=i*.571f;float r=.52f+.09f*sinf(i*2.3f);V b=v(r*cosf(g),.0f,-.6f+r*.8f*sinf(g));float z=.13f+.06f*sinf(i*5.1f);U(cry(p,sub(b,v(0,.1f,0)),add(b,v(.1f*cosf(g),z*1.6f,.1f*sinf(g))),z,.4f),4);}}
static float map(V p){D=1e9;M=0;K==1?shard(p):K==2?lamp(p):maw(p);return D;}
static float C[15][4][3]={{{0}},
{{40,16,88},{112,64,184},{184,152,240},{248,240,255}},{{20,8,56},{64,32,128},{120,88,200},{216,192,248}},{{232,120,40},{255,200,80},{255,240,160},{255,255,240}},{{24,20,32},{72,64,88},{128,120,144},{192,184,200}},
{{16,12,40},{44,36,88},{88,72,144},{160,144,208}},{{80,48,16},{160,104,32},{224,176,72},{255,232,160}},{{4,2,12},{8,4,20},{16,10,32},{24,16,44}},{{160,232,255},{200,248,255},{232,255,255},{255,255,255}},
{{72,64,72},{152,136,136},{216,200,184},{255,248,232}},{{32,16,16},{80,48,32},{136,88,56},{192,144,96}},{{40,32,24},{120,88,40},{200,160,72},{255,240,176}},
{{16,28,40},{40,72,88},{80,128,136},{160,208,200}},{{64,48,56},{136,104,104},{200,168,152},{240,224,200}},{{64,8,32},{136,24,56},{200,64,88},{248,144,144}}};
int main(int c,char**g){K=atoi(g[1]);float yaw=atof(g[2]);T=atof(g[3]);float sc=c>4?atof(g[4]):1.12f;float cy=c>5?atof(g[5]):1.02f;const int S=6,N=64;
 float pitch=.24f;for(int y=0;y<N;y++)for(int x=0;x<N;x++){float col[3]={0};int hit=0;for(int j=0;j<S;j++)for(int i=0;i<S;i++){
  float px=((x+(i+.5f)/S)/N*2-1)*sc,py=(1-(y+(j+.5f)/S)/N*2)*sc; float cp=cosf(pitch),sp=sinf(pitch),cw=cosf(yaw),sw=sinf(yaw);
  #define RO(q) v(cw*(q).x-sw*(cp*(q).z-sp*(q).y),0,0)
  V o0=v(px,py,4),d0=v(0,0,-1);V a=v(o0.x,cp*o0.y+sp*o0.z,-sp*o0.y+cp*o0.z),b=v(0,cp*d0.y+sp*d0.z,cp*d0.z-sp*d0.y);
  V o=v(cw*a.x-sw*a.z,a.y+cy,sw*a.x+cw*a.z),d=v(-sw*b.z,b.y,cw*b.z);
  float t=0;int ok=0;for(int k=0;k<220&&t<8;k++){float h=map(add(o,mul(d,t)));if(h<.002f){ok=1;break;}t+=h*.75f;}
  if(!ok)continue;hit++;V p=add(o,mul(d,t));map(p);int m=M;float e=.004f;V n=nrm(v(map(add(p,v(e,0,0)))-map(sub(p,v(e,0,0))),map(add(p,v(0,e,0)))-map(sub(p,v(0,e,0))),map(add(p,v(0,0,e)))-map(sub(p,v(0,0,e)))));
  V R=v(cw,0,sw),Uu=v(0,1,0),F=mul(d,-1);V L=nrm(add(add(mul(R,-.55f),mul(Uu,.8f)),mul(F,.6f)));float nl=mx(dot(n,L),0),nv=mx(dot(n,F),0);
  float ao=1;for(int k=1;k<4;k++){float q=.06f*k;ao-=.55f*mx(0,q-map(add(p,mul(n,q))))/q*.45f;} float sd=1;for(float q=.04f;q<1;q+=.05f){if(map(add(p,mul(L,q)))<.004f){sd=.45f;break;}}
  float s=.16f+.72f*nl*sd+.14f*nv; s*=cl(ao,.45f,1); V H=nrm(add(L,F));float spc=powf(mx(dot(n,H),0),m==1||m==2?18:30);
  if(m==1||m==2)s+=.45f*spc+.25f*powf(1-nv,2);else if(m==12||m==11||m==14)s+=.35f*spc; if(m==3||m==8)s=.55f+.45f*nv; if(m!=3&&m!=8&&m!=1)s*=.55f+.45f*cl(nv*2.2f,0,1);
  s=cl(s,0,1)*3;int q=s>=3?2:(int)s;float f=s-q;for(int k=0;k<3;k++)col[k]+=C[m][q][k]*(1-f)+C[m][q+1][k]*f;}
  unsigned char out[4]={0,0,0,0};if(hit*2>S*S){for(int k=0;k<3;k++)out[k]=col[k]/hit;out[3]=255;}fwrite(out,1,4,stdout);}
 return 0;}
