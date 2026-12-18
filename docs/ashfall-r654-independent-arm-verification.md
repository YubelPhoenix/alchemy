# Independent R654 candidate — ARM and isolated mGBA verification

Base 0bcccb546fc3f466222405a5b86f04db686fc8d5, branch gpt/independent-r654. The three independent candidate implementations are unchanged; only evidence records were extended. Neither R655 nor main was modified.

Recovered the checksummed Ashfall-Native-Offline-Build-Kit.zip (SHA256 698420224c548cdfa1de80673aa4f9931571975f965f90f5a82a25aa7ecd74e9). Rebuilt actual current ags-text with recovered utf8proc, generated English message-ID header, compiled actual lalivero.c and northroad.c using the pinned xgcc and assembler with Makefile-equivalent Thumb flags. Both produced ARM ELF relocatable objects. No linked game ROM or overlay fit claim. Existing noinline warning remains.

- Actual Weyard layout validator: 1,856 messages, 2,247 pages, max width 27, zero violations.
- Actual Heart/??? canon text validator: 280 protected messages, zero violations. This does not resolve the pre-existing separate protected digest discrepancy.
- Existing C mock tests extracted directly from current QA test functions. For compatibility with gcc 2.95, test-only C99 loop/local declarations were hoisted; assert writes a failure marker to emulated EWRAM and halts on failure. Tiny original startup clears BSS and calls the ARM7 Thumb main. No game assets or gameplay engine linked. mGBA 0.10.5 headless ran each for 120 frames and read EWRAM 0x02000000, expecting little-endian feca0d60.
  - test_round212_ash_coda_live.test_conditional_reunion_and_legacy: 1,024 cases, feca0d60.
  - test_round243_caer_refuge.test_court_relief_live_c_flow: 256 cases, feca0d60.
  - test_round624_royal_sentinel.test_record_court_actual_c: 1,024 cases, feca0d60.
  - Deliberate assert(0) negative control: 8200d0ba (failure marker and source line), as expected.
- 2,304 isolated positive case combinations passed. Mocked engine calls are not proof of actual rendering, routing, flags persisting to cartridge, or actor/camera behavior.

Remaining: use the already configured local WSL build on exact R654 candidate (not R655 provisional), check every flag/message allocation against other branches before combining, build incrementally, run existing forge native scenarios targeted to the three changes, check overlay fit, real dialog and scene transitions, Save/Continue, and obtain author review. All three tracker requirements remain open. Missing full build dependencies here include libpng development headers and the populated compiler submodule; no paid services used.
