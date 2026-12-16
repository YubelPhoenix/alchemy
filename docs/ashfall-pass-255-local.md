# Pass 255 — Xian: Strength to Help

Local candidate based on `28b7779b96df8984af29a34f279c83a64a956f97` (Pass 254 plus reconstructed Ivan camera correction). The fixed Pass 254 cumulative handoff for Claude remains unchanged. No remote writes.

## Content
The Xian martial arts student offers an optional Force demonstration after Hsu's rescue. Her existing post-rescue opening line remains intact. Accepting sets 0xa74; declining leaves it unset so the request can be retried. The existing native training-tree Force event retains its movement, effects and original response when the request is not active. The new response after Force is a short exchange with Isaac and sets 0xa75 only after the exchange completes. Subsequent Force use has a repeat response; later talk and Mind Read change. No reward, new ability, story gate, map edit, combat or music change. A player without Force can ignore or return to this optional event. These new narrative lines are candidate additions, not previously approved canon.

New local persistent flags: `0xa74 FLAG_WEYARD_XIAN_FORCE_PRACTICE`, `0xa75 FLAG_WEYARD_XIAN_FORCE_SHOWN`; appended PO IDs 11982–11991. These need collision review against Claude's future merged main; no ID changes to the earlier handoff. No new actors or resources.

## Evidence
- Native tbs-en incremental build exit 0. ROM SHA-256 `16056dbca37b38ed05957b7db76eec0249c5d31ab4d40e8050c377e145f2c4ab`.
- Xian overlay 0x3a0: 8,600 B used, 24,168 B free (+1,024 B); overlay capacity check passed.
- Generator tests: 45 passed, one deprecation warning. Flag registry check exit 0, legacy unnamed flag warnings only. Weyard/Rift layout: 713 messages, 901 pages, max 27 chars, zero violations. Heart/??? guard: 280 protected messages, zero violations.
- Diagnostic mGBA session with Hsu rescue flags: actual opening dialogue and the student's new motivation were rendered (accept/until-4-3.png). The ordinary-input acceptance run timed out before the choice and final state assertion. A retry timed out earlier, after reaching the scene. Neither run completed; there is no final runner report. Force casting, acceptance/decline, repeat, Mind Read, native save and natural progression are unverified. No gameplay approval claimed. No memory writes after diagnostic save setup.
- This pass does not resolve Alderwatch's remaining natural acceptance, cavern traversal, or other earlier pending gameplay checks.

## Main reconciliation
Historical local IDs above describe the original build only. The rebased candidate allocates 11986-11995; Pass 256 cache note is 11996. Do not treat historical local ROM evidence as evidence of a main build.
