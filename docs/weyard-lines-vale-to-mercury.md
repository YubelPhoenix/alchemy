# Weyard prerelease: Kolima pre-Tret dialogue review (#30)

Base: `67d800ab10eff25061b9554f8d44b091f9d80b5c`. State: **changed, not seen**.

Reviewed the 86 entrance/village and pre-Tret messages 05235–05320 and the sequential Tret/Laurel speaker calls in `kolima_forest_entrance.c` (05278–05295). These already passed the source 27-character / three-lines-per-page budget; displayed spacing remains a native review item. Only the dialogue below changed; message IDs, contexts, waits, runtime names, page counts, flags, speaker calls, and scenario branches stay intact. Existing Tret battle/post-battle route, Laurel’s water hint and Whirlwind prompt are unchanged. No invented scene, story, knowledge or characters.

### Old and new text

Literal `\n` marks a text line. {page_break} marks a following dialog page. End and pause controls unchanged. The width column reserves eight characters for each runtime name.

| ID | Before | After | Pages before → after; maximum line before → after |
|---|---|---|---|
| 05243 | `What is it, {actor_name:3}? Did\nyou see something?{end_wait}` | `What is it, {actor_name:3}?\nDid you see something?{end_wait}` | 1 → 1; 25 → 22 |
| 05244 | `That dust on the ground...\nWhat is it?{end_wait}` | `What's that dust\non the ground?{end_wait}` | 1 → 1; 26 → 16 |
| 05283 | `I felt the first axe\nbite. Then another.{page_break}Let them stand rooted\nas I did. Let them hear\nthe axe coming.{end_wait}` | `I remember every cut.\nThey didn't stop.{page_break}Let them feel what I did.\nLet them hear an axe\nand be unable to run.{end_wait}` | 2 → 2; 23 → 25 |
| 05284 | `Listen to his voice.\nCan you hear how faint\nit's grown?{end_wait}` | `Listen to Tret.\nHis voice grows weaker\nevery day.{end_wait}` | 1 → 1; 22 → 22 |
| 05285 | `When the last of his\nroots wither, the forest\nwill die with him.{end_wait}` | `When his roots die,\nthe whole forest\nwill die with him.{end_wait}` | 1 → 1; 24 → 19 |
| 05288 | `I've called to him since\nthe stones fell. Only\nhis anger answers me.{end_wait}` | `Since the stones fell,\nhe won't listen to me.\nAll I hear is his anger.{end_wait}` | 1 → 1; 24 → 24 |
| 05289 | `It reached all the way\nto Kolima. Every man,\nwoman and child...{end_wait}` | `His curse reached Kolima.\nEven the children\nbecame trees.{end_wait}` | 1 → 1; 22 → 25 |
| 05290 | `Somewhere inside him,\nthe Tret I knew is still\nalive.{end_wait}` | `I know the old Tret\nis still there.{end_wait}` | 1 → 1; 24 → 19 |
| 05292 | `Go inside the tree.\nFind the heart of him.{page_break}If he can hear you, he\nmay yet lift the curse.{end_wait}` | `Go inside Tret's trunk.\nFind his gentler side.{page_break}If he hears you, he\nmay lift the curse.{end_wait}` | 2 → 2; 23 → 23 |
| 05302 | `You're right,\n{actor_name:1}. There's nothing\nmore we can do.{end_wait}` | `You're right, {actor_name:1}.\nThere's nothing more\nwe can do.{end_wait}` | 1 → 1; 25 → 23 |
| 05311 | `Thank goodness, {actor_name:1}.{pause_20_skippable}\nI thought you'd abandoned\nKolima.{end_wait}` | `Thank goodness,\n{actor_name:1}.{pause_20_skippable} I thought\nyou'd abandoned Kolima.{end_wait}` | 1 → 1; 25 → 23 |

### Evidence and release gate

- Full PO parsing: 17085 contiguous IDs preserved, historical null at 11347. Exactly 11 message bodies changed.
- Verified each edited ID against exact current TSV source with `verify_effective_catalogue.verify` and exact override entries. Reran actual dialogue-layout validator for all 86 pre-Tret IDs; no width or line-count violations.
- Native checkout attempt: `GIT_TERMINAL_PROMPT=0 timeout 8 git ls-remote https://github.com/YubelPhoenix/alchemy.git refs/heads/claude/r664` returned 128, SSL certificate problem: self-signed certificate in certificate chain. Previous mGBA host exists but the current build ELF is unavailable. The full repository validation and native scene playback must run before main.
- The current repository pagination audit checked the complete 17,085-entry candidate against its base and reported **zero short continuation pages and zero newly introduced short continuation pages**. It still lists 61 existing continuation findings and 450 special-control paginated messages for manual review across the whole catalogue; that is not a blanket acceptance of all dialogue.
