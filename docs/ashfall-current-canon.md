# Golden Sun: Ashfall — current narrative canon

Status: consolidation of the author's explicit decisions and the currently implemented story, not approval of any new lore. Baseline: 9c635b3bea86b9ba3456f3f2a8b95cd3ade00072. Latest author instructions take precedence over historical design documents. This file distinguishes established facts, character claims, and unresolved questions. Do not treat a hypothesis or a testing placement as a new canon fact.

## 1. The story's foundation

- Golden Sun: The Broken Seal remains the spine, including the storm, Sol Sanctum, the stolen Stars, Jenna and Kraden's capture, Mercury Lighthouse, the Kolima curse, Ivan's origins and obligation, Babi's search for Lemuria, Colosso, Sheba's capture, Venus Lighthouse and the original ending.
- The returning power of Alchemy and the gradual deterioration of Weyard provide the atmosphere. The present renderer starts rain in opt-in scenes after Mercury Lighthouse lights; global ash tint is disabled. Local effects of the original volcanic eruption and ordinary local concerns are not forbidden.
- Ordinary citizens, shops, children, travelers and original side stories remain recognizable. Do not invent universal ash contamination, mass death, possession or supernatural causes simply to darken a line.
- Original base dialogue is the fallback when a rewrite is obsolete. Keep the original progression, names, choice logic, gameplay hints and the party's knowledge. Do not replace a removed storyline with another invented one.

- Maritime progression (author-approved December 7): optional coastal relief vessel after Colosso and Lalivero’s wounded-soldier briefing, before Venus Lighthouse. Separate from Babi’s promised Lemurian ship; the original Iodem Black Orb handoff and ending departure remain intact. Do not equate the relief vessel with the ending ship or reveal post-Venus knowledge early. Existing post-Venus offer retained for compatibility.

## 2. Established custom characters

### Aja
Aja Salisbury is the vessel possessed by Masanari Hattori Hanzo, Hanzo’s mother and former head of the Hattori clan. Following her failed ambitions in Yatagarasu, the convergence of worlds transported her to Weyard. She has learned from her defeat, will not repeat her mistakes and seeks to conquer Weyard through patient reconnaissance, political leverage and control of resources. Her arrival is not a deliberate crossing. Keep her existing narrative arc and unresolved sequel continuity.

### Ash Jenna
The evil alternate Jenna from the author's sprite animation. She lost her world, is cruel and unrepentant, and fears abandonment. Her claim concerning the Wise One is her own belief, not independently proven by Isaac. Her hostility toward the party and its bonds is intentional. Vale is her permanent optional superboss location only, not a restriction on narrative appearances; do not move the superboss. Existing Lamakan, Tolbi, Suhalla and Lalivero scenes are implemented and remain untouched unless the author separately approves changing their presence or dialogue. The existing ordinary optional battle at Suhalla Gate is distinct from her Vale superboss; the current Suhalla medicine incident is retained; it is not a new recruitment or redemption arc.

### ???
The canonical name and player-facing speaker label are exactly `???`. High Empyror is her title, not a revealed identity or substitute name. Keep her distinct from `??? Heart`.

Keep the original protected dialogue in phase118_mystery_leader.tsv and approved_mystery_prebattle.txt, and the fight-together battle dialogue. Her permanent solo encounter is on the western approach outside Venus Lighthouse, per the author's decision. Vale was a temporary testing location. Prior encounters/attempts are presumed for the approved test exchange; optional bosses have no required defeat sequence. Do not rewrite her approved lines to accommodate a temporary location. Her identity remains undisclosed; she is interested in Isaac as the original and in the properties of his Psynergy. Heart answers to her. She is female and among the most powerful people in Ashfall. Following Heart’s betrayal alongside Spade during Dark Dawn, she intended to kill Heart outright; Heart survived solely because ??? still has use for her. Maintain her coercive authority and anger over the betrayal and Apollo Lens failure. Her Rift research concerns stabilizing a passage; do not state that she intends to return to her destroyed home world. The precise thing she seeks and destination remain undisclosed, not license to invent one.

### Heart
Chalice from Dark Dawn, using her Japanese name in the author's sprite animation. After her betrayal of the High Empyror alongside Spade during Dark Dawn, Heart was recovered horribly disfigured across her face and missing one horn. ??? spared her solely because she remains useful. Her fear is grounded in the credible threat of execution; do not invent an explicit admission of fear or change protected dialogue. Her trauma and hatred concern Matthew and the disfigurement he caused, not an act committed by Isaac. Isaac’s resemblance to Matthew drives her hatred; preserve the distinction between Isaac and Matthew. Her prior relationship to ???, the Apollo Lens history involving Spade and Ace/Alex, and her command relationship are part of the current Rift exchange. Do not merge her with Ash Jenna or Kegare. Do not reveal ???'s identity to explain her.

