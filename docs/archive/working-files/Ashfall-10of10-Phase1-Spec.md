# Ashfall — Lower-World Native Antagonists & Phase 1 GBA Script Bible

**Author-supplied design, 2026-12-20. Design-only WIP.** Supersedes the earlier native-antagonist-free Phase 1 draft wherever the supplied text specifies new canon. Includes the supplied continuation through the ending, the native combat roster and the subsequent outsider boss roster. The latest roster overrides conflicting earlier non-combat notes. Design text is not production scripting or implementation approval.

## Protected canon and implementation gates

- Every dialogue line has at most 26 visible characters, with three lines per page maximum. In the scripts below, / denotes newline and | denotes page break. Treat actor names as eight characters; controls are zero-width.
- No Elemental Lighthouses below. Forced passages cost innocent lives. Kegare retains Mia's appearance. The High Empyror (???) is female. Heart's fate stays unresolved.
- Ash never self-applies Ash or Ash Jenna before Heart names her. The new script permits her acceptance of Ash only after Heart names her. Heart names her in the Obsidian Expanse; the proposed `FLAG_ASH_NAMED_BY_HEART` flips enemy label IDs 655/747 from “Woman in Ash” to “Ash”. This is a proposed symbolic flag, not a reserved numeric allocation or implemented feature.
- No explicit Dark Dawn proper nouns in dialogue. The deeper abyss and ancient catastrophe remain unexplained; the anchor history below is writer-only, not an authorization to disclose the catastrophe's origin to players.
- Saturos, Menardi, Felix, Jenna and Kraden remain strictly separate in Weyard. Preserve the pursuit gap.
- Do not edit production ROM files or merge to main until the author approves individual staged C/text diffs and performs native mGBA walkthroughs. No build, flag allocation, or production change is authorized by saving this document.
- Phase 1 retains the existing Varethia establishments and the previously approved 1-town/1-dungeon spine on the five new continents. Secondary establishments are Phase 2 scope.

## 1. Native world lore — The Threshold Compact & Archon Vaelen

