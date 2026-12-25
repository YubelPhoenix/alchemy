/* The Broken Seal, all six editions. Object order is objects.tsv: the build
   writes each place's objects for the edition it links into <place>.ld.
   Camelot's far-call banks start at addresses each edition chose; the
   build names the edition with --defsym TBS_EDITION_<LANG>=1. An address is
   written once for the editions that share it, and the last address of each
   placement is that of the editions it does not name: English and Italian,
   and Japanese with them at the first two. Most of German's bank starts fall
   on 256-byte steps, the other editions' on 2 or 4 KB ones. */
OUTPUT_ARCH(arm)
ENTRY(System_Entry)
INCLUDE "games/tbs/constants.ld"

ASSERT(DEFINED(TBS_EDITION_JA) + DEFINED(TBS_EDITION_EN) + DEFINED(TBS_EDITION_DE)
     + DEFINED(TBS_EDITION_ES) + DEFINED(TBS_EDITION_FR) + DEFINED(TBS_EDITION_IT) == 1,
       "link one edition: --defsym TBS_EDITION_<LANG>=1")

MEMORY
{
    EWRAM (rwx) : ORIGIN = 0x2000000, LENGTH = 256K
    IWRAM (rwx) : ORIGIN = 0x3000000, LENGTH = 32K
    ROM    (rx) : ORIGIN = 0x8000000, LENGTH = 32M
}