### Kegare
Independent demon who deliberately wears Mia's face to deceive and replace her. The approved ??? dialogue also describes her loneliness and desire for companionship. No Tideglass Queen, shared-tide origin, kindness-gated awakening or harbor-child connection. The active optional confrontation is in Lalivero, not Vault (Lalivero_TalkToKegare and Lalivero_SetupKegare in lalivero.c). Preserve its existing trigger, aftermath and Mia identity conflict. Earlier Vault references are historical, not instructions to relocate the encounter.

### Sarah
A knight searching for a lost family member, following rumors. Current four encounters: Vault, Kalay, Tolbi and Lalivero. Sheba is a meaningful clue; current player-facing text does not confirm the relationship. Do not assert the precise family relationship or that she has found Sheba. The November 24 writer-only notes asserted Sheba as the relative, while later player-facing text restores uncertainty; preserve that distinction and do not resolve any remaining author-only ambiguity without approval.

### Jezera and Nythera
Author direction (December 9): Nythera is a permanently dark, somber settlement of exclusively female cloaked nonhuman humanoids; no male residents and no revealed species. It is not a cheerful refuge. Authentic TLA assets, believable architecture, animated waterways, ominous village-wide drifting fog and local lighting are required. The optional Jenei facility concerns light manipulation, not an explanation of the residents or the actual Eclipse Tower. Containment must not restore daylight. Jezera is the developer-facing name of the burgundy-cloaked woman who attacks Isaac, apologizes, displays uncanny fascination and retreats on his first visit. She becomes a frequently recurring character, takes a personal interest in Isaac and may help him from the shadows. Author correction after Round 46: she is arrogant, aloof, self-assured and condescending rather than openly loving; fascination complicates her pride but does not displace it. Her approved first-visit attack and apology remain unchanged. No early name or nature disclosure, forced romance, recruitment, or rewriting of the pursuit gap. See `ashfall-jezera-story.md` for the implementation status of each encounter; unimplemented drafts are not revealed facts.

### Vengeful Wraith
The alternate-world Karis in the implementation, not named as Karis to the player. Her hatred of Ivan is intentional; her final revelation ("Dad...") is protected. The party cannot know the precise history or relationship before the encounter reveals it. Do not change her final words to explain the plot. The encounter is separate from Heart and Kegare.

## 3. Umbral Rift

**Harmel and Menardi Atropos:** Harmel is an established optional branch of Twin Maze with two reciprocal approaches and its chapel. Menardi Atropos is the alternate-world Menardi encountered there, not the original campaign Menardi. Preserve approved chapel dialogue (phase_atropos.tsv), native sprite/portrait, solo formation 391, independent pending/victory flags and existing aftermath. Include the exterior and chapel explicitly in Rift redevelopment; do not make her duel a mandatory gate or duplicate her elsewhere. Verify the chapel approach, exit, challenge, victory/defeat, aftermath and Save/Continue on the combined build. User reminded us of this encounter on Dec 7. Chapel expanded south in Pass457; altar and Atropos coordinates unchanged, new southern vestibule preserves the same exit destination. Diagnostic route and opening dialogue verified; full duel acceptance remains open.

