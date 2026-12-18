/* Detached profile, NOT registered in game. */
#ifndef AF_PROFILE_DATA_H
#define AF_PROFILE_DATA_H
#include "governor.h"
struct AfPlacement { unsigned short x,y,radius,transition,flag,song,rgb; unsigned char kind,layer,trigger,phases,intensity; const char *event,*actor; };
#define AF_PROFILE_COUNT 4
#define AF_PROFILE_MAP_ROW 255
static const unsigned short afBudget[6] = {16,96,16,1,1,80};
static const struct AfDemand afDemands[AF_PROFILE_COUNT ? AF_PROFILE_COUNT : 1] = {
  {1,90,0,{1,2,0,0,0,3}}, /* lens-shaft-preview */
  {1,75,0,{1,2,0,0,0,3}}, /* machine-preview */
  {3,50,0,{1,2,0,0,0,3}}, /* optical-dust-preview */
  {3,50,0,{1,2,0,0,0,3}}, /* psynergy-reaction-preview */
};
static const struct AfPlacement afPlacements[AF_PROFILE_COUNT ? AF_PROFILE_COUNT : 1] = {
  {352,208,40,120,0xcea,65535,12095,15,1,4,16,112,"",""}, /* lens-shaft-preview */
  {352,256,15,120,65535,65535,27403,16,1,0,16,112,"",""}, /* machine-preview */
  {352,160,32,120,65535,65535,15066,6,0,0,16,112,"",""}, /* optical-dust-preview */
  {352,256,24,120,65535,65535,32526,19,1,3,16,112,"",""}, /* psynergy-reaction-preview */
};
#endif