**The Sundering of the Anchors.** Centuries ago, this world possessed Four Great Passage Anchors (monolithic counterparts to Weyard's Elemental Lighthouses, but not Lighthouses). When an unnamed catastrophe breached from the deeper abyss, the ancients shattered their own anchors (leaving The Broken Pillar in the Obsidian Expanse) to seal the abyss shut—saving the world at the cost of a permanent sunless sky and an uncontrollably rising Sunless Sea.

**The Threshold Compact** (“A dying house has no duty to its neighbors”). Formed twenty years ago by Archon Vaelen (former Chief Cartographer of the Sunless Sea) and a cabal of regional rulers, admirals, and solar priests. By forcing ancient dimensional passages open, the Compact harvests land, thermal energy, and living people from parallel worlds—responsible for ripping Alderwatch out of Zealandia into Weyard and pulling Varethia's living “second king” across via High Steward Malakor.

**Outsider interaction.** Sarah, Aja, Kegare, Ash, Jezera, Heart and the female ??? do not invent the lower world's crises—they exploit, clash with, or manipulate the native conflicts already tearing these six continents apart.

## 2. Weyard-to-lower-world bridge scripts

### 2A. Kalay Tunnel Ruins — Post-Venus descent hook

Reference: `tunnel_ruins.c:1530`. Proposed trigger after `FLAG_VENUS_LIGHTHOUSE_PARTY_RETURNED`.

- **Sarah:** `You felt that tremor when / Venus Lighthouse lit, / {actor_name:1}?{end_wait}`
- **Isaac:** `The whole peninsula broke / away. Is Kalay safe?{end_wait}`
- **Sarah:** `The town's fine—but the / quake cracked open a / sealed door deep in the | Tunnel Ruins.{end_wait}`
- **Ivan:** `The water channel Heart / was searching for...{end_wait}`
- **Sarah:** `Cold, stagnant air is / pouring up from below. If / something is down there, | we can't leave it at / Weyard's back while you're / out at sea.{end_wait}`
- **Isaac:** `Lead the way. We'll check / what lies beneath the / ruins before we sail.{end_wait}`

### 2B. Alderwatch return payoff

Reference: `alderwatch.c`. Proposed trigger in Weyard near Vault once `FLAG_BROKEN_PILLAR_CLEARED` is set.

- **Alderwatch Elder:** `The ground beneath the / cliffs finally stopped / trembling.|Whatever was pulling at / our old homeland's roots / has quieted.{end_wait}`
- **Garet:** `Guess our trip down / below helped more than / one world, {actor_name:1}.{end_wait}`

## 3. Phase 1 lower-world GBA dialogue scripts

### 3A. The Hollow Lands — Bleakwatch & The Silent Threshold

**Native antagonist: Harbormaster Corvus.** Enforces the Salt-Tithe—trading refugees as Threshold Walkers for Compact dry-land permits.

#### Scene 1: Bleakwatch — The Smuggler's Ledger

- **Bleakwatch Elder:** `Do not speak their names / aloud. The mist remembers / every name you give it.{end_wait}`
- **Sarah:** `Look at this manifest, / {actor_name:1}. They didn't / vanish in the fog.|Harbormaster Corvus sold / six townsfolk to the / Compact as test walkers | for dry-land permits.{end_wait}`
- **Isaac:** `If you nail that ledger / to the square right now, / panic will tear this town | apart before we open / the sea-gate.{end_wait}`
- **Sarah:** `And if we wait, another / barge leaves at midnight. / Help me breach the | Threshold's vault first— / then the truth goes up.{end_wait}`

#### Scene 2: The Silent Threshold — Boss: Harbormaster Corvus

- **Harbormaster Corvus:** `Meddling surface rats. / Do you have any idea what / this sea takes every year?|A few debts paid at the / gate buys my people dry / ground when the tide wins!{end_wait}`
- **Isaac:** `You're feeding your own / neighbors into unstable / rifts, Corvus.{end_wait}`
- **Sarah:** `And your shipping ledger / is already in the square. / Step away from the gate!{end_wait}`
- **Harbormaster Corvus:** `Then you can drown with / the rest of the cargo! / Seal the sluices—now!{end_wait}`

*Battle: Harbormaster Corvus + 2 Salt-Wardens.*

- **Harbormaster Corvus (defeated):** `You think closing one / gate saves them? Archon / Vaelen already holds the | deep passages...{end_wait}`

### 3B. Varethia — Caer Vareth, Dunrath, Hollow Crown, Sepulcher

**Native antagonist: High Steward Malakor.** Links the existing Varethia forged-seal questline (13351/13947/13950) directly to Archon Vaelen's Threshold Compact.

#### Scene: Caer Vareth Outer Ward — Refugee Sanctuary & Malakor Link

- **Caer Vareth Registrar:** `The harbor boats from / Bleakwatch and Deep Berth / arrived at dawn.|With High Steward Malakor / exposed, the court opened / the outer ward to them.{end_wait}`
- **Ivan:** `Malakor's forged seal and / the missing people on / the coast...|It's all the same network. / Someone is organizing / these crossings.{end_wait}`
- **Mia:** `At least these families / have high ground and / warm hearths for now.{end_wait}`

### 3C. Zealandia — Deep Berth Harbour & The Sunken Lockworks

**Native antagonist: Commodore Talia.** Iron Keel Sea-League Admiral charging ruinous Berth Taxes after Alderwatch's displacement flooded Zealandia.

#### Scene 1: Deep Berth Harbour — Talia's Toll & Aja's Armada

- **Commodore Talia:** `Pay the Berth Tax or / untie your hull! Dry / pontoons belong to those | who keep the Iron Keel / afloat!{end_wait}`
- **Aja:** `Look how she bleeds you / dry for rotting planks!|March with my vanguard / through the gate, and | we take fertile valleys / above!{end_wait}`
- **Ivan:** `Wait—look at the charts / on Aja's command table!|She's marching those / recruits across an / unshielded rift first to | absorb the backlash!{end_wait}`
- **Isaac:** `You're using desperate / people as human shields, / Aja.{end_wait}`
- **Aja:** `They chose a fighting / chance over drowning. / Now let's see if you can | outrun the tide!{end_wait}`

#### Scene 2: The Sunken Lockworks — Boss: Commodore Talia

- **Commodore Talia:** `That mercenary witch blew / the southern seawall! No / outsider touches the | main floodgates!{end_wait}`
- **Garet:** `If you keep those gates / locked, the lower reef / docks will sink with | everyone still on them!{end_wait}`
- **Commodore Talia:** `Open them and the surge / floods my dry-docks! Stand / down, or sink with them!{end_wait}`

*Battle: Commodore Talia + 2 Iron Keel Marines; followed by timed Move/Frost floodgate rescue.*

- **Commodore Talia (defeated):** `...Drop the floodgates. / Take the survivors to / Varethia. I'll hold the | reef as long as it floats.{end_wait}`

### 3D. The Drowned Reach — The Last Quays & Undertow Cisterns

**Native antagonist: Prelate Cassian.** Utilitarian magistrate ordering the flooded lower infirmary wards welded shut to preserve upper-terrace buoyancy.

#### Scene 1: The Last Quays — Impostor Reversal & Cassian's Decree

- **Harbor Guard:** `Halt! Step back from the / infirmary pier.{end_wait}`
- **Mia:** `We came to help evacuate / the lower wards before / the high tide hits.{end_wait}`
- **Harbor Guard:** `Wearing Lady Mia's face / won't get you past me. / She's inside with the | sick right now!{end_wait}`
- **Garet:** `What? Mia's standing / right next to me!{end_wait}`
- **Ivan:** `That Psynergy inside... / It's Kegare.{end_wait}`
- **Mia:** `Stop this, Kegare. Why / keep wearing my face / down here?{end_wait}`
- **Kegare:** `Look around, Mia. Three / hundred fever beds, and / the sea eats a street | every night.|Nobody here knows you. / They know the woman who / boiled their water and | defied Cassian's wall.{end_wait}`
- **Mia:** `...She's right, {actor_name:1}. / If we break their trust / now, panic will kill | more of them than the / water will.{end_wait}`

#### Scene 2: Undertow Cisterns — Boss: Prelate Cassian

- **Prelate Cassian:** `Weld the iron bulkheads! / The bedrock is cracking / beneath the lower wards!{end_wait}`
- **Isaac:** `There are three hundred / patients and healers / still down here, Cassian!{end_wait}`
- **Prelate Cassian:** `If the lower cisterns / flood unchecked, the whole / city goes under by dawn!|Better three hundred / perish now than three / thousand at high tide!{end_wait}`
- **Kegare:** `They are not numbers on / your slate, Magistrate!{end_wait}`

*Battle: Prelate Cassian + 2 Harbor Wardens.*

#### Scene 2B: Undertow Cisterns — Post-Battle & Evacuation Aftermath

Following defeat of Prelate Cassian + 2 Harbor Wardens; sets `FLAG_DROWNED_REACH_RESCUED`.

- **Prelate Cassian (defeated):** `The bedrock won't hold / until spring... You've / doomed the upper city...{end_wait}`
- **Mia:** `Then we evacuate the / upper terraces too—not / weld people in to drown.{end_wait}`
- **Garet:** `Water's rising fast! / {actor_name:4}, get the last / stretchers to the lift!{end_wait}`

*Staging: Cassian's wardens stand down and help haul the remaining infirmary stretchers onto the evacuation barges bound for Varethia. Outside on the fog-shrouded pier, Kegare steps back from the boarding ramp.*

- **Kegare:** `The last barge is clear. / Even the bedridden made / it onto Varethia's ships.{end_wait}`
- **Mia:** `You stayed until the / last stretcher was / aboard. Why?{end_wait}`
- **Kegare:** `I liked hearing them say / thank you. Even if it / wasn't my name.|Keep your face, {actor_name:4}. / It suits you better than / it ever suited me.{end_wait}`
- **Garet:** `Hey—she vanished into / the mist!{end_wait}`
- **Mia:** `Let her go. She saved / those people today. / That part wasn't a lie.{end_wait}`

### 3E. Namaris — Duskwatch & Cathedral of the Unsetting Flame

**Native antagonist: High Luminary Solon.** A terrified technocrat-priest convinced that Namaris's artificial sun is already doomed—and that siphoning its remaining heat to power Archon Vaelen's Compact gate is the only way his priesthood escapes freezing to death.

#### Scene 1: Duskwatch — The Frozen Outer Terraces

- **Duskwatch Miner:** `Three shifts in the dark, / and Solon cuts our mirror / hours again.|He says the Flame is / fading from our lack of / faith.{end_wait}`
- **Ivan:** `Listen to the hum beneath / the stone, {actor_name:1}. The / core isn't dying.|Something is bleeding / power out of the lower / conduits.{end_wait}`

#### Scene 2: Cathedral Nave — Boss: High Luminary Solon

Triggers at the inner mirror sanctum before the Hearth Core.

- **High Luminary Solon:** `Stay back from the / mirrors! You know nothing / of what keeps this canyon | from freezing solid!{end_wait}`
- **Isaac:** `You're starving Duskwatch / of light while piping the / Flame's heat into a | Compact passage anchor.{end_wait}`
- **High Luminary Solon:** `Seawater is already / eating the lower vents! / In five winters, this | sphere goes out for good!|Archon Vaelen offered my / order a passage to a / living sky!{end_wait}`
- **Mia:** `And everyone outside / your inner walls freezes / while you run?{end_wait}`
- **High Luminary Solon:** `Better a remnant lives / than all of us perish! / Guard the conduits!{end_wait}`

*Battle: High Luminary Solon + 2 Solar Constructs.*

- **High Luminary Solon (defeated):** `No... The girl in ash / reached the core! She's / reversing the siphon!{end_wait}`

#### Scene 3: Hearth Core — Jezera vs. the Unnamed Jenna

*Staging: The woman in ash has wired Solon's siphon directly into the central solar sphere, intending to drain it dry in a single surge to rip open a passage. Jezera materializes on the upper catwalk.*

- **Woman in Ash:** `Step back, {actor_name:1}. / This artificial sun holds / enough fire to tear open | a passage home.{end_wait}`
- **Mia:** `If you drain the core, / every person in Namaris / will freeze in the dark!{end_wait}`
- **Woman in Ash:** `Why should their lives / weigh more than the ones / I already lost?{end_wait}`
- **Jezera:** `Touching things you do / not understand again, / human?|I have lived without a / sun. Still, this passage / stays locked.{end_wait}`
- **Garet:** `Watch out! She's aiming / straight for the core / housing!{end_wait}`
- **Isaac:** `Hold the line! We stop / the siphon without / shattering the crystal!{end_wait}`

*Staging: Three-way clash / timed Move & Douse mirror-diversion puzzle; Jezera severs the Compact passage anchor with a cold strike and vanishes before Isaac can question her. See the later combat override for the required Woman in Ash boss.*

- **Jezera (before vanishing):** `A borrowed sun is a / fragile thing. Keep your / hands off the seals.{end_wait}`
- **Ivan:** `The core stabilized—and / the outer mirrors are / warming Duskwatch again.{end_wait}`

### 3F. The Obsidian Expanse — Cinderpost & The Broken Pillar

**Native antagonists: Archon Vaelen & Overseer Kaelen.** Vaelen is the Compact's calculating nationalist mastermind trying to blast open the Broken Pillar's primary seal; Kaelen is his fanatical excavation director who treats ancient warnings as cowardice.

#### Scene 1: Cinderpost — The Halted Dig

- **Cinderpost Miner:** `We hit black glass with / old carvings six fathoms / down and downed our picks.|Overseer Kaelen brought / in Compact blasting / powder to finish the cut.{end_wait}`
- **Isaac:** `He's going to blow open / whatever the ancients / sealed down there.{end_wait}`

#### Scene 2: Upper Entry Gallery — Heart Names Ash

Permanent Phase 1 & Phase 2 anchor; sets `FLAG_ASH_NAMED_BY_HEART` and switches enemy label IDs 655/747 from “Woman in Ash” to “Ash”.

- **Woman in Ash:** `Step aside. One more / strike and this fissure / opens wide enough to | reach a world where / Vale still stands.{end_wait}`
- **Heart:** `And drown everyone / below to do it? You / sound just like her.{end_wait}`
- **Woman in Ash:** `You don't know what I / lost!{end_wait}`
- **Heart:** `I know what happens when / you burn everything down / to chase a ghost.|Stop calling yourself by / a dead girl's name. When / a flame dies, only ash | remains.{end_wait}`
- **Garet:** `Listen to her! The real / Jenna would never trade / innocent lives for hers!{end_wait}`
- **Ash:** `...Call me Ash, then. It / makes no difference to / what comes next.{end_wait}`

*Staging: Ash retreats deeper into the volcanic haze rather than joining Vaelen's suicide blast. The later combat override requires a Heart battle immediately after the naming.*

#### Scene 3: Base of the Broken Pillar — Boss: Archon Vaelen & Overseer Kaelen

- **Archon Vaelen:** `At last—the boy who / carries Weyard's Star / resonance!|Kaelen, set the final / charge! Once the seal / cracks, his Psynergy will | stabilize our bridge!{end_wait}`
- **Overseer Kaelen:** `The ancients broke their / anchors out of fear! / Today we take their sky!{end_wait}`
- **Ivan:** `Stop! The glyphs warn / that breaking this seal / unleashes whatever they | died to lock away!{end_wait}`
- **Isaac:** `We won't let you tear / two worlds apart!{end_wait}`

*Battle: Archon Vaelen + Overseer Kaelen.*

- **Archon Vaelen (defeated):** `If I cannot cross... / neither will you! Kaelen, / blow the main gallery!{end_wait}`

*Staging: Kaelen triggers the charge before collapsing; the central shaft caves in, trapping Kaelen's mining crew right against the hairline rift seal as magma rises.*

#### Scene 4: The Female High Empyror's Final Test & Return to Weyard

Sets `FLAG_BROKEN_PILLAR_CLEARED`; preserves Heart's unresolved fate and Dark Dawn secrecy.

- **Isaac:** `The main shaft collapsed! / Kaelen's miners are / trapped beside the seal!{end_wait}`
- **??? (female):** `A simple choice, boy of / Vale. Break the ancients' / seal, and pull them out.|Or watch the magma / take them while you / guard a stone warning.{end_wait}`
- **Isaac:** `We're not breaking the / seal. {actor_name:2}, / {actor_name:4}—brace the east | timber shaft!{end_wait}`
- **Heart (quietly):** `He didn't take the / bait...{end_wait}`

*Gameplay: Player uses Growth, Pound, and Move along the east side shaft to rescue the miners without touching the central rift seal. See the later combat override for the mandatory partial-HP encounter with ???.*

- **??? (female):** `Every miner saved, and / the seal untouched. Your / restraint is noted.|We will meet again, / {actor_name:1}—thirty winters / after your beacons burn.{end_wait}`
- **Isaac:** `Wait! What about her?!{end_wait}`
- **??? (female):** `Heart's sentence is not / yours to commute. Come.{end_wait}`
- **Heart (looking back once before disappearing into the obsidian haze):** `...Live well, boy of / Vale.{end_wait}`
- **Mia:** `They're gone. And the / rift seal is still / holding.{end_wait}`
- **Garet:** `Come on, {actor_name:1}. Let's / get back to Bleakwatch / and head home.{end_wait}`

#### Scene 5: Ending Bridge — Returning Through the Tunnel Ruins to Weyard

Triggers when ascending the Tunnel Ruins door back into Kalay; preserves The Lost Age continuity.

- **Sarah:** `You made it back—and / the cold draft from the / shaft has stopped.{end_wait}`
- **Isaac:** `The seals below are / holding. No one will / force a crossing now.{end_wait}`
- **Ivan:** `And those people we / helped reach Varethia / have safe ground.{end_wait}`
- **Mia:** `Weyard's beacons are / still waiting, / {actor_name:1}. Babi's ship | is ready at Lalivero.{end_wait}`
- **Isaac:** `Right. Let's set sail— / and find Jenna and / Kraden.{end_wait}`

## 4. Continuity & technical resolutions — pending supplied details

The continuation includes the heading “Closing All 4 Audit Gates” and item 1 “Sarah's Ledger Timing (Bleakwatch -> Silent Threshold):” but no resolution text follows it. Retain all four gates in the review checklist below; do not mark them closed based on the heading alone.

## 5. Phase 1 combat & boss encounter design

### Party level & pacing baseline

- Target levels 28–30 upon entering Hollow Lands (post-Venus Lighthouse), scaling to 33–36 at The Broken Pillar.
- Avoid generic HP sponges. Named native antagonists each have distinct tactical mechanics. The original native-roster note proposed keeping ??? a non-combat observer; this is superseded by the later outsider roster, which expressly requires her mandatory partial-HP test and optional full-HP rematch.
- Mechanics and ability names are design concepts, not existing engine capabilities or allocated IDs. No formations, enemy rows, flags, abilities or balance values are allocated by this specification.

### Native dungeon boss roster

| Location | Boss & support | Mechanics | Counterplay |
|---|---|---|---|
| Silent Threshold | Harbormaster Corvus + 2 Salt-Wardens | Mercury/Venus tactician; defense-piercing Brine Harpoon. Wardens: Venus support, Guard Aura + Bind Psynergy seal. | Eliminate or Silence Wardens first. |
| Sunken Lockworks | Commodore Talia + 2 Iron Keel Marines | Mercury/Mars naval commander; telegraphed three-turn Volley Fire party AoE; Marines buff Mars attack. | Time Mercury/Venus resistance buffs and party healing around Volley Fire. |
| Undertow Cisterns | Prelate Cassian + 2 Harbor Wardens | Venus/Mercury ironclad magistrate; alternating Iron Barricade physical-reflect stance; Mercury healer Wardens. | Use Psynergy/Djinn during Barricade; physical Unleashes during open offensive turns. |
| Cathedral of the Unsetting Flame | High Luminary Solon + 2 Solar Constructs | Mars/Jupiter priest; Blinding Radiance Delusion + Mars AoE; Mars Reflect buffers. | Bypass single-target Reflect with multi-target Psynergy, Unleashes or summons. |
| Broken Pillar | Archon Vaelen + Overseer Kaelen | Vaelen: Jupiter/Venus, Threshold Distortion turn-order shuffle + PP drain. Kaelen: Mars/Venus, two-turn countdown Seismic Charges. | Focus Kaelen to disarm countdown blasts, manage PP against Vaelen. |

The prior Solon roster note specified a subsequent scripted core-stabilization / construct wave rather than a second full boss. The later outsider roster expressly adds the Woman in Ash fight; preserve the stabilization objective while planning a fair recovery opportunity before the next encounter.

### Outsider boss roster (latest approved design supersedes earlier non-combat notes)

1. **Zealandia — Sunken Lockworks: Aja + 2 Iron Keel Defectors.** High-agility Jupiter/Mars blade tactician: Swift Strike, Cyclone Slash (resistance debuff), Vanguard Command (ally buff). Defeated on floodgate catwalk, she blows the lower seawall locks and escapes with her vanguard. Commodore Talia stands down to help lower emergency gates.
2. **Drowned Reach — Last Quays Infirmary: Kegare, wearing Mia's face.** Mercury/Shadow mimic using Mia's sprite/portrait with Kegare nameplate. Mirrors Wish/Ply healing; Undertow and Black Mist AoEs. Yields after defeat, helps Mia and Isaac evacuate patients during Cassian's lockdown, then disappears into the fog.
3. **Namaris — Cathedral Hearth Core: Woman in Ash.** Mars/Venus glass-cannon; Flare Wall, heavy single-target slashes, Solar Siphon self-heal every three turns using the artificial sun. Driven back from the core as Jezera shatters the Compact passage anchor. Retreats to the Obsidian Expanse.
4. **Obsidian Expanse — Broken Pillar Upper Gallery: Heart.** High-speed Jupiter/Shadow assassin; Venom Edge, Shadow Bind stun, Desperate Flurry below 40% HP. Trigger immediately after Heart names Ash and the naming flag is set. Fights from terror of failing ???; beaten back to her side. Her ultimate fate is unresolved.
5. **Obsidian Expanse — Broken Pillar climax: female ??? (High Empyror).** Multi-elemental Rift pressure: Rift Pulse PP drain, Gravity Well Agility drop, Dimensional Rend AoE. Mandatory encounter halts at 50% boss HP when Isaac proves his Psynergy sufficient; no kill or defeat fiction. She withdraws with Heart untouched, with the thirty-winters foreshadowing preserved. Unlock a full-HP optional superboss rematch at the Broken Pillar after lower-world clearance. Post-game access, rematch outcome, rewards and save compatibility require dedicated approval; no outcome may resolve Heart's fate or reveal ???'s identity.

### Encounter implementation gates

- Ten mandatory boss encounters in the proposed new-continent spine (five native formations, five outsider formations), plus the optional full-HP ??? rematch. Existing Varethia fights are separate. Do not allocate formation/ability/flag slots yet.
- The outsider additions require new staging/dialogue transitions; earlier script text remains supplied canon, not proof that the new fights are scripted. Confirm Aja fight precedes seawall sabotage and Talia's defeat/rescue, Kegare yields before the evacuation, Woman in Ash's defeat precedes the final anchor-severing beat, Heart's battle follows naming, and the ??? test is sequenced around the miner rescue and withdrawal without leaving the rescue unresolved. Exact placement of the partial-HP fight is pending author scene approval.
- Benchmark intended party levels, gear, Djinn, summons, classes, resistances and PP. Boss telegraphs must be actionable, timers retryable, and defeat/Continue safe. Avoid forced unavoidable wipes. Shadow/Rift are thematic labels pending a supported engine-mechanic mapping, not new elements.
- The 50% stop must be robust to overkill, multi-hit, summons, status damage, defeat and reload; do not award a kill or allow an unintended second mandatory fight. Rematch availability is lower-world clearance gated and requires a reachable return route.

## 6. Review gates before implementation (not new canon)

- Verify the descent route against the actual post-Venus wharf, Tunnel Ruins and lower-world ship flow. Heart's water-channel reference requires prior knowledge or a neutral fallback; check the optional encounter flag.
- Sarah's ledger publication needs explicit event order so that her line at the sea-gate does not contradict the agreed timing. Caer Vareth's refugee arrival dialogue must wait for the corresponding rescues and Malakor exposure, accounting for visiting Varethia earlier.
- Confirm party-name references in in-world dialogue such as the impersonation scene: use the actual current name where the line refers to the player's Mia, not the editorial speaker labels.
- Talia's timed rescue must communicate the time constraint and support recovery from failure without a permanent softlock; use only available Psynergies and verify in native play.
- Check the broken-pillar return flag, name-label transition, legacy save compatibility, ID/flag allocation, event ordering, map boundaries, entrances/exits, boss difficulty, defeat recovery and Save/Continue before acceptance.
- Native antagonist art, maps, encounters, reward economy, final flag allocation and new outsider battle staging are not implemented by this save.
- Resolve the ending route: the new ending returns through Kalay to Lalivero, while the earlier master design exited via the Western Sea near Contigo/Jupiter Lighthouse. Preserve the newest supplied script as written; do not implement either route until the author reconciles them.
- The original no-self-naming rule is clarified by the new scene: no self-applied name before Heart names Ash; the supplied response accepts the name afterward. Validate actor-name substitutions and label timing in native tests. Heart’s “Stop calling yourself by a dead girl’s name” also requires review against the earlier rule that the woman refuses Jenna’s name; the supplied line is preserved rather than silently rewritten.


## 7. Document validation

All 93 dialogue entries (41 prior + 52 continuation) pass the 26-visible-character / three-lines-per-page check with eight-character actor names. Maximum measured line width: 26. Normalized page notation to |, and added the missing end-wait control to Isaac’s “Wait! What about her?!” to match adjacent lines. No continuation wording changed. Previous two line-wrap fixes remain. Native tests and production implementation are not performed.

## 8. Approved establishment phasing (design only)

Build and validate the ten-establishment core spine first; retain the second town and optional dungeon in each land for Phase 2. Varethia retains existing establishments. No Phase 2 implementation is authorized in the narrative integration.

| Continent | Phase 1 town | Phase 1 dungeon | Phase 2 town | Phase 2 dungeon |
|---|---|---|---|---|
| Hollow Lands | Bleakwatch | Silent Threshold | Mirehaven | Salt-Vein Catacombs |
| Zealandia | Deep Berth Harbour | Sunken Lockworks | Shoal-Market | Rift-Scar Trench |
| Drowned Reach | Last Quays | Undertow Cisterns | High-Roost | Cascade Grotto |
| Namaris | Duskwatch | Cathedral of the Unsetting Flame | Solace-Terrace | Mirror-Foundry |
| Obsidian Expanse | Cinderpost | Broken Pillar | Ash-Harbor | Warning Galleries |

The naming scene must remain in the mandatory Phase 1 Broken Pillar upper gallery even if the separate Warning Galleries map is added later. Alderwatch is in Weyard near Vault, displaced from Zealandia; it is not a Varethian town. The final approved Tunnel Ruins descent/return scripts supersede the earlier conceptual Gaia Falls arrival/upward-current route. The end of Isaac's voyage to the Jupiter Lighthouse era remains a continuity constraint, not a newly implemented route.
