# Pass 457 — natural opening regression through boulder

Parent aba496348e1033a7c196d8950cb4e4811fd2fee6; official checkpoint 456. Existing ROM/ELF unchanged.

- ROM dadcf400f7a82f2b269bed9087ed86a5f7a03145a4c1dc2a1b4548835e3df4ea; ELF f811c434a2bd72aa041849f672a23464855a98a87cb7dd307cd4d214f5533a58.
- Reports 842–844: fresh unpatched New Game chain through Garet recruitment, two native save handoffs; final native Continue. Reports 845–848: four-segment blank-cartridge chain through the boulder event with three byte-exact cartridge handoffs; flags 0x837 and 0x838 confirmed after final Continue. Existing proven segments composed, not a new game event or the first historical observation of the boulder scene.
- The new Garet handoff scenario ends at the original native menu save, so campaign_chain can validate its hash and pass it to the existing boulder scenario. No diagnostic patches or emulator savestate handoffs.
- The separate narrative check timed out again (124); earlier report remains 0 proven, 50 review. Full CI is not certified. No ROM, terrain, music, character dialogue, combat or architecture changes in this QA-only followup; the preceding endgame fixture round included vanilla replacement #09199. All 62 assignments and 848 indexed raw report references preserved. Full prose review, Felix rescue, full natural campaign, tactical victory and rewards remain open. No remote pushes or main merge.
