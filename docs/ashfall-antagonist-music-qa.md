# Antagonist battle music test candidate

Base: Official Build #27, run 46809775783, commit 34e50129f53b3a6fd267d8ffd73e64144dc20d69.

- Heart: The Heart of Calamity (native V9), Suhalla Desert South, scripted encounter slot 3, song ID 13.
- ???: The Empyrean Requiem (native V7), Venus Lighthouse exterior, scripted encounter slot 6, song ID 14. The custom ghost choir is excluded.
- Preserve the music across Garet's scripted arrival; other party-join encounters retain their existing music switch.
- Separate Umbral Rift encounter, Aja, field songs, dialogue, flags, formations and battle rewards unchanged.

The build generates relocatable sequences from the hash-checked audition payload; it does not apply the audition's global music-table redirects. Both sequences have nine tracks, against the native BGM player's ten-track allocation. Isolated assembly and relocation back to the original audition addresses reproduced the original 4576-byte and 4552-byte song payloads exactly. Prior integration compiled. Runtime feedback confirmed the mix was too quiet and the road actor inaccessible. The new candidate relocates the encounter to (72,248) on flat exterior ground with an examine fallback and increases native track VOL/velocity only; global SFX and other songs are unchanged. New build and runtime verification remain pending.

Test using a backup of an ordinary in-game battery save from Build #27. Do not load emulator save states from another ROM build. Save migration may resume at a restart point. Test Heart and ??? independently, preferably using separate backup saves. Check initial song, sound effects, two full loops, the choir interlude, Garet's arrival, victory music, and normal field music on return. No production gameplay changes intended.

## Missing-beat / missing-section investigation (voice-budget candidate)

The hash-checked audition data was independently decoded using the native gClockTable and its explicit NOTE/TIE/EOT/WAIT/GOTO commands. All nine tracks in each song jump to their own start on the same tick. Mystery retains 1,090 note onsets and 2,688 ticks (46.67 seconds at 144 BPM); Heart retains 1,110 and 2,304 ticks (48 seconds at 120 BPM). No premature loop or truncated track was found in that payload. This does not establish note-for-note parity with the approved preview or the actual compiled ROM.

The stock mode (AUDIO_INITIAL_MODE 0x0097F800) enables eight PCM notes. SoundInfo reserves twelve; the note allocator and mixer iterate pcmNoteCount. Native program 33 is CGB wave, while the other used programs and the drum keys 36, 38, 42 and 49 use sampled voices. Excluding the CGB bass, the gate-only peak is 11 PCM voices for Mystery and 12 for Heart, with 226/2688 and 218/2304 ticks respectively above eight. Envelope release and SFX add more demand; gate counts are not an actual channel-allocation trace.

This candidate changes only the BGM transition in Sound_PlaySong. Song IDs 13 and 14 select the existing maximum of twelve PCM slots through m4aSoundMode; the next ordinary BGM selects the stock eight. Other songs, sample definitions, sequence data, tempo, volumes, and SFX priorities remain untouched. A count transition clears currently active PCM notes (native mode API behavior), so specifically check battle entry/exit effects and fades. A fade without a new BGM retains the expanded count until the next BGM. This candidate is not runtime-approved.

Acceptance: compile the exact branch with the official toolchain; record two full loops of Mystery in an idle battle and again with menu clicks and attacks; compare the cathedral interlude and rhythm to the supplied reference MP3. Check Heart separately, check clipping and frame timing with 12 channels, victory/defeat/field return, and ordinary BGM returning to eight. If notes still drop, inspect live PCM allocation and release tails and rebalance priorities without removing score sections. Do not promote this candidate to main on compilation alone.
