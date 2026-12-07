# Claude plan for 2026-12-08 (agreed with the author and GPT on 2026-12-07)

Work on `claude/` branches based on GPT's latest pushed dev branch. Do not merge into main.

## 1. Narrative follow-up (short)
- Run `tools/qa/narrative/engine.py --root <GPT checkout> check` once GPT pushes the part 1 fixes (miner callback,
  unnamed Ash Jenna reference in the unknown Venus branch, Isaac's reply to her confession, Vale comment).
- Ash Jenna canon stays as it is. The Vale-only restriction is retired: Vale is only her superboss location.
  Confirm GPT's base branch doesn't bring the retired `ashjenna-vale` rule back (`dev/ashfall-validators` still has it).
- Naming rule: it is about what the **party** knows, not what ??? knows. ??? may know Ash Jenna's name; flag lines
  that assume the party recognizes the name before `FLAG_DARK_FINALE_DONE` (she names herself in Lamakan). Party
  speakers are already covered by the `names` check. Add a review rule for lines addressed to the party that use
  the name as if it were already known.
- Rebuild the GPT recovery bundle.

## 2. Worldforge terrain quality (main work)
- Namaris: the 85% single landmass in the western sea, subject to final geographic and visual approval.
- Minimum art standard: Alderwatch. Geographic reference: native TLA terrain.
- Bring non-native tile joins (~13% now) close to zero.
- Beaches need real length and depth, with natural transitions into grass, dirt, forest and mountains.
- Keep Gaia Falls, Varethia and the established TLA geography untouched.

## Not mine (GPT)
The mandatory campaign, characters, settlements, dungeons, the Umbral Rift, combat and maritime functionality.
Don't expand scope.