A tear involving familiar locations from different worlds/eras; atmosphere should emerge from recognizable spaces with disturbing changes. Current rooms: Fountain, Crossbone, Hall of Fractured Worlds (two recognizable Vale/Kalay room fragments; neither proves the origin or identity of any character), Maze, Memory (Isaac's house), optional Forsaken Archive (contradictory records, neither account identifies ??? or proves a world of origin), optional Ritual/Wraith, Causeway, Convergence Nexus (native diagnostic circuit passed), Beacon, Throne and the return to the fountain. The Nexus tests two local Reveal anchors; neither establishes the identity, origin or destination of ???. Preserve the disturbing ritual mark and silhouettes. Dialogue must not describe unverified map features. The source establishes that ??? studies the breach, Heart senses weak points, Isaac's Psynergy stabilizes it during battle, and the anchor can be closed without claiming all rooms cease to exist. The destination and ultimate objective are unresolved. The Rift references the earlier duel without naming its location, so older saves that completed the Vale test remain consistent.

## 4. Retired content — never resurrect

Alex does not physically appear in Sol Sanctum, its eruption or Mercury Aerie. Felix receives the stolen Stars; preserve his own abilities and grounded choreography. Keep the Mia/Menardi sequence. Preserve the existing later ending appearance, and do not resurrect retired Mogall or Altin Alex cameos. Historical completion flag names and reserved actor slots are compatibility details, not narrative facts.

The recurring cloaked watcher glimpses in the Sol Sanctum corridor, statue room and Vault are retired by author decision (November 28, 2026). Author correction (December 9, 2026): the distinct gray storm-night prologue figure is also retired. Preserve only the separate Umbral Rift silhouettes. The original animated Garoh villager may be imported for a new settlement; it must not appear as a Vale watcher. Reserve former watcher flag bits 0x884–0x886; do not reuse them.

Bloom; sleeper/awakened faction or cosmology; phantom Ivan voices; custom Mogall keeper/camp and its Alex cameo; custom Altin Alex cameo; caravan awakening and mercy branches; harbor child; Tide Shard kindness gates; Tideglass Queen/shared-tide lore; sentient blade, Mia possession/anger and departure subplot; Isaac's recruitment/accept-refuse pact with Ash Jenna; trapped-miner rescue, staying with the miner and its callback; separate retired Mia/Tolbi and Manticore follow-ups; obsolete global-apocalypse NPC overlays.

The original game's Psynergy Stones, original Hammet caravan, canonical NPCs, original water beasts, original Djinn and ordinary uses of words like "awakening" are not retired material. Reserved flags/message slots may remain for compatibility; they must not be given new narrative meaning or made reachable.

## 5. Approval and validation

- Source-backed cleanup of clearly obsolete ordinary NPC overlays may restore original catalogue text; approved custom dialogue is not editable without explicit permission.
- Do not expand character histories, relocate superbosses, add progression restrictions, alter map geometry, add fights, or modify gameplay to "fix" a story without the author's approval.
- Review actual source trigger, speaker, party members, flags, order, and both outcomes of choices. A named message may be sequentially invoked even if no direct symbol reference exists.
- Static source review, full catalogue scan, compiled ROM, and emulator verification are separate gates. Do not certify untested paths. Never initiate, cancel, rerun or modify a build/workflow without explicit author authorization.

## 6. Sources

- Author's current decisions: Ash Jenna’s permanent optional superboss stays in Vale; established narrative appearances and ordinary Suhalla encounter remain; ??? belongs at Venus Lighthouse exterior; miner is retired; old concepts must be removed, not reintroduced.
- tools/dark_story/approved_mystery_prebattle.txt; phase118_mystery_leader.tsv; phase_fight_together.tsv; phase38_heart.tsv; phase33_kegare.tsv; phase80_sarah.tsv; phase_karis.tsv; phase47_finale.tsv; phase30_tolbi_ash_jenna.tsv; phase76_lalivero_ash_jenna_coda.tsv; phase77_ash_jenna_fights.tsv; phase120_umbral_rift.tsv.
- games/tbs/src/scene/umbral_rift.c, vale.c, vault_revisit.c, lamakan_desert.c, tolbi.c, suhalla_gate.c, lalivero.c; games/tbs/include/world_state.h.
- tools/dark_story/CONTINUITY_LEDGER.md (historical, especially the November 14 superseding entry); docs/ashfall-full-game-rewrite-reset.md and docs/ashfall-narrative-cohesion-2026-11-24.md (historical where superseded).

## Author clarification — December 7: pursuit and active villains

Isaac remains behind Saturos and Menardi; after the departure from Mercury the party does not directly encounter Felix again until Venus. Do not invent meetings with the captives in that gap. Distinguish eyewitness knowledge, reports, suspicions and player-only cutaways. Sheba is held at Babi's palace until her release after Colosso, then escorted toward Lalivero; she cannot testify firsthand about Felix before her capture. Aja and Ash Jenna are the active villains filling the pursuit gap, beginning after Vault. The central expansion interval is specifically after Mercury Lighthouse through the lead-up to Colosso; preserve the original local conflicts, route, and captivity chronology while adding their independent mandatory gameplay, battles, and consequences. Do not treat the absence of the original antagonists as a plot hole requiring new meetings. Aja seeks conquest through political and economic leverage; Ash Jenna exploits uncertainty and helplessness, remains cruel and unrepentant. Never claim Aja commissioned a specific attack without evidence. Preserve the existing narrative chronology, protected dialogue, and Vale superboss. Use the Narrative Continuity Engine before and after each change.

## Pass 457 freight and Venus follow-up

Author approved revision/removal of #11258. Unknown Venus branch uses anonymous behavioral foreshadowing, not character names; known branch and other protected messages unchanged. Mogall eyewitness freight testimony is remembered by 0xb81 only after the actual testimony. It is not proof of Aja’s responsibility. Altin docket remains independently sufficient; old saves need not replay Mogall.

## Author clarification — December 9: editorial authority

The author granted full authority to correct Claude's narrative findings and address tonal sameness, repeated moralizing, character voice, and redundant quest writing. This supersedes the requirement for individual approval of routine dialogue/scene corrections (including the existing Lamakan cave-search, Tolbi docks decoy and Lalivero lead lines reviewed in Claude's scan of 1414ebb111). Preserve foundational character identities/motives, protected phase files, the pursuit gap, approved superboss locations and original ending; do not invent major identity revelations or answers to deliberately unresolved lore. The compact working reference is `ashfall-story-spine.md`. The user has not authorized a main merge.