SECTIONS
{
    ewram (NOLOAD) :
    {
        INCLUDE "ewram.ld"
    } > EWRAM
    .rom_start :
    {
        INCLUDE "rom_start.ld"
    } > ROM
    .iwram_runtime :
    {
        INCLUDE "iwram_runtime.ld"
    } > IWRAM AT>ROM
    iwram (NOLOAD) :
    {
        INCLUDE "iwram.ld"
    } > IWRAM
    .rom_main :
    {
        INCLUDE "rom_main_00.ld"
        . = ABSOLUTE(DEFINED(TBS_EDITION_DE) || DEFINED(TBS_EDITION_ES) || DEFINED(TBS_EDITION_FR) ? 0x08008800 :
                                                                                                     0x08009000);
        INCLUDE "rom_main_01.ld"
        /* 25 Dec 2026: the map tables (field/maps.c, world_map_resources.c)
           had 432 bytes left on 21 Dec and the Last and Lower Quays used them;
           the stand-in compiler's link now stops 4 bytes short. Borrow 0x100
           from bank 02, which has about 170 KB free at its end (EN only).
           The official build reports each bank's room (bank_headroom.py). */
        . = ABSOLUTE(DEFINED(TBS_EDITION_DE)                            ? 0x08013d00 :
                     DEFINED(TBS_EDITION_ES) || DEFINED(TBS_EDITION_FR) ? 0x08014000 :
                     DEFINED(TBS_EDITION_EN)                            ? 0x08015100 :
                                                                          0x08015000);
        INCLUDE "rom_main_02.ld"
        . = ABSOLUTE(DEFINED(TBS_EDITION_JA)                            ? 0x0806d000 :
                     DEFINED(TBS_EDITION_DE)                            ? 0x0807ae00 :
                     DEFINED(TBS_EDITION_ES) || DEFINED(TBS_EDITION_FR) ? 0x0807c000 :
                     DEFINED(TBS_EDITION_EN)                            ? 0x08077700 :
                                                                          0x08077000);
        INCLUDE "rom_main_03.ld"
        /* Pass 459 live battle lighting pilot: reserve 0x20 more for
           the shared lighting code; the opt-in link has 0x18 free here. */
        . = ABSOLUTE(DEFINED(TBS_EDITION_JA)                            ? 0x08081000 :
                     DEFINED(TBS_EDITION_DE)                            ? 0x0808d600 :
                     DEFINED(TBS_EDITION_ES) || DEFINED(TBS_EDITION_FR) ? 0x0808f000 :
                     DEFINED(TBS_EDITION_EN)                            ? 0x0808a020 :
                                                                          0x0808a000);
        INCLUDE "rom_main_04.ld"
        /* Experimental EN maritime chart: borrow 0x600 from the following
           menu bank padding. Pass 459 R48: four Nythera facility scene
           rows and area names exceed 04 by 0x38; reserve another 0x80
           from measured menu padding. All linked symbols and overlays
           are regenerated; other editions unchanged. Round 166 native link
           reached 0x080a1684 after added shop data: reserve 0x40 more
           for bank 04; validate remaining bank 05 and overlay headroom.
           Round 239: two Hollow Crown scene rows bring the end to
           0x080a1744; reserve another 0x40 from menu padding (EN only).
           R420 default-on lighting candidate: 0x40 overflow, test 0x80
           additional reservation against menu bank and native controls.
           R556: new scripted encounter reaches 0x080a1814; reserve
           0x20 from the measured 0x4ec menu padding (EN only).
           R558: encounter zone 127 reaches 0x080a1830; reserve
           another 0x20 from R557 menu padding of 0x4cc.
           R559: scoped Aja slot guard reaches 0x080a186c; reserve
           0x40 from measured R558 menu padding of 0x4ac.
           R562 Cistern Beast: bank 04 reaches 0x080a1888; reserve
           0x20 more from remaining menu padding (EN only).
           Another Vale's scene and music rows reach 0x080a18a4:
           reserve 0x20 more (EN only).
           R587 Varethia scene name overrides reach 0x080a19a4;
           reserve 0x100 from menu padding (EN only).
           R597 Jezera state selection reaches 0x080a19c4; reserve
           0x20 from measured 0x32c menu padding (EN only).
           Another Vale START isolation reaches 0x080a19f8. Use
           0x20 of the remaining 0x374 menu padding (EN only).
           Jezera and Nythera speaker rows reach 0x080a1a04.
           Use 0x20 of measured 0x2ec menu padding (EN only).
           R664 Captain Rusk's encounter zone reaches 0x080a1a38. Use
           0x20 of the remaining 0x2cc menu padding (EN only).
           Harbour Mercy's scene, name and map rows: 0x40 of the
           remaining 0x2ac menu padding (EN only).
           Speech windows that line up with their portrait reach
           0x080a1ad4: 0x60 of the remaining 0x26c (EN only).
           The monsters of Varethia (three zones, four scene rules,
           two backdrops) reach 0x080a1b70: 0xa0 of the remaining
           0x20c (EN only).
           Battles at sea (a zone, a backdrop, the ship's step count)
           reach 0x080a1be4: 0x80 of the remaining 0x16c (EN only).
           Nereth's own music and the steward's office reach 0x080a1c84:
           0x40 of the remaining 0xcc (EN only).
           Its battle music reaches 0x080a1cc8: 0x20 of the remaining
           0x8c (EN only).
           Bleakwatch, its rooms and its nine people: 0x60 of the
           remaining 0x6c (EN only).
           The Weighhouse and its nine people: 0x60 more, taken from the
           start of banks 05 and 06 alike (EN only). Mirehaven: 0x60 more. The Salt-Vein
           Catacombs: 0x40 more. The Ossuary: 0x20 more. Deep Berth and its twelve people: 0x80 more, and 0xa0 of bank 06.
           The Drowned Reach's people: 05, 06 and 07 all start 0x200 later, out of 07's own room. */
        . = ABSOLUTE(DEFINED(TBS_EDITION_JA)                            ? 0x08098000 :
                     DEFINED(TBS_EDITION_DE)                            ? 0x080a3e00 :
                     DEFINED(TBS_EDITION_ES) || DEFINED(TBS_EDITION_FR) ? 0x080a5800 :
                     DEFINED(TBS_EDITION_EN)                            ? 0x080a2200 :
                                                                          0x080a1000);
        INCLUDE "rom_main_05.ld"
        . = ABSOLUTE(DEFINED(TBS_EDITION_JA)                            ? 0x080a7000 :
                     DEFINED(TBS_EDITION_DE)                            ? 0x080b2600 :
                     DEFINED(TBS_EDITION_ES) || DEFINED(TBS_EDITION_FR) ? 0x080b4000 :
                     DEFINED(TBS_EDITION_EN)                            ? 0x080b0700 : /* the menu padding above is spent: 0xe0 of bank 06's own */
                                                                          0x080b0000);
        INCLUDE "rom_main_06.ld"
        . = ABSOLUTE(DEFINED(TBS_EDITION_JA)                            ? 0x080ac000 :
                     DEFINED(TBS_EDITION_DE)                            ? 0x080b7600 :
                     DEFINED(TBS_EDITION_ES) || DEFINED(TBS_EDITION_FR) ? 0x080b9000 :
                     DEFINED(TBS_EDITION_EN)                            ? 0x080b5600 : /* the Djinn screen for nine: 0xc0 of bank 06 */
                                                                          0x080b5000);
        INCLUDE "rom_main_07.ld"
        /* Ashfall EN: expanded battle code exceeded the old bank by 0xa0.
           The last successful linker map had 0xf04 bytes of padding after
           rom_main_08. Borrow 0x400 from that padding; keep other editions
           and the following bank's original start unchanged.
           Pass 398: the battle bank had 0x44 bytes left (the diagnostic
           battle hooks overran it by 0x48) while rom_main_08 had 0xa68;
           borrow 0x600 more, leaving about 0x640 in each
           (tools/ci/bank_headroom.py).
           Pass 458: gate Ash AI exceeded 07 by 0xd0; parent bank 08
           had 0x468 bytes of measured symbol headroom. Borrow 0x200,
           EN only; regenerate and verify both banks and overlays. */
        . = ABSOLUTE(DEFINED(TBS_EDITION_JA)                            ? 0x080c0000 :
                     DEFINED(TBS_EDITION_DE)                            ? 0x080cae00 :
                     DEFINED(TBS_EDITION_ES) || DEFINED(TBS_EDITION_FR) ? 0x080cc800 :
                     DEFINED(TBS_EDITION_EN)                            ? 0x080c9c00 :
                                                                          0x080c9000);
        INCLUDE "rom_main_08.ld"
        /* R578 Vengeance: borrow 0x300 from measured 0x590 credits padding. */
        . = ABSOLUTE(DEFINED(TBS_EDITION_JA)                            ? 0x080e7000 :
                     DEFINED(TBS_EDITION_DE)                            ? 0x080f1600 :
                     DEFINED(TBS_EDITION_ES) || DEFINED(TBS_EDITION_FR) ? 0x080f3000 :
                     DEFINED(TBS_EDITION_EN)                            ? 0x080f0300 :
                                                                          0x080f0000);
        INCLUDE "rom_main_09.ld"
        . = ABSOLUTE(DEFINED(TBS_EDITION_JA)                            ? 0x080e9000 :
                     DEFINED(TBS_EDITION_DE)                            ? 0x080f3600 :
                     DEFINED(TBS_EDITION_ES) || DEFINED(TBS_EDITION_FR) ? 0x080f5000 :
                                                                          0x080f2000);
        INCLUDE "rom_main_10.ld"
        . = ABSOLUTE(DEFINED(TBS_EDITION_JA)                            ? 0x080eb000 :
                     DEFINED(TBS_EDITION_DE)                            ? 0x080f5600 :
                     DEFINED(TBS_EDITION_ES) || DEFINED(TBS_EDITION_FR) ? 0x080f7000 :
                                                                          0x080f4000);
        INCLUDE "rom_main_11.ld"
        . = ABSOLUTE(DEFINED(TBS_EDITION_JA)                            ? 0x080ed000 :
                     DEFINED(TBS_EDITION_DE)                            ? 0x080f7600 :
                     DEFINED(TBS_EDITION_ES) || DEFINED(TBS_EDITION_FR) ? 0x080f9000 :
                                                                          0x080f6000);
        INCLUDE "rom_main_12.ld"
        . = ABSOLUTE(DEFINED(TBS_EDITION_JA)                            ? 0x080f0000 :
                     DEFINED(TBS_EDITION_DE)                            ? 0x080f9e00 :
                     DEFINED(TBS_EDITION_ES) || DEFINED(TBS_EDITION_FR) ? 0x080fb800 :
                                                                          0x080f9000);
        INCLUDE "rom_main_13.ld"
    } > ROM
    .iwram_mixer 0x3007000 :
    {
        INCLUDE "iwram_mixer.ld"
    } > IWRAM AT>ROM
    iwram_high (NOLOAD) :
    {
        INCLUDE "iwram_high.ld"
    } > IWRAM
    .rom_tail :
    {
        INCLUDE "rom_tail_00.ld"
        . = ABSOLUTE(DEFINED(TBS_EDITION_JA)                            ? 0x0817c000 :
                     DEFINED(TBS_EDITION_DE)                            ? 0x08185e00 :
                     DEFINED(TBS_EDITION_ES) || DEFINED(TBS_EDITION_FR) ? 0x08187800 :
                                                                          0x08185000);
        INCLUDE "rom_tail_01.ld"
        . = ABSOLUTE(DEFINED(TBS_EDITION_JA)                            ? 0x08317000 :
                     DEFINED(TBS_EDITION_DE)                            ? 0x0831fe00 :
                     DEFINED(TBS_EDITION_ES) || DEFINED(TBS_EDITION_FR) ? 0x08321800 :
                     DEFINED(TBS_EDITION_EN)                            ? 0x08348000 :
                                                                          0x08320000);
        INCLUDE "rom_tail_02.ld"
        /* New sprites' frames that did not fit before 0x08320000 (layout.tsv
           "frames" rows), after everything else at the open end of the ROM.
           Word-aligned: the resource directory needs its frames and graphics on
           4-byte boundaries, whatever rom_tail_02 ends on (its length changed
           when the battle data moved there; check_resource_alignment.py). */
        . = ALIGN(4);
        INCLUDE "rom_tail_03.ld"
    } > ROM
    IwramRuntime_Rom = LOADADDR(.iwram_runtime);
    SoundMainRAM_Rom = LOADADDR(.iwram_mixer) + 1;
    Mixer_CallViaR3Rom = LOADADDR(.iwram_mixer) + (Mixer_CallViaR3 - ADDR(.iwram_mixer));
    /DISCARD/ : { *(.ARM.attributes) *(.comment) *(.note*) }
}
