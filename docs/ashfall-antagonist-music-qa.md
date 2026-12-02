# Antagonist battle music test candidate

Base: Official Build #27, run 46809775783, commit 34e50129f53b3a6fd267d8ffd73e64144dc20d69.

- Heart: The Heart of Calamity (native V9), Suhalla Desert South, scripted encounter slot 3, song ID 13.
- ???: The Empyrean Requiem (native V7), Road to Babi Lighthouse, scripted encounter slot 6, song ID 14. The custom ghost choir is excluded.
- Preserve the music across Garet's scripted arrival; other party-join encounters retain their existing music switch.
- Separate Umbral Rift encounter, Aja, field songs, dialogue, flags, formations and battle rewards unchanged.

The build generates relocatable sequences from the hash-checked audition payload; it does not apply the audition's global music-table redirects. Both sequences have nine tracks, against the native BGM player's ten-track allocation. Isolated assembly and relocation back to the original audition addresses reproduced the original 4576-byte and 4552-byte song payloads exactly. Full original-toolchain build and runtime playback remain pending.

Test using a backup of an ordinary in-game battery save from Build #27. Do not load emulator save states from another ROM build. Save migration may resume at a restart point. Test Heart and ??? independently, preferably using separate backup saves. Check initial song, sound effects, two full loops, the choir interlude, Garet's arrival, victory music, and normal field music on return. No production gameplay changes intended.
