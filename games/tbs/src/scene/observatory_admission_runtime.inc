/* Native, local admission guard. Called only at a real spawn opportunity,
 * after scene/clock/UI/cadence/proximity and duplicate checks. No global
 * allocator or hardware writes. Preserve emergency capacity for gameplay. */
#include "graphics/vram_cache.h"
#include "system/system.h"
#include "observatory_admission.inc"
static volatile u16 sObservatoryAdmissionAttempts[OBS_ADMIT_COUNT];
static volatile u16 sObservatoryAdmissionDeferrals[OBS_ADMIT_COUNT];
static
#if defined(__GNUC__) && __GNUC__ >= 3
__attribute__((noinline))
#endif
s32 Observatory_CanSpawn(unsigned effect, unsigned actors) {
    unsigned i, sprites=0, animations=0, entries=0, blocks=0, run=0, longest=0;
    struct SpriteAnim *anims=gSpriteAnims[0];
    s32 allowed=0;
    if (effect>=OBS_ADMIT_COUNT) return 0;
    sObservatoryAdmissionAttempts[effect]++;
    if (gSprites && anims && actors>OBS_ADMIT_ACTOR_RESERVE) {
        for (i=0;i<64;i++) {
            if (!gSprites[i].width) sprites++;
            if (!anims[i].kind) animations++;
        }
        for (i=0;i<VRAM_CACHE_ENTRY_COUNT;i++)
            if (gVramCacheEntries[i].offset==VRAM_CACHE_OFFSET_FREE) entries++;
        for (i=0;i<VRAM_BLOCK_COUNT;i++) {
            if (gVramCacheBlockOwners[i]==VRAM_BLOCK_OWNER_FREE) {
                blocks++;run++;
                if (run>longest) longest=run;
            } else run=0;
        }
        allowed=ObservatoryAdmissionAllows(effect,actors,sprites,animations,entries,blocks,longest);
    }
    if (!allowed) sObservatoryAdmissionDeferrals[effect]++;
    return allowed;
}
