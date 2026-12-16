/* Detached profile, NOT registered in game. */
#ifndef AF_PROFILE_DATA_H
#define AF_PROFILE_DATA_H
#include "governor.h"
struct AfPlacement { unsigned short x,y,radius,transition,flag,song,rgb; unsigned char kind,layer,trigger,phases,intensity; const char *event,*actor; };
#define AF_PROFILE_COUNT 14
#define AF_PROFILE_MAP_ROW 280
static const unsigned short afBudget[6] = {16,96,16,1,1,80};
static const struct AfDemand afDemands[AF_PROFILE_COUNT ? AF_PROFILE_COUNT : 1] = {
  {4,50,0,{1,2,0,0,0,3}}, /* dust-reaction-preview */
  {4,50,0,{1,2,0,0,0,3}}, /* evening-fireflies-preview */
  {1,30,0,{0,0,0,0,1,3}}, /* fountain-sound-candidate */
  {1,60,0,{1,2,0,0,0,3}}, /* market-lantern-preview */
  {1,70,0,{1,2,0,0,0,3}}, /* market-worldstate-preview */
  {3,50,0,{1,2,0,0,0,3}}, /* roof-smoke-preview */
  {1,85,0,{1,2,0,0,0,3}}, /* square-candle-cue */
  {1,50,0,{1,2,0,0,0,3}}, /* water-reaction-preview */
  {1,90,0,{0,0,1,0,0,3}}, /* window-1 */
  {1,90,0,{0,0,1,0,0,3}}, /* window-2 */
  {1,90,0,{0,0,1,0,0,3}}, /* window-3 */
  {1,90,0,{0,0,1,0,0,3}}, /* window-4 */
  {1,90,0,{0,0,1,0,0,3}}, /* window-5 */
  {1,90,0,{0,0,1,0,0,3}}, /* window-6 */
};
static const struct AfPlacement afPlacements[AF_PROFILE_COUNT ? AF_PROFILE_COUNT : 1] = {
  {280,328,16,120,65535,65535,12887,6,0,5,15,112,"",""}, /* dust-reaction-preview */
  {300,328,30,120,65535,65535,12095,8,1,0,12,112,"",""}, /* evening-fireflies-preview */
  {320,320,48,120,65535,170,12095,27,3,0,15,112,"",""}, /* fountain-sound-candidate */
  {290,300,18,120,65535,65535,12095,13,1,0,12,112,"",""}, /* market-lantern-preview */
  {280,328,15,120,0xb9d,65535,12095,20,1,4,15,112,"",""}, /* market-worldstate-preview */
  {285,256,20,120,65535,65535,21140,26,1,0,15,112,"",""}, /* roof-smoke-preview */
  {248,120,18,120,65535,65535,12095,13,1,2,15,112,"Northroad_CaerVarethSquareExchange",""}, /* square-candle-cue */
  {320,320,16,120,65535,65535,27340,23,0,6,15,112,"",""}, /* water-reaction-preview */
  {287,269,5,120,65535,65535,12095,30,2,0,13,112,"",""}, /* window-1 */
  {496,285,5,120,65535,65535,12095,30,2,0,13,112,"",""}, /* window-2 */
  {608,285,5,120,65535,65535,12095,30,2,0,13,112,"",""}, /* window-3 */
  {224,493,5,120,65535,65535,12095,30,2,0,13,112,"",""}, /* window-4 */
  {511,493,5,120,65535,65535,12095,30,2,0,13,112,"",""}, /* window-5 */
  {63,509,5,120,65535,65535,12095,30,2,0,13,112,"",""}, /* window-6 */
};
#endif
