# Jezera — The Unseen Companion

Pass 459 Round 44. Author direction: Jezera is a recurring female nonhuman humanoid from Nythera, fascinated by Isaac and potentially aiding him in the shadows. Her developer-facing name and nature stay concealed until a separately staged later reveal. Everything below beyond the first meeting is a proposed scene design, not implemented gameplay. This is not a new numbered assignment or a new location. It is an extension of the existing character and Nythera workstreams.

## I. The first meeting (implemented, protected)

The burgundy-cloaked woman attacks Isaac, regains her composure, apologizes, finds his heartbeat and eyes unnervingly fascinating, then retreats. Preserve the actual encounter and its completion flag (`FLAG_MOONLIGHT_ATTACK_SEEN` / `0xcfa`), rather than retelling it with a new explanation. The other residents neither identify her nor explain her actions. Her first meeting is not a declaration of romance or allegiance.

## II. The broken rope (proposed, Port Veylan)

An optional revisit to the existing harbor, after the Nythera encounter and legitimate maritime access. A loose mooring rope lashes across the existing pier as Isaac approaches. The burgundy-cloaked woman catches it from behind a stack of harbor supplies before it can strike him. Isaac turns, but she has already disappeared around a verified walkable corner. The rope stays secured. This is a brief staged physical action, not an item delivery or ship ownership shortcut. A crew member reacts only to what she or he actually sees, not to the woman's identity.

Optional Isaac line (two lines, <=27 columns):

```
That cloak...
Was it the same woman?
```

No named speaker label or hidden-name disclosure. The encounter never fires without the earlier meeting. The mooring event must not change actual berth, ownership, or world-map collision. Use an existing native rope/coil prop if suitable; do not steal an important canonical NPC sprite. If the required staging cannot be made convincing with the actual port geometry, defer the scene rather than replace it with a note or an unearned reward.

## III. A voice beyond the wind (proposed, Suhalla)

After the first meeting, near an existing safe rock shelter on the desert route, the player briefly sees a familiar cloak through the blowing dust. She signals toward the shelter as the wind rises, then withdraws. The party must still traverse the desert and defeat its existing enemies through the normal route. This scene does not reveal the location of Felix or Jenna, promise a rescue, establish supernatural knowledge, or attribute any attack to Aja. The same mandatory encounter remains accessible to players who never met her. If Isaac speaks to her at the edge of the shelter, her voice is disdainful and assured, not solicitous or explanatory:

```
You ignored the wind?
How very like a human.
```

If he hesitates, she draws her hand back:

```
Suit yourself.
I have done enough.
```

The precise trigger and safe blocking must be proven on the actual map; no additional map is needed. No item or stat penalty is imposed for declining contact. These are sample lines, not registered message IDs.

## IV. A second choice (proposed, Nythera revisit)

After one of the later appearances, she waits in the shadow of a house. Isaac may approach or leave. She remembers the first meeting and takes a pointed interest in his decision to return. She does not explain her species or connect herself to the Jenei apparatus. This encounter is optional even if the facility has not been completed.

```
Back so soon?
You have peculiar taste.
```

```
You are an odd human.
Do not mistake that
for a compliment.
```

Her interest is uncanny, but she is capable of restraint; Isaac is free to refuse contact. No mandatory rescue, forced romance, jealousy arc, party recruitment, or new lore about the origin of Nythera. Reserve the actual name reveal for a later approved scene and do not use it as a speaker label yet.

## Implementation gates

- Always require the first-arrival flag for later appearances, and explicit existing campaign/area prerequisites; no time-travel knowledge, no interference with the pursuit gap or the established antagonist scenes.
- The Veylan and Suhalla scenes are independently reachable in either order if the player visited Nythera late. Do not write dialogue that presumes one occurred before the other unless a tested persistent flag proves it. The optional revisit may use either encounter as its prerequisite. A missed scene is not a mandatory obstacle.
- Review the remaining GPT flag range before allocating any bits. The Jenei facility also needs persistent puzzle and completion state; reserve sufficient capacity. No guessed flags or message IDs.
- Use Map Factory and existing actor staging routines; verify reachability, no blocking on exits, no hidden actor collisions, save/reload, once-only behavior, and never-met controls. Native diagnostic evidence is separate from the author's natural playthrough. Keep the approved first visit unchanged.
- Keep the ordinary darker narrative and varied voices: her speech is proud, discerning and condescending; Mind Read may betray curiosity or attachment she refuses to acknowledge. She is neither a conventional romantic companion nor a constant rescuer. Distinguish her aristocratic disdain from Aja's institutional precision, Ash Jenna's cruelty and Kegare's imitation.

## Round 45–46 implementation status

The author requires frequent recurring appearances rather than a handful of cameos. Round 47 revises the existing twenty recurring Talk, aid and Mind Read messages to emphasize arrogance over solicitude; the original introduction and all event gates are unchanged. The Round 46 native evidence below pertains to the earlier wording. The initial Nythera introduction remains unchanged. Round 45 adds Bilibin Talk/Mind Read, one optional Vial in Veylan (with a persistent one-time aid flag), and a Nythera return interaction. These are simpler than the proposed mooring action scene above; that scene is not implemented. Round 46 adds distinct optional Talk/Mind Read in Tolbi during the festival, finals day, and after Colosso; Suhalla Gate after Babi's audience; and Lalivero before and after Venus. None discloses her name or origins, and none assumes the player witnessed another optional appearance. The Lalivero farewell and pre-Venus conversation use distinct current-phase wording.

Future development: Mogall, Altin, Lamakan, Kalay, Altmiller, Babi Lighthouse, Gondowan and the Venus approach remain opportunities. Build actual actions, movement and consequences, not more static conversations alone. Preserve the existing pursuit gap and other characters' scenes.

Native evidence: all six Round 46 Talk scenarios and Tolbi/Lalivero never-met controls passed on ROM SHA-256 `0d54466a4fc9fbcbffeff966ff8aa8853efcdfdcef3210c33f658226d8678c97`. Mind Read registrations are static only until native readback. The first attempts failed at elevation/facing; Suhalla was moved to the lower lane (104,392). Natural traversal, collision sweeps and visual approval are open.

## R597 author-approved reveal contract (supersedes earlier undecided reveal timing)

The optional facility climax is the reveal. First visit and later pre-containment meetings remain unnamed and cloaked, with no mugshot even during Mind Read. At the climax she discards the cloak and identifies herself as Jezera; her motive is self-interest, not affection. Every encounter thereafter permanently resolves to the unveiled winged form and one approved 32x32 portrait. R597 implements the saved state routing, with containment as the one-way state and compatibility for already-contained saves. Claude-coordinated on-screen reveal, musical beat, Isaac reaction and name dialogue remain open. No changes to scene routes, existing encounter gates, exterior/fog or facility puzzles. See `ashfall-round597-jezera-state.md`.
