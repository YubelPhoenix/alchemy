# R654 independent candidate — Ash Jenna's choice

Base: `0bcccb546fc3f466222405a5b86f04db686fc8d5`; standalone bundle SHA256 `4e26293ffe823c5ed3d37efae3f1ca22159e33bba7e95c8915c98adb4f9e067c`. Separate candidate, not Claude/OpenCode R655. No main merge or reserved work.

The existing optional post-Venus Lalivero conversation now has an explicit admission of responsibility ("No one made me. I chose this.") and an expression of her fear through cruelty. Isaac resists her justification. The Jezera recall remains conditional; the final threat follows Isaac's promise on every coda path. Eight existing original English messages revised, no new message IDs or flags. All existing witness flags, departure, one-shot trigger and bottom-band framing retained. Neither the exact transformation mechanism nor the Wise One's culpability is established; no opening edits.

## Evidence
- Eventforge `check` and `c` for `docs/ash_jenna/lalivero-choice-reveal-ending.json` pass. Existing wrapper and 20-frame message waits retained instead of introducing generated nested wrapper calls.
- Live C-flow host regression (mocked engine) executes all 1,024 combinations of ten existing flags, checks conditional callbacks, declaration and final threat exactly once, closing message order, one event start/end, warp and coda flag. Command: `PYTHONPATH=tools/qa python3 -c 'from test_round212_ash_coda_live import test_conditional_reunion_and_legacy; test_conditional_reunion_and_legacy()'`. Pass.
- Eight revised strings checked for 27 characters per line and three lines per page; no changed message IDs. `git diff --check` passes.
- Encounter ledger: 57 groups, zero source/structure errors. Continuity validator `check --base HEAD`: zero review items, zero removed messages (while baseline is R654).
- Narrativeforge R356 Jezera callback contract static pass; aggregate fails due to pre-existing protected Heart canon file hash mismatch. HEAD and working file SHA256 are both `15365518ca74eb3fd77737a24648cc842dafb7c16d70ee03897513ad1717543e`; expected ledger SHA256 `a37f2e4d200ca2461ecce890221867aded967d1909f5c87cfc64dc31074a7fbd`. Do not silently repair protected hash. Literary conversation scan fails before and after due to missing vanilla baseline. Beat validator retains same protected-file error.
- `make -f tools/Makefile tools/out/ags-text` blocked on missing libpng/utf8proc development packages. ARM toolchain and mGBA absent; no native ROM, screenshot, natural progression or visual approval claimed.

## Next
Apply to verified R654-derived branch only (review tracker/ledger conflict if newer work exists), compile using persistent local toolchain, run existing Lalivero witness and legacy scenarios plus both Jezera branches, confirm text fit/actor visibility, one-shot departure and Save/Continue. Keep `ash-jenna-r650-choice-reveal` open until native evidence and author review. No change to approval statuses.

## Follow-up ARM/mGBA verification
The recovered offline build kit compiled and assembled the actual `lalivero.c` translation unit with the pinned GBA toolchain and generated message-ID header. The existing exact-source mocked C harness also ran 1,024 combinations as a standalone original ARM7 Thumb test program in the mGBA 0.10.5 headless core, returning the expected success word. A forced assertion failure returned the expected failure marker. This supersedes the earlier compiler/emulator availability note, not the requirement for integrated gameplay, overlay-link fit, rendered dialogue, Save/Continue or author acceptance. See `docs/ashfall-r654-independent-arm-verification.md`.
