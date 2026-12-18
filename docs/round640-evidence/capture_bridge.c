/* Diagnostic capture adapter: calls the unmodified mGBA 0.10.5 AppImage core.
 * These offsets are specific to the recovered x64 AppImage binary. No game memory writes.
 * Replaces only the frontend main in this isolated process. */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <stdbool.h>
#include <fcntl.h>
#include <unistd.h>
#include <string.h>
static char *base;
#define FN(addr, type) ((type)(base+(addr)))
#define SYM(name,type) ((type)dlsym(RTLD_DEFAULT,name))
static int capture(int argc,char **argv,char **env){
 if(argc!=7){fprintf(stderr,"usage: app ROM SAVE timeline frames rawvideo pcm\n");return 2;}
 void*(*create)(void)=SYM("GBACoreCreate",void*(*)(void));
 if(!create)return 3;
 base=(char*)create-0x6baa20;
 void *c=create();
 if(!FN(0x6b9e60,bool(*)(void*))(c))return 4;
 SYM("mCoreInitConfig",void(*)(void*,const char*))(c,NULL);
 SYM("mCoreConfigSetDefaultIntValue",void(*)(void*,const char*,int))((char*)c+0x1080,"volume",256);
 /* mGBA's frontend options: unmuted, unity master volume. */
 *(int*)((char*)c+0x12a8)=256; *((char*)c+0x12ac)=0;
 unsigned w=0,h=0;FN(0x6b86b0,void(*)(void*,unsigned*,unsigned*))(c,&w,&h);
 fprintf(stderr,"dimensions %u %u\n",w,h); if(w!=240||h!=160)return 5;
 uint32_t *pixels=calloc(w*h,4); FN(0x6b8c80,void(*)(void*,uint32_t*,size_t))(c,pixels,w);
 FN(0x6b98d0,void(*)(void*,size_t))(c,2048);
 if(!SYM("mCoreLoadFile",bool(*)(void*,const char*))(c,argv[1]))return 6;
 void *save=SYM("VFileOpen",void*(*)(const char*,int))(argv[2],O_CREAT|O_RDWR);
 if(!save||!FN(0x6b9870,bool(*)(void*,void*))(c,save))return 7;
 FN(0x6b9390,void(*)(void*))(c);
 void *bl[2];for(int i=0;i<2;i++){bl[i]=FN(0x6b8720,void*(*)(void*,int))(c,i);SYM("blip_set_rates",void(*)(void*,double,double))(bl[i],16777216.0,48000.0);}
 FILE *t=fopen(argv[3],"r"),*v=fopen(argv[5],"wb"),*a=fopen(argv[6],"wb");if(!t||!v||!a)return 8;
 int at=-1,mask=0;int more=fscanf(t,"%d %d",&at,&mask)==2;int n=atoi(argv[4]);unsigned char rgb[240*160*3];short pcm[4096];long samples=0;unsigned char frame_hash_buffer[3];
 for(int f=0;f<n;f++){
  while(more&&at==f){FN(0x6b9290,void(*)(void*,uint32_t))(c,mask);more=fscanf(t,"%d %d",&at,&mask)==2;}
  FN(0x6b92f0,void(*)(void*))(c);
  for(unsigned i=0;i<w*h;i++){uint32_t p=pixels[i];rgb[3*i]=p&255;rgb[3*i+1]=(p>>8)&255;rgb[3*i+2]=(p>>16)&255;}
  fwrite(rgb,1,w*h*3,v);
  int x=SYM("blip_samples_avail",int(*)(void*))(bl[0]);int y=SYM("blip_samples_avail",int(*)(void*))(bl[1]);
  if(x!=y||x>2048){fprintf(stderr,"audio channel mismatch %d %d at %d\n",x,y,f);return 9;}
  if(x){for(int i=0;i<2;i++){int got=SYM("blip_read_samples",int(*)(void*,short*,int,int))(bl[i],pcm+i,x,1);if(got!=x)return 10;}fwrite(pcm,4,x,a);samples+=x;}
  if((f+1)%1000==0)fprintf(stderr,"frames %d stereo samples %ld\n",f+1,samples);
 }
 fclose(t);fclose(v);fclose(a);fprintf(stderr,"done frames %d samples %ld\n",n,samples);
 FN(0x6b9dd0,void(*)(void*))(c);free(pixels);return 0;
}
int __libc_start_main(int (*mainfn)(int,char**,char**),int argc,char**argv,void(*init)(void),void(*fini)(void),void(*rtld_fini)(void),void*stack_end){
 typedef int (*start_t)(int(*)(int,char**,char**),int,char**,void(*)(void),void(*)(void),void(*)(void),void*);
 start_t start=(start_t)dlsym(RTLD_NEXT,"__libc_start_main");
 return start(capture,argc,argv,init,fini,rtld_fini,stack_end);
}
