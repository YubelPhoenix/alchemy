# Buried Observatory, Hollow Roots, Forbidden Sanctum: design proposals (for author approval)

Status: proposals only. Nothing here is canon, implemented or scheduled until the author approves it. The three assignments stay open and are never retired.

## Why proposals
- Claude searched every commit on every branch (21,654 commits, 61 remote refs, archived main `d9c078ed3e`), every editor and generator map ever committed, all dialogue TSVs, docs and the Pass 455/456 packages. GPT searched both Library archives (`Ashfall-Main-Sync.bundle`, `Ashfall-Pass247-Consolidated-Recovery.tar.gz`) in Pass 457. Claude cannot open those archives from its workspace; the Main-Sync history is the same history Claude searched (archived main is an ancestor of the current branches). Neither search found a map, scene, flag, message or design note.
- What survives are the author's preliminary concepts (relayed 2026-12-06), recorded on each row as `audit.preliminary_concept`. These proposals build only on those concepts and on lore already in shipped text; every new element is marked as a choice for the author.

All three follow the player-first gate (why the party goes, a legible objective, coherent rooms, a worthwhile reward), use existing Psynergy, sit in existing geography (no new continent or world-map region), keep ???'s identity concealed, leave all six arcs open for The Lost Age, and use the Claude flag range (0xd00–0xebf).

---

## 1. Buried Observatory
Concept: ancient celestial machinery, alignment puzzles, late-game exploration, connections to Heart and ???.

- **Purpose**: an Alchemy-era instrument that once tracked the lighthouses' light, half buried by the desert. It gives the late game a place to explore that answers a question the Rift raises and never follows up: what the Apollo Lens was (Heart and ??? argue about it in the Rift, 11066–11085, and Isaac's party knows nothing of it, 11108–11110).
- **Where (choose one)**: (a) Suhalla Desert, near the site of Heart's battle (suhalla_desert.c), entered after that battle; (b) beneath the Babi Lighthouse approach, entered after the lighthouse sequence. Both are late-game areas the party already visits.
- **Objective**: realign three lens arrays so the instrument shows where its light was sent. Each array is a room; solving all three opens the central dome.
- **Puzzles**: rotating star dials pushed with Move (the generator's native Move puzzle); lens pillars pushed with Force to bend a beam; Reveal to read constellation marks that say which alignment is right. Multi-level dome (elevation work below).
- **Encounters and reward**: an original guardian, a lens automaton; optional, with a defeat return to the entrance. Reward: one late-game equipment piece and a lore record (no new Djinn).
- **Narrative**: the record names the Apollo Lens as one of several instruments and shows that someone used this one recently. If Heart was defeated in Suhalla, a short callback in her register (no new Heart scene without approval). ??? is not identified; at most a trace like the Rift traces. Nothing resolves Heart's or ???'s arcs.
- **Author questions**: placement (a) or (b); whether the Apollo Lens may be explained at all, and how much; guardian yes or no.

## 2. Hollow Roots
Concept: an underground woodland dungeon beneath Kolima Forest, plant-based puzzles, an original guardian.

- **Purpose**: the curse on Kolima did not end at the surface. After Tret is healed, the roots below the forest are still sick, and the villagers' wells taste of it. It gives Kolima's mandatory story (currently under 5% mechanical change) an optional consequence.
- **Where**: an opening in the existing Kolima Forest (kolima_forest_tree / kolima_forest_glade area), available only after `FLAG_KOLIMA_CURSE_LIFTED`. No new world-map icon.
- **Objective**: reach the heart of the root system and clear the blight that feeds on what the curse left behind.
- **Puzzles**: Growth on sprouts to make vine bridges and ladders; roots that raise or lower a pool when moved, so water levels change across several rooms (multi-room state); Reveal to find the rot spreading behind walls. Requires the generator's water-level and Growth work.
- **Encounters and reward**: blight creatures in two rooms; an original guardian, a root-bound beast grown from the curse's residue (not Tret, not a Kolima villager). Reward: equipment suited to Kolima's level band and the wells cleared in Kolima (village dialogue changes).
- **Narrative**: ties to Tret and the root defense already in the mandatory route. Optional link to Aja: shipped text says she offered McCoy timber (12146); her men surveying the forest's wood would fit her established method (documents and supply, not force). Only with author approval.
- **Author questions**: is the Aja link wanted; is a returning visit to Kolima acceptable for the reward.

## 3. Forbidden Sanctum
Concept: ritual mechanisms, hidden knowledge, story-driven exploration. Distinct from Namaris' Sanctum of the First Silence (Pass 419 survey).

- **Purpose**: a sealed place where people once tried to use Alchemy through ritual rather than Psynergy. Its records explain, in fragments, why such knowledge was sealed. It is where the convergence of worlds stops being only atmosphere: the rituals here are the closest thing in Weyard to what the Umbral Rift is.
- **Where (choose one)**: (a) reached from the Umbral Rift's optional Ritual room (umbral_rift.c), as its far side; (b) beneath Imil or Mercury Lighthouse's lower floors, mid-game. Option (a) keeps it inside existing geography and strengthens the Rift.
- **Objective**: restore four ritual circles in the right order to open the inner archive.
- **Puzzles**: each circle needs a Psynergy it once channelled (Frost, Growth, Move, Reveal) in a sequence read from inscriptions; wrong order resets the circle. Hidden rooms found with Reveal. Story is told by records, not by a new character.
- **Encounters and reward**: few battles; one ritual guardian. Reward: a lore record and a non-combat item (author's choice).
- **Narrative**: the records describe attempts to open a way between worlds and what it cost. They must not reveal ???'s identity or explain her; at most they show that she knew the place. The Vengeful Wraith stays separate. Sequel material stays open.
- **Author questions**: placement (a) or (b); how much the records may say about the convergence; whether ??? may have been there.

---

## Shared generator work (Claude)
Elevation with cliffs on all four sides, several levels, bridges and waterfalls; Force, Frost, Growth and Reveal puzzles; water levels and multi-room puzzle state; mixed-tileset art from distinct sources (needed for the Observatory and Sanctum). These are already Claude's assignments; they will be built so these dungeons, not demos, are their first users.

## What happens on approval
For each approved dungeon: answer its manifest fields from the approved design (still open until then), reserve scenes and flags, generate the layout, then the same native gates as every location. Until approval nothing is built and the rows' dates do not move.

## Author decisions (2026-12-06)
All three proposals approved. Open choices settled:
- Buried Observatory: Suhalla Desert, near the site of Heart's battle, entered after that battle.
- Forbidden Sanctum: beyond the Umbral Rift's optional Ritual room.
- Apollo Lens: the Observatory's records name it as one of several instruments and hint that someone used this one recently; no full explanation.
- Hollow Roots: linked to Aja as a light trace of her timber and supply campaign (her men surveying Kolima's wood); no new Aja scene.
Still to settle when each is built: guardian art and battle data (GPT owns formations), rewards (from existing items unless the author wants new ones), exact scene and flag allocation (Claude range 0xd00–0xebf).
