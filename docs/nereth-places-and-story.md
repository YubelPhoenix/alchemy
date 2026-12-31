# Nereth: places, dungeons and the final enemy

Decided 22 December 2026. The author asked Claude to decide the amounts and the antagonist. Adds to `nereth-master-architecture.md` and
`nereth-islands.md`; where they differ on how many places there are, this file is newer. Nothing marked "new" is built.

## The rule for every new place (the author, 22 December)
"We need every new place to be rich with story and have a reason to go there." Nothing is built, or called finished, until it answers all five:
1. **Why go?** Someone needs help, or something is wrong, and the player hears it before the place opens.
2. **Who is here?** At least one person with a loss or a want of their own.
3. **What is found?** One discovery that changes what the party thinks, shown in the room and not only told.
4. **Who reacts?** Isaac, Garet, Ivan and Mia speak; people remember afterwards what the party did.
5. **What does it leave?** A thread to the next place, or to the main story.
Hollow Crown is the first built to it. The Sepulcher, Caer Vareth and Dunrath are to be checked against it too.

## The final enemy: Archon Vaelen
(A woman: the author, 23 December. "Golden Sun needs a female villain.")

Her look (draft art, not in the game; `tools/ashfall_devkit/battleforge/creatures/vaelen.py`): built on the same figure as Maelis and with a sword, as the author asked. White gown to the ground, gold hair and a crown of rays, a blade of light.
Heads, for Maelis and Vaelen (`heads.py`; the author, 23 December): drawn whole, not patched. Eyes follow the original battle art: one upright line with its colour and white beside it, the far eye a line at the edge; no lashes, no mouth. All three women breathe: `frame 0 26, frame 2 12, frame 4 26, frame 2 12, loop`.
In the game's tables since 23 December (rows 208 and 209, animations 588 and 589), with their own moves; no fight calls them yet. Vaelen: Crown of Rays, No Room for You, Left Behind, My Chosen Few. Maelis: Quiet Knife, Sealed Order, Winter Tax, Shut the Gates. Their effects still borrow the originals'. A leader stands in the middle (the author): layout 2, and the first in `memberIds` is the middle one.
On the map: sprites 590 (Maelis) and 591 (Vaelen), `sprites/story_people/nereth_women.py write`.
She leaps to attack (the author). Frames 20/21 are the leap; tried in a real fight in the practice build, standing in for Veyra. Settings that worked: sprite row as the Siren's (draw 2, adjust_y 4), `.attackHop = 6`, attack pose `frame 20 13, frame 18 4, frame 8 4, hold`.

"A dying house has no duty to its neighbors." Nereth is dying; she means to break the seal, take her chosen few up to Weyard and leave the rest.
She belongs to this world and was meant to protect it, and she makes it Isaac's fight: she would arrive as an invader.
`???` is not the enemy here. She is present at the end, is not defeated, and withdraws with Heart (master architecture, M5).

**She is felt from the start:** her seal on Corvus's papers (Hollow Lands), her voice at the Lockworks (Zealandia), and one calm meeting in Namaris
where she offers Isaac a place among the saved. No fight before the Broken Pillar.

**Varethia already holds her first crime.** In the shipped text a steward ordered the threshold opened, and another living man crossed wearing the dead
king's face (13947-13950). The culprit is unnamed (13431). It was the Compact's first trial: the steward acted for Vaelen. This answers an open
question without changing a line; reveal it later, in Namaris or at the Broken Pillar, never in Varethia.

| Land | Who signed the Compact | What they gave up |
|---|---|---|
| Varethia | The steward, in secret | Its king |
| Hollow Lands | Corvus | Townsfolk, sold as test-walkers |
| Zealandia | Undecided (Talia turns to the party's side) | A town, sunk by the drills |
| Drowned Reach | Cassian: there was not room for everyone, so he drew lots; his daughter's name came up, and he keeps to it | The lower terraces |
| Namaris | Solon, who already regrets it and helps the party | His people's heat |
| Obsidian Expanse | Kaelen, Vaelen's most trusted knight (the author's own sheets, 30 December 2026; "i think she needs a bigger role instead of being one off"; the part below: "whatever works best"), trapped below with the miners and her little sister: Vaelen left her behind too | The miners |

Atropos supplies the lives the drills run on. The Wraith has watched one world end and knows what breaking the seal does; she may warn, never explain.

**What it does above.** Her openings are the cause of the convergence (current canon, section 2). So Nereth is not a side story: it explains the Rift and the
people who came through. Sarah comes down after a rumour of a missing girl. Signs above: a humming violet crystal in the graveyards of Imil, Altin and Tolbi, larger each time, and in Lalivero two missing stonecutters, then tremors and a cold well (14052-14054).

## Weyard's own in Nereth
(The author, 23 December 2026: "remember how ??? heart ash jenna sarah jezera and kegare fit into nereth", then "yes fix this" to Sarah's move and Ash Jenna's reason.) Only the gate and what is marked built is in. Each needs lines for having met her above and for not; nobody repeats what she has already said there. Draft lines are shown to the author first; Heart's and `???`'s always.

| Who | Lands | What happens | What it follows from above |
|---|---|---|---|
| **Sarah** | Lalivero (with Cale), Zealandia (her last: she takes Elin home) | (Lalivero built, 23 December: `LaliveroInteriors_TalkToCale`.) She carried the scholar down from the lighthouse to the Sanctum, where Cale has been since spring. He tells her of a fair-haired girl from above, put on the salt boat to Zealandia; it was in spring, so it is not Sheba. Isaac gives her Corvus's thirty-one names. She comes down to Deep Berth and asks at every boat. The girl turns out to be somebody else's daughter, and Sarah takes her home. | Her list of the missing (11506), the lamp oil and search boats (11446, 11562), "I won't take anyone away from their home on a guess" (11483). Never say what Sheba is to her |
| **Kegare** | Zealandia, Drowned Reach | In the harbour a healer called Mia is treating lock workers, and it isn't Mia. She is doing it properly. In the Sealed Infirmary she stays with patients everyone else has left, and helps carry them out. One asks her name, and she gives her own. | "I wish he'd asked me my name instead" (11631), "Just this once" (11653). If she was never fought above, the Infirmary holds the fight; if she was, there is none |
| **Heart** | Drowned Reach, Broken Pillar | She scouts the falls on `???`'s orders and wants the party gone. At the Pillar she names Ash Jenna: "Ash". | Isaac's likeness to Matthew; her fear of `???` is never admitted |
| **`???`** | Gate (built), Drowned Reach (seen only), Broken Pillar | She studies the breach. At the Pillar she tests whether Isaac saves the miners or stops Vaelen first, halts by her own choice, and leaves with Heart. | Gate scene 14123-14149, unchanged |
| **Ash Jenna** | Hollow Lands: nothing. Namaris: her land | She is draining the false sun to force a crack open. Her world is gone and she knows it. She wants to call through once more, and can't bear that nobody will answer. People below are freezing for it. | "I called for them. I kept calling. No one answered" (10897), "No one made me" (10899). She is not made kinder; her fear of being alone shows |
| **Jezera** | Namaris, Obsidian Expanse (optional duel) | She breaks what Ash Jenna built, because she wants the fire herself and dislikes waste. The people are warm again; she would be insulted to be thanked. | Proud, never kind; keeps her cloak and has no name unless Nythera's reveal was seen |

## 38 places
Open ground on the design map, against Varethia: Namaris 109%, Hollow Lands, Obsidian Expanse and Drowned Reach about half each, Zealandia a fifth.
About 14 are full towns and dungeons, 12 medium, 10 one or two screens. Not more: Nereth should feel dark and lonely between its lights. Roads that lead
somewhere, far landmarks, hidden chests, Djinn and each land's own monsters fill the space between.

- **Varethia (9):** Port Veylan, Eldermere, Caer Vareth, Dunrath, Hollow Crown, Sepulcher (in); new: a farm village without sun, a forest dungeon, a refugee camp.
- **Hollow Lands (5):** Bleakwatch, Silent Threshold, Mirehaven, Salt-Vein Catacombs; new: the Weighhouse.
- **Zealandia (4):** Deep Berth Harbour, Sunken Lockworks, Shoal-Market, Rift-Scar Trench.
- **Drowned Reach (7):** Last Quays, Undertow Cisterns, High-Roost, Cascade Grotto; new: the Sealed Infirmary, and (the author, 24 December 2026: "only two this place is big", then "ok") the Lower Quays, the flooding town where those who lost the lots live, seen under water and again dry; and Reedhaven, on the long western beach, families who would not put their names in the bowl, who build the boat to Namaris. Their lines are shown to him before they are built. No more than seven.
- **Namaris (8):** Duskwatch, Cathedral of the Unsetting Flame, Solace-Terrace, Mirror-Foundry; new: a town whose heat was taken, a violet forest, a canyon dungeon,
  a southern port. North, middle and south must look different.
- **Obsidian Expanse (5):** Cinderpost, Broken Pillar, Ash-Harbor, Warning Galleries; new: the Lava Altar (Atropos).

## 18 dungeons, one idea each
Original Broken Seal Psynergy only. Each must show the Compact's damage or reveal a character; one that does neither is cut. No two may share a look.

| Dungeon | Idea |
|---|---|
| Dunrath, Hollow Crown, Sepulcher | Kept as shipped: Force and the hidden passage; Reveal at the sealed arch; epitaphs, weight and statues |
| Forest dungeon | Growth and Whirlwind change the paths |
| Silent Threshold | A tide that rises and falls with Move and plates |
| Salt-Vein Catacombs | Douse melts salt walls; some hold the roof up |
| The Weighhouse | Cloak past guards, free the people |
| Sunken Lockworks | Locks flood and drain the whole building |
| Rift-Scar Trench | A long climb down as the light fades |
| Undertow Cisterns | Currents; Frost makes footholds |
| Cascade Grotto | Ways behind falling water |
| Sealed Infirmary | No monsters. Mind Read, and the Wraith |
| Cathedral of the Unsetting Flame | Mirrors carry the false sun's light |
| Mirror-Foundry | Mirrors again, and your own light blinds you |
| The canyon | Wind and rockfall; Halt and Lift |
| Broken Pillar | The last climb, everything learned |
| Warning Galleries | Murals of Nereth's true history |
| The Lava Altar | Short; ends with Atropos |

## Order
Varethia first, as the standard; then the Hollow Lands. The author plays both before the other four are begun. Each land is finished before the next.

## Narrative check, 22 December 2026
Read against the shipped dialogue after today's decisions. Automatic checks: no findings.

**Light and seasons.** Eldermere and Caer Vareth speak of spring, winter, harvest, fresh fruit, dusk and "the night the stars changed" (13294-13341), and Port Veylan
of dawn and dusk, though Nereth has no sun. Rule: the crystal roof is their sky. It brightens and dims, which they call day and night; its cold part of the year is
winter; its lights are their stars. The lower world is already drawn with a roof that breathes. The old man on Port Veylan's quay tells the player so on first talk (14050-14051).

**One town in two worlds (fixed, R664).** The relief boat once offered in Lalivero sailed the surface sea to Port Veylan, which is also in Nereth. The boat, its offer and the
surface icon are gone. A save that held the boat is set down safely east of Lalivero. The copy of Varethia's land in the surface sea is plain sea again (the author's
decision, 22 December); the original drifting island beside it, where the ending is played, stays. Port Veylan's dispatch and medicine errands now go to Harbour Mercy, below.

**The steward.** Varethia's court still means to hear the steward herself (13950). She is a woman, human, and carries a sword (the author, 23 December). Keep her answer, and Vaelen's name, for later; do not close it in Varethia.

**The Wraith.** Her Rift lines, the lake, the summit and "that day" agree. **Atropos** says she does not know how she arrived (11225): she must not learn it before the end.

## Fixed on the way
13495 (Dunrath's freed prisoner) spoke of seeing the sky again; Nereth has none. It is the harbor lights now.

**The Endless Stair (approved by the author, 22 December; after the Sepulcher).** A place between the Tunnel Ruins' door and the Hollow Lands, so that the way to Nereth goes
down. Three parts, always walked down the screen: a dark landing in the ruins' stone; a long stair round a shaft where the stone turns to violet crystal, with what the
three missing people of Lalivero left behind and a tremor from below; an overlook with the first sight of Nereth (crystal roof, purple sea, the ship at the shore) and a
short scene, then the Hollow Lands. No puzzle, no boss. After the first trip a crystal on the landing goes straight down or back up. Opens from the crack in the
Tunnel Ruins' first room; old saves stay safe.
The light goes with the sun (the author, 23 December 2026): every flight is darker than the one above, from the ruins' own light down to the lamp the
party carries, until the violet of the crystal is the only colour left. Coming back up it returns the same way.

**Drawn anew, 24 December 2026** (`map_factory/stair_road.py`): one winding road, no brothers, no lantern. What follows is the first version.

**Built, 23 December 2026** (`map_factory/endless_stair.py`, `scene/endless_stair.inc`): one place, ten ledges and ten stairs (five flights), from the crack to a balcony over Nereth's sea and moon. The background is darkened by how far down the party stands, so the light goes with every step; people stay lit, and the crystals, on a layer of their own, shine. On the way: the brothers' tally, Tobin's lamp burned dry, Tobin's arrow ("Aldo, I can hear water"), a tremor, and the first sight of the moon. A crystal at each end joins the two after the first walk.

**`???` at the gate stays as written (the author, 23 December 2026).** More hints at Dark Dawn were tried and dropped: her scene (14123-14149) is established. Do not add to it.

**What the names mean (the author, 23 December 2026).** Nereth is the whole world below. Varethia is one land in it, and the only one that works so far; the Hollow Lands, the Obsidian Expanse, the Drowned Reach, Zealandia and Namaris are lands of Nereth still to be built. "Finish Varethia" is a task; "finish Nereth" is all of them.

**The Lost Age first (the author, 23 December 2026).** Its maps, about 300 of them, are in `games/tla`. The dungeons still to rebuild and every new land take their look from there That means its plants, furniture and buildings too, not only its walls and floors (the author, same day): no bare land and no empty rooms. **Borrow the pieces, never the map** (the author, 23 December): a house, a tree or a wharf comes over whole, but the shore, the streets and the rooms' furnishing are our own, laid with `map_factory/tla_pieces.py`. Port Veylan is the first town made this way.
before Broken Seal's own places are used again, so that nothing below looks like a place the player has already walked through.

**Nereth has music of its own (the author, 23 December 2026; after the places are built).** New pieces for the original game's own instruments; nothing from Weyard's soundtrack
plays below. First a list of what each place plays now, then themes for the sea, the towns, the tombs and the battles, heard by the author before they go in.

**Why the party goes there (rewritten and built, 22 December 2026; the author: Nereth must come before the Fusion Dragon).** Only Lalivero, the ship and the ending follow
the dragon, and Babi Lighthouse has fallen by then. So the way in is a crack in the first room of the Tunnel Ruins, which every player crosses. `???` waits there once her fight
at Venus Lighthouse is over (her door scene: `ashfall-current-canon.md`); until then it is a hairline that hums, and Ivan names the woman outside the lighthouse. When she has
gone, Aldo the stonecutter falls out with a month's beard and a lamp lit that morning, and asks for his brother Tobin. Tobin is in Port Veylan, humming at his work; Isaac's
answer decides whether he goes home or stays. The crystal in the graveyards carries a man who says "I'm not tired": the crypt keeper's eldest son, who is told so in Hollow Crown.

**Varethia played through (23 December 2026).** No dead end from Eldermere's petition to the court in Caer Vareth. Monsters added to the open ground, Hollow Crown's
inner hall and the Sepulcher; towns, Dunrath and the keepers' hall stay quiet. (The ship was left alone at first; see battles at sea, below.) The registrar now points at the guardian, because the steward's
order, the best discovery in the land, lies behind it.

**The class names are Ashfall's own (the author, 23 December 2026: "names that aren't edgy and make sense for the story now").** Isaac: Valeborn, Wayfarer, Stoneward,
Sealkeeper, Pathfinder. Garet: Kindler, Emberhand, Torchward, Flamekeeper, Sunbringer. Ivan: Listener, Windreader, Mindseer, Stormcaller, Skyseer. Mia: Healer,
Tidekeeper, Springward, Lightmender, Wellspring. The rest are trades and callings of people in this world (`classes.c`). New names keep to that: no night, shadow, blood or war.

**The moon that never sets (the author's idea, 23 December 2026).** Nereth has no sun, but one great pale moon stands in its crystal roof. It never sets and never moves; the
roof around it brightens and dims. It is the light people see by. Shown in the open ground's battle picture (`nereth_backdrop.py`), told by the old man in Port Veylan (14051).
What it really is stays unsaid in Varethia. OPEN, for the author: its secret, and where it is told.

**Caer Vareth's rooms (23 December 2026).** The nine huts are gone; all nine are our own arrangements of the Lost Age's palace (map 191, `caer_vareth_rooms.py`), and each shows what
its person says: two tables kept apart, a son's bed made and not slept in, tapestries by the banner mender, beds and a pot in the refuge, a court before stone kings.

**Day and night in Nereth (checked in play, 23 December 2026).** The day clock keeps running below, but nothing there follows it: towns, streets and battles are the same pixel for
pixel at noon and at midnight; on the surface the same test goes dark. The clock may move people (their day is the roof brightening), never light or shade. Caer Vareth's old
sun shade and its smoke without a chimney are gone.

**Nereth's own enemies (the author, 23 December 2026).** Nereth is an endgame world: its enemies are new, use The Lost Age's late creatures, and grow with the party's level.
They must make sense to look at; the standard is Menardi Atropos: one creature, changed only by what its life did to it. Start from who it is, keep real materials (bone, cloth,
metal, fur), and never join parts that could not belong together or tint a whole body. First four drafts (`battleforge/creatures/nereth.py`, art only): Tomb Guard, Court
Recorder, Pale Jackal, Roof Drake.

**Lost Age strength is not ours (the author, 23 December 2026).** Monsters found in both games have the same HP, attack and agility at the same level, up to about level 35.
Above that The Lost Age jumps, for a party of eight with up to nine Djinn each; ours is four with seven. So take its art and ideas, never its late stats. Party
measured in play, HP/defense for Isaac and Ivan: level 30 515/228, 267/124; level 35 669/261, 339/148; level 40 759/270, 381/162. Start for an ordinary Nereth enemy:
level 30 attack 327, defense 138, HP 400; level 35 406, 160, 460; level 40 452, 174, 505; enemies move along that line with the party's level. Test by fighting.

**Size and place on screen (the author, 23 December 2026: "TLA enemies are scaled differently", "the x axis is different").** The art and its sprite rows match The Broken
Seal's; the battle code does not. The Lost Age sizes monsters one by one (`recon/tla/en/main/0811a7ac.c`; its case number is the row in `enemies.tsv` plus 8): wolves 1.15,
1.2, 1.25; sea dragons 1.25; scorpions 0.75; Minos and the demons 1.1; Dullahan and the Sentinel 1.3; all others 1.0 unless listed. It also stands nine big ones at x -50
instead of -80 (`Summon_LayoutPositions`: Kraken, Fusion Dragon and the seven Serpents); ours does so only for the first two. An import therefore needs three things besides its
art: its size in `placement.c`, its x in `BattlePlacement_LayoutEnemies`, and its foot line (`ashfall-enemy-battle-alignment.md`). Judge it in a real battle beside the party.

**Riders (the author, 23 December 2026: "for example Karst battle sprite riding wyvern").** The good way to combine: two whole creatures that belong together, each keeping its
own size (mount 1.75, rider 1.0), the rider seated with one leg behind the mount and the weapon in front. Draft: `battleforge/creatures/rider.py`, art only. OPEN, for the
author: whether the rider is Karst herself, and if so how she comes to be in Nereth.

**A recolour is not a new enemy (the author, 23 December 2026: "just palette swapping is boring").** (Creatures modelled from nothing were tried and turned down the same day: they look too strange beside the game's own sprites.)

**How Nereth's enemies are made (the author, 23 December 2026).** Always a real battle sprite, all its frames kept, changed enough to be somebody else: new colours AND a new
weapon, horns or gear, a new name, its own moves. People and beasts alike. The first, and the measure: Karst with yellow hair, all in black, a sword for her scythe ("this looks
cool", "this is what I want you to do"). Tools: `battleforge/creatures/swordswoman.py`, `beasts.py`. In the game: Dusk Wolf, Horn Raptor, Wyvern, Little Death, Headsman (the
Lost Age beastman, black-furred, with the crown's axe), Soul Army, Crown Armor; the Royal Sentinel is now The Lost Age's Sentinel. All grow with the party (`Nereth_MatchParty`).
**Veyra**, the swordswoman, is finished as a fight but no scene starts her. OPEN, for the author: her name, who she is, and where she stands.

**Every Nereth enemy has moves of its own (the author, 23 December 2026: "make sure they have move sets").** Nineteen named moves, abilities 540 to 558, on the game's own
attack animations. Veyra: Moon Cut, Silencing Cut (may seal Psynergy), Crescent Sweep, Last Light after a round of waiting. Headsman: Verdict lowers one person's Defense,
Execution follows next turn, so the marked one should defend. Horn Raptor: Gore, Ember Rush. Dusk Wolf: Dusk Howl, Pack Bite. Wyvern: Roof Dive, Pale Breath. Little Death:
Grave Whisper, Snuff Out. Soul Army: Shield Line, Long Spear. Crown Armor: defends, then Empty Blow. Royal Sentinel: Royal Decree, Tomb Gate. All seen working in battle.

**Battles at sea (the author, 23 December 2026: "we should have shipping battles... check how tla does it").** The Lost Age counts the ship's distance as it counts steps, takes the
monsters from the sea's own zones, and fights on the ship's deck. Nereth now does the same: zone 135, a little rarer than on land because voyages are long, on our deck by moonlight
with a lamp in the cabin (`nereth_deck.png`). After a battle the ship is where it was. **Wrecker**: an angler that lures ships with its light and boards them (Boarding Hook lowers
Defense, False Light blinds). **Reefback**: alone, two actions a turn, crystal reef on its shell (Hull Breaker, Black Tide). **Lamp Jelly** (Lamp Sting may stun).

**Custom battle backgrounds are welcome (the author, same day: "don't be afraid to make custom battle backgrounds").** The tombs and the crown's halls still use Sol Sanctum's.

**What stands between Ashfall and 10/10 (agreed 23 December 2026: taken up with the author once Varethia's rooms and the Endless Stair are done).** 1) a full playthrough by the
author, Vale to Venus; 2) plain voice for Tolbi to Venus; 3) places that still look borrowed; 4) Veyra's story; 5) Nereth's own music. No new land before then.

## The people of Nereth (the author, 23 December)
- Every enemy breathes while it waits, and faces the party (the author, 23 December 2026). All of the body, not only from the belt up: knees, hips and cloth move, before and behind. Swords swing without a white arc behind them. Moonlight on water is a glow, never drawn strokes. A sprite row copied from the Lost Age with draw 22 is mirrored: use 2, with adjust_y 4. Checked by `tools/qa/test_enemies_breathe.py`.
- Nobody unimportant may wear the face of somebody important: no Lady McCoy, Garet's or Jenna's family, Iodem, Heart and so on for passers-by, here or in any place of ours.
- Nereth's people are new: a head from one Golden Sun or Lost Age townsperson on another's body, in cold, plain cloth (`tools/ashfall_devkit/map_factory/nereth_people.py`). Add more there rather than using the same ones again.
- Somebody who appears in two places keeps one look (Orrin, Nell, the pilot, the lamp's mother and son).
- Heart on the map (approved 23 December): straight pink hair, one curled horn on her right side, hair over the damaged left side of her face, blue jacket, black skirt and gloves, no mouth. Facing left she shows her left side: no horn.
- ??? (approved): cap, long silver hair, black cape lined red, no halberd, no mouth. A black shape until she turns at the crack to Nereth.
- In battle ??? holds her gun-blade and never strikes with it: she is holding back (the author, 30 December 2026: "with ??? she is holding back"). Her rifle attack and her dash are gone for good. Don't take the weapon out of her hands, and don't have her say why.
- The Vengeful Wraith (approved): black torn cloak, red jewel, purple eyes shining in an empty hood; Karis's short white dress, dark stockings and white boots under it. Still a black shape where she is only glimpsed.
- Menardi Atropos (approved): Menardi's own sprite in her battle colours, nothing redrawn.
- All four: `tools/ashfall_devkit/sprites/story_people/build.py`.

## Veyra (the author, 23 December)
She is the crown's own sword in Varethia, sent after the party once they have found the steward's order. The author is glad to have new characters made where the story needs them. Her fight is finished (row 200); her scenes are still to be written and shown to the author. The steward herself stays offstage.

### Veyra's scenes (shown to the author and built, 23 December; `Veyra_*` in src/field/story_scenes.c)
She swore to the old king and carried his coffin. Then the king "came home", and she kept taking orders, because the alternative was to say it out loud. She is fair, tired and dangerous; not a villain. The impostor and the steward stay offstage. The author's rules hold: Isaac leads, plain voice.

**1. Caer Vareth, once the petition is filed.** A guard is emptying a fruit cart.
- Guard: This flour's late. That's a fine. I'm taking half.
- Veyra: The north gate shut at dusk. He waited outside, like he was told. / You can't fine him for that. Put it back.
- Guard: ...Yes, Veyra.
- Garet: Who's that?
- Cart seller: The king's sword. She's the only fair one left up there. / She carried his coffin, you know. And then he came home. / She hasn't smiled since.
- Veyra, passing Isaac: You're not from here. Be careful who you show those papers to.

**2. At the hearing house, with the steward's order from the Sepulcher.** She is standing in front of the door. The party cannot hand it in without meeting her.
- Veyra: Stop there. You've been in the kings' tomb.
- Isaac: You followed us?
- Veyra: I was told to wait here for whoever came back. Give me the paper.
- Isaac: Do you know what it says?
- Veyra: I know who wants it.
- Ivan: The steward signed it. You should read it.
- Veyra: That's not my job.
- Mia: You carried the king's coffin. They told us.
- Veyra: I did. I helped bury him. / Two days later he walked past me on the stairs. He didn't know my name.
- Garet: And you didn't tell anybody?!
- Veyra: Who would I tell?
- Isaac: We're not giving you the paper.
- Veyra: No. I didn't think so.
The fight.

**3. After the fight.**
- Veyra: ...Read it to me.
- Isaac: "The first king is dead. By the steward's order, open the threshold."
- Veyra: What day was that?
- Ivan: The day of the funeral.
- Veyra: I was still standing at the grave. / I swore to a man. Not to his face.
- Garet: So... are we under arrest?
- Veyra: No. Take it inside. Nobody's going to stop you at this door.
- Isaac: What about you?
- Veyra: I'll be standing in front of it.

**4. Afterwards, on guard at the hearing house.**
- Miller named: The miller signed his own name. That's braver than anything I did.
- Unsigned: There's no name on your petition. Good. They can come and ask me.
- After the hearing: The steward hasn't sent for me. She knows where I am.
- Mind Read: The king always asked about my mother. This one never has.
- Once, with the old king's ring: He gave me this. I want it to go somewhere far away from here. (reward, to be chosen)

### Places that still copy an original room (measured 23 December, `tools/qa/map_graphics/borrowed_maps.py`)
Done: the ten houses of Blackmere, Veilrest and the Parish (`house_rooms.py`); the four homes of Moonlight Village (`moonlight_rooms.py`).
The observatory's exterior is its own valley now (`observatory_land.py`).
Alderwatch's seven rooms are done (`alderwatch_rooms.py`).
To do, worst first: Nythera's access hall (59%), the Umbral Beacon (56%).

### The steward, Maelis (23 December; the author likes her; in the game: her office, not her)
Shipped text she must fit: the king named no heir (13353), two claimants send orders under two seals (13297), the throne is empty (13327), one seal was made after the burial (13351).
The king died with no heir and the lords were already quarrelling. Vaelen told her the threshold could bring him home. She signed the order (13947), and a stranger
walked out with the king's face. She knew when he spoke. She backed him anyway, hoping it would hold the country together; half of Varethia would not have him, and it split
into two seals. She kept choosing it: the miller watched, the man who refused the second levy sent to Dunrath.
- Varethia: offstage. After the record is filed, her empty office (below).
- Namaris, later: under Vaelen's protection; Veyra is there and asks Vaelen herself, "Did he know my name?" (one scene with Vaelen's offer to Isaac). Vaelen's no is what breaks her. She goes home to the court; the verdict is never told.
Battle slot 421. Art: battleforge/creatures/steward.py (20 frames, from the Siren, her own sword attack).

#### Her office (approved by the author and built, 23 December: `Office_*` in src/field/story_scenes.c, room NorthroadCaerVarethIn10)
Opens once the order is on file and the party has left the hearing house and come back. Before that the door says it is the steward's and locked. Nobody is named.
A small room behind the hearing house. Opens on the next talk with the registrar after the Sepulcher record is filed.
- Registrar: We sent for the steward this morning. Nobody can find her. / You found the order. You should see her office before we clear it.
- Isaac: Where is it?
- Registrar: The door behind me. I had the lock taken off.
In the room, in any order:
- The hook: There's an empty hook on the wall. Something long used to hang here. | Garet: She took a sword with her. That's not good.
- The cup: Tea. It's cold, and nobody's touched it. | Mia: She left in a hurry.
- The ledger: "Eldermere. The miller has a copy. Have him watched." / "Refused the second levy. Send him to Dunrath." | Isaac: She wrote these herself. | Garet: So she knew about all of it!
- The letter, last: "Your Majesty. They started fighting over your chair before you were cold." / "I was told there was a way to bring you home." / "He has your face. I knew when he spoke. I should have" | Ivan: It stops there. | Mia: She's scared. | Isaac: I know. She still did it. | Garet: Who told her there was a way? | Isaac: It doesn't say.
Back at the registrar:
- Isaac: She's gone. There's a letter. It's to the king.
- Registrar: ...I've had lunch with her every day for six years. / I'll keep it with the order. Thank you.
- Registrar, again: We're still looking for her.
- Registrar, Mind Read: She asked me once what happens to people who lie to the court. I thought she meant somebody else.
- Veyra, once they have seen it: She left? / I never thought she'd do that.

## Nereth's music (the author, 23 December)
"You must use Golden Sun's native instruments. Overworld, towns, ship, battles, boss battles, etc. We have to try and mimic the feel of Golden Sun music as close as we can." "Even the villains need themes
like Saturos and Menardi. Audio needs to let players know this isn't Weyard." The author hears each piece before it goes in.
- **Rule:** only the voice groups already in the game; new tunes written the way those songs are written, never remixes or copies of them.
- **Not Weyard:** lower, slower, emptier. Lone flute and harp, low strings, far bells, long rests, minor modes that do not settle. One short tune runs through every piece.
- **Set:** overworld (first; it sets the feel), towns, ship, dungeons, battle, boss battle.
- **Villains:** a scene theme and a battle theme each. Vaelen: calm, beautiful, slightly wrong. Maelis: a piece of Vaelen's tune hidden in hers. Veyra: her own.

## The Hollow Lands: story (approved by the author, 23 December)
**Built so far:** part 1, Bleakwatch (`scene/bleakwatch.inc`, `map_factory/bleakwatch.py`, `bleakwatch_rooms.py`). Wen's letters, then the old raker's (Mia sees one hand wrote both), then Corvus, whom Ivan reads. It ends at the Weighhouse's gate.
Part 2, the Weighhouse (`scene/weighhouse.inc`, `map_factory/weighhouse.py`): two guards who turn the same way round each time, passed by counting or by Cloak on the dark floor. In the ledger the next page is already filled in: Harrow, the third guard's own house. He lets them through. The nine leave for Mirehaven, and say that Cale was walked to the Silent Threshold. Nobody in town has heard about the letter with the sun mark yet; that waits for part 5.
Part 3, Mirehaven (`scene/mirehaven.inc`, `map_factory/mirehaven.py`, `mirehaven_rooms.py`): Tilly and Hobb, the nine, and Nan, the old raker's daughter. The guard who walked her out looked at the wall; Hobb found her in the mud. She never wrote the twenty-four letters. Her real one can be carried to her father, who keeps it to himself. She tells what the Silent Threshold is. A step event must move the leader off its square (`Bleak_TurnBack`), or it runs for ever. The Salt-Vein Catacombs open under Tilly's floor.
Part 4, the Silent Threshold (`scene/threshold.inc`, `map_factory/threshold.py`, `threshold_stones.py`): a sea cave where two stones on two plates send the tide out and bring it back, then the sand among the standing stones. Harrow's mother, Maud and a raker are there with Corvus; Atropos pays in grain. She speaks to the party only if they have fought in the Rift, so Harmel stays their first meeting otherwise. Corvus and two Salt-Wardens fight. From entering the cave (after the nine are free) until the square, Corvus and Maud are away from Bleakwatch.
Part 5, the square (`Bleak_ReadAloud`): the letter is read out, and Corvus goes from door to door from then on. Cale (built, 23 December): found in Lalivero's Sanctum any time after the square and before the Fusion Dragon; he goes home with the party (`Bleak_CaleHome`, FLAG_CALE_HOME). Left until after the dragon, he has found his own way back and only the healer speaks of him. Port Veylan's side (built, 23 December): the register keeper is asked for grain (`Northroad_AskForGrain`, FLAG_GRAIN_AGREED); salt pays for it, Pell's name goes back in the book and he is at his forge (stock row 40), and Bleakwatch's inn has bread. Its store has a stock of its own (row 41). The Salt-Vein Catacombs (built, 23 December): below.
**The Salt-Vein Catacombs** (`scene/salt_vein.inc`, `map_factory/salt_vein.py`, FLAG_SALT_*): Tilly asks once the nine are fed. Six people she hid (Edda, two men, three children) went deeper four years ago. Pink salt is what Douse melts, and Mia says so; pink salt round a cracked door frame holds the roof, and melting it shuts that way for good (two of seven; `tools/qa/test_salt_vein.py` proves the note can always be reached). The last wall wakes Saltmaw. They got out: the note is under the fallen roof, and Edda and Nell live at Harbour Mercy with new lines once Tilly has read it. Everything standing there is a piece from one of the two games, recoloured (the author: "why arent you using actual environment assets"): rock and pool from Lost Age maps 162 and 163, crystal from 87, stalagmites from 58, furniture from 252, door frames from Altin's mine. The Djinni Cairn waits by the pool once Saltmaw is beaten. The store holds the Saltweave Coat. Still to come: Clotho's Distaff (Coatlicue has no sheet of pieces to borrow, unlike Megaera and Zagan).
**In one line:** a salt town sends away one of its own at a time, and everyone gets letters saying they are fine. One man writes all the letters.

**Why go.** (1) The envelope of Maelis's letter carries a wax mark nobody at court knows: a sun with a line under it. The registrar has seen it once, on salt sacks from Bleakwatch. (2) Port Veylan's smith
sailed on the grain boat (14652). The boat sank (Wil and Joss); the smith was never found. (3) It is the shore the party first landed on; the road inland was shut.

**Bleakwatch.** A town under the cave wall, behind a dike of salt. The sea is a little higher every year. Each house owes the dike its salt. A house that can't pay sends one person "to work inland". Letters come back.
People are friendly and will not talk about it. Anyone pulled out of the sea owes salt too: that is what happened to the smith.
- **Corvus**, who runs the town. Tidy, kind to children, good at sums. "One goes, and four hundred stay dry." Not grieving, unlike Maelis; he is proud of it.
- **Wen**, ten. Her brother Cale went in spring. She has nine letters and has noticed that he spells her name wrong.
- **Maud**, their mother, who has noticed too and asks Wen to stop.
- **Pell**, the smith from Port Veylan. Stubborn, rude, alive.

**1. Bleakwatch.** Wen shows Isaac the letters. Mia: all the letters in town are in one hand. Mind Read on Corvus: he is choosing what Cale will say next.
**2. The Weighhouse** (Cloak past the guards). People are set on the salt scale against what their house owes, then wait for the tide. The party frees nine, Pell among them. In the ledger: 31 names, and under them a short
letter with the sun mark, a year old: "Thank you. We have learned enough. Bleakwatch will not be needed." Corvus was promised that his town would be taken up to Weyard. It was dropped a year ago. He told no one, and kept sending people.
**3. Mirehaven,** the village that refused. Half under water, one old couple left (Tilly and Hobb). They hid Bleakwatch's runaways in the salt mine below: the Salt-Vein Catacombs (optional; Douse melts salt, some of it holds the roof; Venus Djinn).
**4. The Silent Threshold** (the tide rises and falls; Move and plates). Corvus is taking the last group himself, Maud among them: Wen could not pay. Menardi Atropos is there, paying him. She is seen, not fought. She buys what is left of people the
Compact no longer wants. If the party beat her in the Rift she remembers; if not, Garet takes her for Menardi. Then Corvus and two Salt-Wardens fight.
**5. After.** The party reads the letter aloud in the square. Corvus: "If I'd told them, they would have stopped hoping." Maud: "You wrote every letter. Now go to every door and tell them." That is his sentence, and he is seen doing it, door by door, on later visits.

**What is found.** None of the 31 came back through the Threshold. But one got out alive on the other side: **Cale is in Weyard**, in a healer's house in Lalivero, who took him for a shipwrecked sailor because he can't bear the sun. He is found on the next visit above.
The Compact believes its tests failed. They did not, and nobody below knows. No choice hangs on it (the author, 25 December 2026, dropped the one once planned): the town heard Corvus's lie read out and Cale lives there again, so all of Bleakwatch knows, and Vaelen simply hears of it by Namaris.

**What it leaves.** The sun mark on both Maelis's letter and Corvus's: the same person promised both of them. No name yet. The ledger says where the salt goes: Zealandia, the next land. Pell goes home and his shop opens (new gear). The road inland, the dike and the boats stay open.

**Sample lines.** Corvus: "You're from off the boat? Good. Mind the third step, it's loose." / Wen: "He wrote 'Wenn'. He taught me to write it." / Maud: "She's ten. Let her have the letters." / Mia: "It's the same handwriting. All of them." /
Garet: "So he just... makes it up?" / Isaac: "Where's Cale?" / Corvus: "Working." / Isaac: "Where?"

**Decided with it:** Sarah and the salt-fog ambush by the Woman in Ash (old plan, master architecture M1) are left out, so that the story stays with Bleakwatch's people and Vaelen. The boat is already the player's, so it is no longer a reward.
- **Overworld, draft 1:** "Under the Pale Moon" (`tools/music/compose_nereth.py`, `overworld`), 40 bars, 1:42, recorded from the game's own sound engine. **Approved by the author ("I like it", 23 December) and in the game**: slot 31, played on Nereth's map and after its battles. THE TUNE is A D E F, E, down a tritone to B flat.
- Found on the way: every place in Varethia plays Weyard's "town in trouble" (song 2) today. New songs go in through `gScene_MusicRules` (`scene_rules.s`); the world below shares area 2 with the surface map, so it needs `scene_music` rows of its own.
- **Towns by mood (the author, 23 December: "Weyard's towns each have specific themes. There is peaceful town, towns in turmoil, happy towns" and "we can re-use themes. It just depends on the circumstances
  of the place").** A small set; a place plays the one its circumstances call for, and may change song by flag when the party has helped (`gScene_MusicRules` takes a flag). All four approved ("Ok continue", 23 December) and in the game (`AshfallWorlds_Music`, field/ashfall_worlds.c):
  - *Quiet, waiting:* "A Lamp in the Window" (`port_veylan`): Port Veylan, Harbour Mercy, Mirehaven afterwards.
  - *In trouble:* "The Second Levy" (`eldermere`), three-four time: Eldermere until its levy is answered; Bleakwatch once the letters are known.
  - *Helped, happy:* "Bread Enough" (`eldermere_helped`): the same tune in the major; Eldermere after FLAG_ELDERMERE_LEVY_RESOLVED, Bleakwatch at the end of its story.
  - *Capital, divided:* "Two Seals" (`caer_vareth`): Caer Vareth. Horns and strings have one tune and will not play it together.
- Slots: 31 overworld; 32, 44, 45, 46 towns in that order; 33 ship, 34 dungeons, 35 battle, 36 boss battle, 37 Vaelen, 38 Maelis, 39 Veyra; 47 to 49 free for the villains' battles.
- **Battle, draft:** "No Sun Behind Us" (`battle`), D minor, 1:15. **Boss battle, draft:** "The Sea Goes Up" (`boss`), E minor, 1:01. Bass, drums and synth lead work as the original battle songs do. Waiting for the author.
- The player sounds eight sampled notes at once (`sound.c`; two songs of ours raise it to twelve). Keep a piece to about that; these run from 8 to 11.
- **Villains, drafts, waiting for the author** (scene; battle): **Vaelen** "Somebody Has to Choose" (`vaelen`, 37), a major-key lullaby on Nereth's tune whose drop is still wrong; "Everyone I Could Carry" (`vaelen_battle`, 47), the lullaby
  unhurried in the middle of the fight. **Maelis** "Six Years of Lunches" (`maelis`, 38), with Vaelen's lullaby on far bells in bars 9 to 12; "I Knew When He Spoke" (`maelis_battle`, 48). **Veyra** "The Crown's Own Sword" (`veyra`, 39),
  a plain trumpet march; "You Will Have to Go Through Me" (`veyra_battle`, 49). Veyra's scene and battle are in the game already, so hers can go in first.
- **All eight approved ("This is really good", 23 December).** In the game: battle (35) and boss battle (36) for every fight below (`AshfallWorlds_BattleMusic`; the guardian of the kings gets the boss's), Veyra's scenes (39) and her fight (49).
  Ready, each goes in with its first scene: Vaelen (37, 47), Maelis (38, 48). Still to write: the ship (33) and the dungeons (34).
- **Turned down by the author, 23 December: the first villain themes.** "Vaelen, Maelis and the other one are evil but their themes and fight themes don't reflect that." Rule from now on: a villain's music makes the PLAYER uneasy; it does
  not plead their case. How (measured from the original villains' songs): one low figure that never stops, drums locked to it, almost no change of chord, tunes that creep by half steps. Second drafts (`stalk`, `onslaught`), waiting for the author:
  Vaelen "Chosen" and "No Room for You"; Maelis "What I Signed" and "Nobody Else Can Know" (Vaelen's tune comes up behind her in both); Veyra "The Crown's Own Sword" and "You Will Have to Go Through Me", dark versions (`veyra_dark`,
  `veyra_battle_dark`), which replace the two now in the game once heard.
- **Weyard's own villains (the author, same day):** Ash Jenna "an evil sounding version of Jenna's theme" (`ash_jenna_battle`, "What the Fire Left"; a new tune in that spirit, never a copy of the original games' melody), Kegare (`kegare_battle`,
  "Still Water"), Jezera "reflecting her arrogance" (`jezera_battle`, "Bow First"). Slots 50 to 56 are taken: use other empty ones when they go in.

### Villain themes, final (23 December)

All approved by the author. Veyra 39 and 49 (dark versions), Ash Jenna 57, Kegare 65, Jezera 66. They follow the fight, not the place (`AshfallWorlds_VillainMusic`). Vaelen (37, 47) and Maelis (38, 48) go in with their first scenes.
Jezera took four tries: a strut (too slow, twice), a Spanish gallop ("too happy and cheerful for someone who looks down on others"), then the one that stayed: D minor, a stiff royal rhythm, a tune that only steps down. Arrogance is cold, not merry.

### No two themes may begin alike (23 December)

The author: "every theme you made starts the same" and "it gets repetitive". All battle themes had come off one template: four bars of bass riff and drums, then the tune. Now each has its own opening (`Song.reopen`), its own drum pattern and its own order of sections, and loops to after the opening. Approved by the author the same day, with Aja (68) and `???` (69), whose first themes stay in slots 15 and 14 unused. Check a new theme's first ten seconds against all the others before showing it.

### Whole things, joined things (the author, 23 December)

- "No cut corners when building. I've noticed cut buildings. Collision is a priority." Every borrowed piece is lifted whole, pixel by pixel (`map_factory/whole_pieces.py`: `whole` fails if a thing goes past its box, `cuts` finds what an older builder cut). Collision is read off the finished picture, never taken over from the old map (`bleakwatch.py`, `blocked`), and every open square must be reachable.
- Port Veylan's lamp house had lost its east wing; it is back.
- "The Hollow Lands have bridges and rivers that go nowhere." "Lack of roads and empty spaces which can be filled." True of every land but Varethia. `worldforge/nereth_ways.py` lays rivers from the hills to the sea, roads from place to place, a bridge only where they cross, and woods and hills in the bare parts. Drawn for the Hollow Lands; to be installed there, then Zealandia, the Drowned Reach, Namaris and the Obsidian Expanse. The pits are still square and want the same smoothing.
- Bleakwatch: map draft (`bleakwatch.py`), icon draft (`sprites/nereth_icons.py`), place on the map (6160, 2736).

## Roads and rivers

People found Varethia's roads too square and too neat. A road in Nereth is a path people wore down: it bends, its width changes and its edges
are rough. Never right angles or long straight lines. Every river runs unbroken from the hills to the sea, every road joins two places, and a
bridge stands only where a road crosses water. Drawn with `nereth_curves.py` and `nereth_ways.py`; one set of tiles serves every land.

## Where Nereth lies (23 December 2026)

Weyard is a thick slab of rock; Nereth is a hollow inside it. The hollow's roof is the violet crystal on the underside of that rock, and the pale moon is set into it.
Nereth is a little smaller than Weyard and has rock on every side (the mountains round its map). The Endless Stair starts in the Tunnel Ruins and winds a long way west
as it goes down, to the Hollow Lands. Weyard's sea falls off the world's edge outside the rock, so it does not flood Nereth.
Suggested and still open: water seeping through at the far shore, and the edges of the world wearing away, seen below as tremors and cracks. Never explained by anyone.

## Pictures on the map (the author, 23 December 2026)

Every new place has its own icon, and it is one of Golden Sun's own world map icons, altered: `sprites/nereth_icons.py` takes The Lost Age's, puts them in moonlight, lights
the windows and adds what the place needs. Not drawn from nothing. Port Veylan 453, Eldermere 480, Caer Vareth 481, Dunrath 455, the Sepulcher and the way up 444, Hollow
Crown 456, Harbour Mercy 458, Bleakwatch 486 (ready, goes in with the town).

**No portraits for Nereth's people (the author, 23 December 2026).** Vaelen, Maelis, Veyra, Corvus, Maud and Wen speak without a mugshot. The drafts in `tools/ashfall_devkit/sprites/portraits/nereth_portraits.py` stay out of the game. Portraits already in the game are unchanged.

## Not a generic villain (the author, 24 December 2026: "im fine with this")
- **Vaelen's table has six cards.** In Namaris her offer to Isaac is real, and to make room she takes a card away: Maelis's, with Maelis standing there. It shows what she is without a speech, and gives Maelis a reason of her own in the last fights.
- **Heart** shuts the drains of the Drowned Reach herself, with people still below, to slow Isaac. **`???`** brings the mine down on the miners herself, to see what he does. Neither is excused.
- **Aja, Atropos, Kegare, Jezera and the Wraith (the author, 24 December 2026: "i agree with your plan for the extra characters").** They all want something from Vaelen's plan, and they all get in each other's way. This replaces "Aja is left out". Lines are shown to him before each is built.
  - **Aja.** Vaelen decides who gets to live; Aja decides what it costs. Vaelen's six will need food and roads in Weyard and Aja has bought both, so they have a deal, and each means to cheat the other. They clash because Vaelen throws people away and Aja calls that waste: she would rather own them. First seen below in the Drowned Reach, buying people's dry places for food. In Namaris she watches Maelis's card taken away, sees what Vaelen's promise is worth, and stops the grain. She fights Isaac before the end, and is never on his side.
  - **Menardi Atropos.** The grain she pays Corvus with (built, Silent Threshold) is Aja's, and Aja never knew what it was buying. Ends at the Lava Altar.
  - **Kegare.** Drowned Reach: stays with the sick that Vaelen wrote off, and gives her own name.
  - **Jezera.** Namaris: breaks Ash Jenna's machine because she wants the fire.
  - **The Wraith.** Glimpsed in the Sealed Infirmary, back at the Broken Pillar. She has seen a world end this way; she warns and won't explain; she still hates Ivan.

## Vaelen and Maelis, first seen (approved by the author and built, 23 December 2026)
`scene/laid_table.inc`, `map_factory/laid_table.py` (the Lost Age's palace, map 191, in ivory and wine), `tools/qa/test_laid_table.py`. A cutaway: the player sees them, the party does not. It plays once, as the party leaves Bleakwatch after the square (`FLAG_BLEAK_TOLD`), to "Chosen" (37). No name and no place is given, and what the steward signed is not said, so Namaris keeps its reveals. The party still first meets Vaelen in Namaris.
A warm room, lamps lit. A long table laid for six and no more (the author: too many chairs), a card at each place. Vaelen sits in the middle, writing one. Maelis comes down the carpet behind her and stands at the end of the table, where neither one's words cover the other.

(Third version. The author: "vaelin doesnt sound like an antagonist here". She is calm and plain, never kind: people matter to her for what they are good for.)
- Vaelen: You haven't eaten yet.
- Maelis: I'm not hungry. Bleakwatch has stopped sending people.
- Vaelen: I told Corvus to stop a year ago. He was no more use to me.
- Maelis: He never told the town. Now somebody has read them your letter.
- Vaelen: Do they know my name?
- Maelis: No. Nobody there does.
- Vaelen: Good. Who read the letter?
- Maelis: Four people who came on a ship. A warden said one of them looked sick. His nose was red and the skin was peeling.
- Vaelen: That's sunburn. You get it from being out in the sun too long.
- Maelis: So they're from Weyard?
- Vaelen: Yes. They know a way up, and I want it.
- Maelis: Should I have them brought here?
- Vaelen: No. Let them come to me. They won't trust me if I force them.
- Maelis: What about Bleakwatch? The sea is still rising there.
- Vaelen: Then it will drown.
- Maelis: Four hundred people live there. You promised Corvus you'd take them with us.
- Vaelen: I lied. He worked hard for me because of it.
- Maelis: But I'm still going?
- Vaelen: As long as you do what I say. Now sit down and eat.
- (Maelis walks round the end chair and sits down beside her. Vaelen goes back to writing.)

New facts in it: Vaelen wants the party's way up, and will wait for them to come to her; she lied to Corvus about taking Bleakwatch; Maelis goes only while she obeys; nobody in Nereth has seen sunburn (it fits Wren's father, 14205-14279).

**Order of work (the author, 23 December 2026):** "these 10/10 requirements need to be done. dont worry about my playthrough or ash jenna leap." The other lands no longer wait for the author to play Varethia and the Hollow Lands. Each new land's story is still shown to the author before it is built, and main still moves only on the author's yes.

**Nereth's weapons (the author, 23 December).** Late-game gear, better than Weyard's, each seen in the hand as itself. Rule: every one of their unleashes calls one of The Lost Age's
summons, weaker than the summon and doing something else than it does there, never a copy of it. Done: the Moon Sword, Megaera's *Undying Grudge* (one pass through the
enemy; the author gave her to it, so there is no Megaera Edge); the Weigher's Axe, Zagan's *Weight of Guilt* (breaks what guards the enemy). The Ferryman's Mace, Charon's *Last Fare* (may take one outright, never a boss; Isaac, Garet and Mia). Planned, under names of their own that he sees first: Ulysses (binds); Flora (sleep);
Moloch (slows); Coatlicue (what the blow takes, Mia's side gets back).
**Our own weapons, not famous ones (the author, 24 December 2026).** "People familiar with the games will hate this": Heartbreak, Stone Justice and Acheron's Grief belong to the Thanatos Mace, Themis' Axe and the Darksword. So a weapon that calls a spirit has a name and a shape of its own (`battleforge/arms/own.py`), and a famous weapon, if one ever appears, keeps its own unleash. Tisiphone Edge keeps Vengeance. Armor and trinkets have no spirits.

**Where the Moon Sword is (23 December 2026).** In the Forbidden Sanctum, not the Hollow Crown: it cut the first way between the worlds. The last page in the Rift's archive sends the party there. The Hollow Crown gets the Sword of Dusk instead.

## Zealandia: story (shown to the author 24 December 2026, who said to go on, and to the harbour's lines the same day; Deep Berth Harbour is built, the rest is not)
**In one line:** a harbour lights lamps every night for a town it thinks is dead. The town is Alderwatch, alive in Weyard. The party may already have eaten there.
**Why go.** The Weighhouse ledger says Bleakwatch's salt goes to Zealandia; Cale's fair-haired girl was on that boat; Alderwatch's people ask after a two-trunked tree, a river and a sister's house (11260-11315).
**1. Deep Berth Harbour.** Boats and rafts tied together round a hole in the sea bed's shore where a hill and a town were. Talia, harbour mistress, takes a berth tax; who can't pay is put out to the Shoal-Market. A healer called Mia treats the lock workers: Kegare, doing it properly. Berit, the sister, keeps sweeping a path that stops at the edge.
**2. Shoal-Market** (built, 24 December 2026: `map_factory/shoal.py`, `shoal_rooms.py`, `scene/zealandia.c`; on the beach at the north end of Deep Berth's island). The old man gives up the gate sign once the party knows Alderwatch; the gate watchman there hangs it (15305 on). Sarah is there once Cale has told her of the girl. The people put out, living on the flats, selling what washes from the hole. All of it is from outside Alderwatch's gate, nothing from inside: the town was not crushed, it went whole. Sarah and the girl.
**3. Sunken Lockworks.** The locks hold the sea off the Compact's drill. A lock is a lift: barges carry the party and what they Move from floor to floor. (Not the draining pools of the Aqueduct or the Survey Cavern.) Vaelen's voice, first time, through a violet crystal, speaking to Talia. The overseer Dresk shuts the gates on his own workers to save the drill. Boss: Dresk and two drill-keepers.
*Lockworks, story and lines (shown to the author 24 December 2026, who said to go on).* A lock is a lift: barge, wheel, water up or down a floor; crates Moved onto the barge go along; a gate opens only when the one behind it is shut.
- 1, the gates have come down, a worker outside. Worker: "Dresk shut the gates. There are nine people still in there." / Isaac: "Why would he do that?" / Worker: "The sea's coming in. If he opens up for them, he loses the drill."
- 2, a violet crystal, a woman's voice (Vaelen; nobody knows it; no name, no portrait). "Talia. You've gone quiet. Is the harbour all right?" / "The pumps cost a lot. I know. It won't be for much longer." / "...You aren't Talia." / Isaac: "Who is this?" / "Be careful going down. It's wet." The crystal goes dark. Garet: "She sounded nice. I didn't like it."
- 3, the trapped workers and the fair-haired girl, Elin. Elin: "They said I'd cook here until spring. It was spring when they said it." / Isaac: "Sarah's looking for you. She's at the Shoal-Market." / Elin: "I don't know anybody called Sarah." / Isaac: "She came anyway."
- 4, Dresk: "Touch that wheel and you've drowned three years of work." / Isaac: "There are people behind that gate." / Dresk: "I can get more people." Fight: Dresk and two drill-keepers. Isaac turns the wheel, the drill floods, all nine walk out.
- 5, at the Shoal-Market. Sarah: "You're not the girl I came for." / Elin: "...I'm sorry." / Sarah: "Don't be. Where's home?" / Elin: "Up. I don't know how to get back." / Sarah: "I do. Come on." With the drill flooded, the way into the Rift-Scar Trench opens.
- Look: the Lost Age's maps 259 to 272 (pipes on the floor, long pool chambers, heavy walls), in green bronze and wet dark stone. Not 194 to 198: the Aqueduct is built from those. The lion heads, fire and wall pictures stay out.
- The locks (map drafted, 24 December: `map_factory/lockworks.py`, `tools/qa/test_lockworks_plan.py`). Lock 1 teaches the ride. Lock 2: a crate is Moved aboard and comes down too. Lock 3 is fed from the two above, so it moves only when both of those are full. Every lock has a wheel above and below, and one aboard, so no setting can strand the party.
- The prize: the Ferryman's Mace (Charon), on the nook across lock 1, seen from the first room. It lies in Dresk's own store, behind bars; his wheel sinks every bar he put up, the store's and the cage's.
- The floor shakes, harder on each floor down, and stops when the drill is flooded. Afterwards the men are home and Deep Berth speaks of it.
- For a party that never met Cale or Sarah they are not mentioned, and Elin stays at Deep Berth with the lamp girl's mother.
- Built, 24 December: Dresk and his two drill-keepers ("I can get more people": while he stands, each keeper who falls is replaced once), the drill drowned, the nine out, Elin and Sarah at the Shoal-Market, Deep Berth afterwards. Dresk leaves on the first boat and says nothing.
**4. Rift-Scar Trench.** A climb down the hole as the light fades. The lost river falls into the crack at the bottom, and comes up in Alderwatch's well. The Djinni Tide.
*Rift-Scar Trench, story and lines (shown to the author 24 December 2026, who said to continue).* The hole where Alderwatch was; it gets darker on the way down. Its own idea: something down there goes after light. Lamps show the way and call it, so a lamp lit on one side clears the other.
- 1, at the edge. Berit: "You're going down there? Would you take this? It's a letter to my sister." / Isaac: "How will it get to her?" / Berit: "There's a river at the bottom. I don't know where it comes out. I just want to try."
- 2, first ledge. Osk: "Don't light that! It comes to the light." / Garet: "What does?" / Osk: "I don't know. It broke every lamp below here." / Isaac: "Then why are you down here?" / Osk: "My wife was in Alderwatch. This is as far as I've got."
- 3, the drill camp. Ivan: "There's an order here. 'Town on the site: Alderwatch. 214 people. There isn't room for them. Drill anyway.'" / Mia: "'There isn't room.' That's what she said in the desert." (only if she heard it) / Garet: "They knew people lived here." / Ivan: "This is the copy Talia signed. It says the hill is empty." / Isaac: "They lied to her."
- 4, the river: the fight with the thing from the dark; it falls into a violet crack; Isaac drops the letter in.
- 5, Alderwatch, by day (a cutaway). Well keeper: "There's a bottle in my bucket." / Berit's sister: "That's Berit's writing. She's alive!"
- 6, Talia: "I signed for an empty hill. My brother lived on that hill." / Isaac: "He's alive. They all are." / Talia: "I made these people pay to keep that drill dry. I told them it was for the harbor." / Mia: "What will you do?" / Talia: "Tell them. All of it." She breaks with the Compact; next boat, the Drowned Reach.
- Reward: Tide. Osk learns that his wife is alive.
- *Built, 24 December 2026.* Berit's sister is the woman in Alderwatch who can't find the path to her sister's house. Lines added while building, reported to the author: the bottle ("Isaac puts Berit's letter in a bottle and lets it go into the river."),
  Osk ("The town is still there. In Weyard. Everyone in it is alive." / "...My wife too?" / "All of them." / "Then what am I doing down here?" / after: "I'm going up to find her. I just need a minute first."), Isaac to Talia ("We found the order to drill. Read it."),
  Talia afterwards ("I told them. Some of them shouted. I'm not collecting any more tax for the Compact."). The boss is the Lamp Moth; the regular monsters are its young, the Soot Moths.
**5. After.** A letter in a bottle goes down the river and up in the well keeper's bucket. Berit and her sister. Talia signed the drilling papers without being told a town would go, her brother was in it, and the tax pays for the pumps; she has told nobody. She breaks with the Compact.
**Leaves:** Vaelen's voice (no name), the brother's answer, and the next boat out: the Drowned Reach. (Aja: see "Not a generic villain".)

**Between the places** (built, 24 December 2026). "It lacks the Angara look which is the standard" (the author). Before any land is shown to him: render the whole of it, and count wood, hill and open grass against Angara (17%, 24%, 45%). `worldforge/zealandia_ways.py` makes the shores, the road and the ground; `nereth_inland.py` takes the ground from whole pieces of Angara.

## The last three lands: story (shown to the author 24 December 2026, who said yes, "because part of the 10/10 goal is the narrative")
Order: Lockworks, Rift-Scar Trench, Drowned Reach, Namaris, Obsidian Expanse. Lines for each land are shown to him before it is built.

**No two signers are the same man** (table above). Not another leader selling people for himself.

**Drowned Reach.** *The upper terraces are dry and the lower ones are being left to drown, by lot.* Why go: the next boat out of Zealandia. The Undertow Cisterns, to open the drains; the Sealed Infirmary, where the sick were shut in and left. Kegare is with them and gives her own name. Heart scouts the falls for `???` and wants the party gone. It ends with the drains open and the people below coming up the hill, Cassian's daughter among them.

*Drowned Reach, story and lines (shown to the author 24 December 2026, who said yes; names Tamsin, Mrs. Hale and Undertow too).* Cassian was told the drains were broken and the hill had no room for all, so he drew lots; his daughter Tamsin lost. The drains were never broken: Vaelen's people locked them.
- *The Last Quays' look (the author, 24 December 2026): one ring of houses round a drowned middle, no stone buildings.* Tarred roofs on timber (the Lost Age's map 8), which no other town of ours uses. The first drawing, marble terraces in three stripes, was thrown out.
- 1, the Last Quays. Cassian: "There's room for three hundred up here. There are five hundred of us." / Isaac: "How did you choose?" / Cassian: "I put every name in a bowl. My daughter's came up the second day." / Mia: "You could have put it back." / Cassian: "Then everyone else would have asked me to."
- 2, High-Roost (optional). Aja: "He gave up his place for six sacks of grain. I didn't force him." / Garet: "He was hungry!" / Aja: "Yes. That's why he sold it."
  Built 29 December 2026: three ledges of a bare rock, seven straw huts sold by the month, Hush at the top. Isaac asks what it costs to buy the man's hut back; Aja says a thousand coins. If he pays, the man goes home to his girl. If not, "Where will he go?" / "Back down." Once the drains are open nobody wants a hut and he has it again. The man's brother went with the kind woman and has not been heard from.
- The Cascade Grotto (optional until Namaris; built 29 December 2026: `scene/cascade_grotto.c`, `map_factory/grotto.py`, `grotto_plan.py`, `rope_bridge.py`, FLAG_GROTTO_*). A cave of ledges with water falling across them. Whirlwind blows a fall aside, for five seconds or eleven, and it comes back; whoever is under it is set down beside it. Ways lead on behind the falls. The great fall is too heavy at its foot and goes only while both of the falls above it are away. Lines in `namaris-story.md`. The man at High-Roost says his brother went there.
- 3, the Sealed Infirmary, no monsters; Kegare still wears Mia's face. Mia: "You stayed with them." / Kegare: "Nobody else did." / Mia: "Show me who's worst. I'll start there." / Old woman: "There are two of you. Which one's been looking after me?" / Kegare: "Me." / Old woman: "What's your name, dear?" / Kegare: "...Kegare." / Old woman: "Thank you, Kegare."
  The Wraith at the back, hood down, no mugshot. Wraith: "If you saw something terrible coming, would you tell anyone?" / Ivan: "Of course I would." / Wraith: "You didn't." She is gone before he can answer.
  Built 29 December 2026, with the stove's lines (`namaris-story.md`), small lines for the other sick, and Kegare in her own dark colours, not Mia's.
- 4, the Undertow Cisterns: currents to ride, Frost for footholds. Ivan: "These drains aren't broken. Somebody locked them." / Isaac: "Then nobody had to be left down there." He opens them; Heart shuts them. Heart: "You will be slower now." / Mia: "There are people down there!" / Heart: "I know. Go to them, or follow me. You cannot do both." / Isaac: "We're going to them." Boss: Undertow, a creature living in the flooded drain.
- 5, after. Tamsin: "Dad? The water's going down." / Cassian: "I put your name in the bowl." / Tamsin: "I know. I was there." / Cassian: "They told me the drains were broken. I never went and looked." / Tamsin: "You can carry Mrs. Hale's bed. She can't manage the hill."
- Why go: the people below, Hush and Hoar, new gear, the boat to Namaris. `???` is seen once at the falls and says nothing.

*The people of the Last Quays, lines (shown to the author 25 December 2026: "ok i approve").* Built.
- Man at the top of the stairs: "Nobody stops them coming up. They just don't." / Fisher on the pier: "I used to tie my boat to that roof. It was the bakery."
- Boy with a lamp: "I wave it, and my friend waves back. He lives down there." After: "He's right here now!"
- Innkeeper: "I've got six people sleeping on the floor. You can have the mat by the fire." Mind Read: "If one of them left, I could bring my sister up." After: "I've got beds again. Everybody went home."
- Shopkeeper: "I sell what the boats bring. There haven't been many boats."
- Man in the west house: "Our names didn't come up. My brother's did. I can see his lamp at night." After: "He's asleep in the other room. He snores."
- Old woman in the south house: "I told Cassian to put my name in and leave my grandson's out. He said it had to be fair."
- Girl in the east house: "There's another family living with us now. Their mom cries at night."
- Cassian, Mind Read: "I still make her bed."

*The Lower Quays, lines (shown to the author the same day, who said yes).* First visit, half under water; people live upstairs and on the roofs. Built: the town drawn flooded and dry (map_factory/lower_quays.py), five houses, and the first visit. Still to come: the drains, and who is there once it is dry.
- Tamsin: "Mind the third step. It isn't there anymore." / Isaac: "Are you Cassian's daughter?" / Tamsin: "Yes. He sends food down. He doesn't come with it." / Garet: "Why don't you all just go up the hill?" / Tamsin: "We drew the lots. If I go up, somebody else has to come down."
- Mrs. Hale: "I've lived in this house for sixty years. The water can wait its turn." / Boy: "I can touch the ceiling now! I couldn't last week." / Mia, once the boy has gone: "He doesn't know what that means."
- After the drains open, dry and muddy, the shops open. Boy: "I can't reach the ceiling anymore." / Mia: "Good." / Shopkeeper: "Everything's a bit damp. I'll knock something off the price."

*Reedhaven, lines (the same day, yes).* Bram, a boatbuilder, leads the families who left.
- Bram: "Cassian asked for our names. We gave him the bowl back and left." / Isaac: "Where will you go?" / Bram: "Namaris. They say it's warm there." / Ivan: "Who says that?" / Bram: "The woman who came about the drains. She was very kind." / Garet, quietly: "I bet she was." (Vaelen; nobody names her.)
- He needs iron nails and fittings from a flooded storehouse in the Lower Quays, reached only once the water is gone. Bram: "That's all of it! She'll be ready by morning." / Isaac: "Will you still leave?" / Bram: "The water's down. Half of them want to go home now. You take the boat."
  Built 29 December 2026 (`map_factory/reedhaven.py`, `reedhaven_room.py`, `scene/reedhaven.inc`), with lines the author approved the same day for the man whose front door is in the boat, the old woman who has packed, the child who asks about the sun, the cook, the helper, and the letter on the hut's door, signed M. (Makaria). After the nails the tar is wet until Namaris is built.

*Zealandia's small stop (the same day, yes).* A fishing hut past the bridge, by the lake. Fisher: "You came over the bridge? Nobody does that." / Garet: "What do you catch here?" / Fisher: "Nothing, since the drill started. I keep trying." After the drill is flooded: "I got one! Look at the size of it! Here, take this. I found it in the mud." He gives the item the chest was to hold.

**Namaris.** *A people is freezing because somebody is taking their false sun.* Ash Jenna drains it, to call to her own world once more. Solon helps the party. The cathedral, then the Mirror-Foundry. Jezera breaks what Ash Jenna built, for herself. Then Vaelen, calm and kind: Veyra asks her about the king and hears the truth; Vaelen offers Isaac a place among the saved. Sarah is not here.

**The four of Namaris** (the author, 29 December 2026, gave GPT's sheets and "full authority to change story for Namaris"): `docs/namaris-story.md`. It takes in what was approved above; Solon's part goes to Makaria.

**Obsidian Expanse.** *The last climb, where Vaelen means to break the seal.* The Warning Galleries show what Nereth is. At the Broken Pillar: the trapped miners first, or Vaelen first; `???` watches which, and leaves with Heart. The Wraith returns. Maelis, then Vaelen. Then the side of the planet that has the sun.

**A moment for each of the four.** Mia works beside Kegare in the infirmary, after all Kegare did with her face. Ivan reads what is left in the walls of the Galleries. Garet goes in after the miners when everyone says it is too late. Isaac answers Vaelen when her offer takes in everyone he loves, so that his no costs him something.

**The end remembers.** Those the party helped come to the Pillar and bring the miners out while the four face Vaelen; without them it is harder, never impossible, and nobody is told off for it. What counts (flags already kept):
- Bleakwatch: Cale is home (`FLAG_CALE_HOME`), the nine are free (`FLAG_WEIGH_FREED`). Mirehaven: the letter was carried (`FLAG_MIRE_DELIVERED`).
- Deep Berth: Berit and Talia know that Alderwatch stands (`FLAG_BERTH_BERIT_TOLD`, `FLAG_BERTH_TALIA_TOLD`).
- Shoal-Market: the sign hangs again (`FLAG_ALDERWATCH_SIGN_HUNG`).
- Lockworks, the Reach and Namaris: one each, to be set as they are built.

## New Djinn (the author, 24 December 2026)
None is in the game yet: it has the original 28, seven each for four people. Before the first new one is placed, everything that shows or counts Djinn must take it: the Djinn screen and the status figures with full
lists, the numbers each gives when set, its own move with name, text and effect, the classes, the summons and the balance of late fights. The engine has 20 slots to an element, but slots 8 to 20 are empty (no stats),
one person holds ten of an element, and the menu's list holds ten a person. Plan: eight new, two to an element, so nine each (36), as The Lost Age has it.

**Classes (the author, the same day: "We need actual progression like knave to dark knight"; he approved the ladders, and they are in).** They replace the 23 December names. The rule: a line is one calling from first to last, and its last name is the grown form of what it began as ("end it with something that reflects growth in the knight class"). A name has room for 11 letters.
The sixth rung of a person's own line needs all nine of their own Djinn (level 14) and teaches two Psynergies the fifth does not; the fifth (level 13) needs eight.
- Isaac: Page, Squire, Knight, Vanguard, High Knight, Lord Knight (Captain, Champion and Paragon were Piers's, Garet's and Mia's in the originals). Garet: Brawler, Fighter, Warrior, Gladiator, Berserker, Warmaster. Ivan: Novice, Mage, Wizard, Sorcerer, Storm Mage, Archmage. Mia: Acolyte, Cleric, Priestess, Abbess, High Abbess, Saint.
- Venus and Mars: Knave, Brigand, Mercenary, Blackguard, Dreadknight, Dark Knight; three elements Dragoon, Dragonlord. With Mercury: Watchman, Defender, Crusader, Paladin, Holy Knight; three elements Templar, Justicar, Archtemplar. With Jupiter: Thief, Rogue, Assassin, Ninja, Ninja Lord; three elements Ronin, Samurai, Shogun.
- Mercury and Jupiter: Seer, Diviner, Enchanter, Conjurer, Evoker, Summoner; three elements Magus, Archmagus. With Venus: Herbalist, Hermit, Shaman, Druid, Archdruid; three elements Scholar, Sage, Grand Sage. With Mars: Pilgrim, Monk, Exorcist, War Monk, Grandmaster; three elements Bard, Minstrel, Maestro.

**Built, 24 December 2026:** the classes, the four sixth rungs, and the Djinn screens for nine each (test_nine_djinn.py). The battle's own list already turns pages.
**The eight (the author's yes, the same day), all in the game's tables and tried in battle:** Cairn (Venus: all foes' Resistance down), Root (Venus: the party heals each turn), Tide (Mercury: a foe's boosts gone), Hoar (Mercury: Reflect),
Slag (Mars: may fell a foe), Wick (Mars: may hit for triple), Hush (Jupiter: steals PP), Umbra (Jupiter: Curse). No boss (1500 HP or more) falls to a knockout or a curse.
Where: **Cairn is in the Salt-Vein Catacombs**, by the pool, once Saltmaw is beaten (built). Root: Varethia's forest dungeon. Tide: Rift-Scar Trench. Hoar: Cascade Grotto. Slag: Obsidian Expanse. Wick: Namaris. Hush: High-Roost.
Umbra: Drowned Belfry. Five were first called Salt, Rime, Coal, Tinder and Eclipse; those are The Lost Age's (the author caught it), so check a new name against all three games.
Place each with `Djinn_JoinParty` and its DJINNI_ name.

## Nereth on a round world (the author said yes, 24 December 2026)
He showed Nereth on Reddit. People loved it, but not a second flat earth under Weyard. So Nereth is the dark side of a round planet, the side that never faces its sun: always night, and a moon that never moves.
It is not under Weyard. The crystal at the end of the Endless Stair, which the party steps through (14707), carries them there. The crystal roof is what Nereth's people believe, and it is wrong.
This replaces "Where Nereth lies" and the hollow inside the slab. **The scope does not grow:** no new lands. Nereth keeps its 36 places; the side with the sun is one scene near the end, seen and not explored.
Two lines changed, with his yes: 14126 ("Another world.") and 14059 ("like the sky here"). 14050 and 14051 stay: they are what Nereth's people believe. The author authorized more of the planet for later (24 December), after Nereth is done.

### How the two worlds move, and where the water goes: shown to the author, 29 December 2026; his answer: "Ok continue with 10/10"
Picture: `docs/nereth-reference/weyard-and-nereth.jpg`. He asked for it: "someone is bound to ask me eventually", "alchemy is sealed away so we need a better way for the water to return", "if we want to expand the world later we don't have room".
- The planet keeps one side to the sun. Nereth is part of the other. The rest of the dark side and the whole sunlit side are unexplored: room for later, none of it promised.
- Weyard circles above Nereth. In the planet's shadow it is night there; outside it, it tips its face to the sun and it is day. What Nereth takes for a crystal roof is Weyard's underside, which is why it brightens and dims.
- The moon hangs on the side away from the sun, so from Nereth it never moves and is always full.
- The water: Gaia Falls comes down on the Drowned Reach; the seas carry it round to the sun; it boils off into a wall of cloud; Weyard sails through that cloud every time round, and it rains. No Alchemy in it. Weyard's water is the planet's sea.
- Why Weyard still shrinks (The Lost Age): Alchemy never made the rain; it held the edge together. Sealed, the edge crumbles, and more goes over than comes back.
- Where Weyard's water came from (the author, 29 December 2026: "No amount of rain can replace that water lost. Weyard probably has another source somewhere"; this answer sent to him the same morning): Mercury. The springs under its lighthouse made new water, the Water of Hermes, as fast as the falls took it. Sealed, they are a trickle ("Hermes' Water" has not been seen "in years" in Bilibin; it runs in Imil once the lighthouse is lit). So it is not a balance: Weyard is running out, slowly, and rain only slows it. What it loses is what drowns the Drowned Reach, a little worse every year.
This replaces "It is not under Weyard" above. The people below, the Endless Stair and every line already in the game stand as they are.

## Maelis and Veyra: more scenes and battles (shown to the author and approved, 25 December 2026: "every thing else we came up with i approve"; not built yet)
1. Zealandia, Deep Berth: Veyra has left the door to find Maelis; the false king's soldiers want the steward dead. BATTLE: three soldiers.
2. Drowned Reach: Maelis asks the party to go home. BATTLE: Maelis; she breaks it off.
3. Namaris: Veyra asks her question; Vaelen takes Maelis's card and says she may earn it back; Veyra will not leave her alone. BATTLE: Maelis and Veyra together. Then they go home to the court.
4. Before the last dungeon, by choice and much harder: both again, for a reward.
5. The ending: Veyra beside Maelis at the court. The verdict is not told.
Vaelen is neither seen by the party nor named before Namaris; Maelis calls her "she".
**Vaelen's guard** (the author, 25 December 2026: "vaelen is lacking protection. she should have elite guards guarding her"; "yes give her female elite guards", all women, because Golden Sun underused them; four, their names and looks still to be shown): four, each promised one of her six places. Two behind her in Namaris, fought there; two on the way to her in the last dungeon, one at a time; two beside her in the last battle (My Chosen Few calls one back). Maelis commands them until her card is taken. Veyra never served Vaelen. Real battle sprites, no two alike; names and looks shown first.
The four (names and characters left to my discretion by the author, 25 December 2026; pictures shown as they are drawn): **Halda**, oldest, armour and a shield, takes the others' hits; **Seren**, two short swords, thinks Vaelen will take her little brother too; **Nerys**, a healer who seals Psynergy, once told whom to stop treating; **Orla**, youngest, a spear, brought up by Vaelen, wants only to stay with her. Namaris: Seren and Nerys together. The last dungeon: Halda, then Orla. The last battle: Halda and Orla beside Vaelen.
**"We need to have Nereth leave a lasting impact on the player"** (the author, 25 December 2026). My rule for every land: one person to care about and go back to; choices that stay visible; not everybody saved (who: shown first); villains who believed a promise; an ending built toward from the start, in which those who were helped stand in the sun for the first time (the ending is to be written and shown before the Drowned Reach is built).
All of the above, and the four guards, approved by the author the same night. Still to be shown before it is built: the ending, who is lost, and the guards' pictures.

### The approved lines
**1. Zealandia, Deep Berth (BUILT, 25 December 2026: `scene/berth_veyra.inc`, FLAG_BERTH_VEYRA_MET; after the Lockworks, on the long quay; the soldiers run off down the pier, she gives the ring if she still has it, and then waits by the ship until the Drowned Reach).** Three of the king's soldiers have Veyra cornered. Soldier: The king wants the steward dead. Where is she? / Veyra: I don't know. I wouldn't tell you. / Isaac: Leave her alone. / *Battle: the king's soldiers.* / Garet: I thought you were staying at that door. / Veyra: There's nothing behind it now. I'm looking for Maelis. / Mia: Is she your friend? / Veyra: She was. I want to hear why she did it.
**2. Drowned Reach.** Maelis waits on the road, alone. Maelis: I'm the steward. I signed that order. / Ivan: We read your letter to the king. / Maelis: Then you know he didn't come back. / Isaac: Why are you here? / Maelis: To ask you to go home. She'll take everything you have. / Garet: Who will? / Maelis: I can't tell you. She promised to take me with her. / Isaac: We can't go home yet. / Maelis: Then I have to stop you. / *Battle: Maelis. She breaks it off and leaves.*
**3. Namaris.** Vaelen, Maelis, Veyra. Veyra: The man you sent us. Did he know my name? / Vaelen: No. He was never your king. / Veyra: I bowed to him every day. / Vaelen, to Isaac: I have six places. I can make room for you. / *She takes Maelis's card off the table.* / Maelis: That's mine. / Vaelen: Stop them, and you can have it back. / *Vaelen leaves.* / Isaac: You don't have to do this. / Maelis: I have nothing else left. / *Veyra stands beside her.* / Garet: You too? / Veyra: I don't want to fight you. But I won't leave her alone. / *Battle: Maelis and Veyra together.* / Maelis: I knew it wasn't him. I knew when he spoke. / Veyra: Why didn't you tell me? / Maelis: You buried him. Then he came home. I didn't know how to tell you. / Veyra: Come home. Tell the court what you did. / Maelis: Will you come with me? / Veyra: Yes.
(Maelis's answer changed and approved the same night: the seller already says Veyra has not smiled since the king came home.)
**The guards' looks** (the author, 25 December 2026): all human, all with swords, no two in the same battle stance, made only of the games' own battle sprites, nothing drawn; Menardi's and Karst's may be used. First look: `battleforge/creatures/guards.py` (Orla from the sword girl with Saturos's blade; Halda the white knight behind her shield; Seren the crouching swordsman with two short blades; Nerys Menardi's upright figure without the scythe). Shown to him, not answered yet; only the standing frame exists.
**A rule for dungeons** (the author, 29 December 2026: "if your going to use assets from TLA for dungeons make sure they aren't centered around TLA psynergy"): no piece that only means something to Lost Age Psynergy (Pound, Lash, Scoop, Cyclone, Burst, Grind, Hover, Reveal, Sand, Magnet, Parch, Tremor, Blaze, Teleport). Puzzles use what this party can cast.
**A rule he set in the same talk:** a building's roof must not be the colour of the ground it stands on.
**The guards by name** (the author, 25 December 2026): Achlys and Lethe, from sprites he made himself; and a last one who is Menardi slightly altered (`creatures/nemesis.py`: her own frames dot for dot, red hair, clothes and gloves all black and a red cape (his choices, "the dark knight look"), her own real legs, shoulder plates and the cape spread behind her ("it seems nemesis lacks width"; then "ok perfect"), no marks about the eyes, none of the flying curls, a black two-handed greatsword for the scythe, along the line her two hands already hold; "you just need to slighly alter menardi"); her name is Nemesis (mine, 25 December; he asked what it was, and may change it). So the guard is three. Mira was tried and scrapped by him the same night ("lets scrap her"). Lethe (`creatures/lethe.py`, `battleforge/art/lethe`): a twin blade; "lethe doesnt have a back pose nor a leap", so both are put together from his pieces, and her legs are six rows longer so she stands near Achlys's height. Achlys: `battleforge/art/achlys` (his pictures), `creatures/achlys.py` (onto the battle palette, folds and strands inside his shapes, her standing pose from behind made of his own pieces with the sword up). His block pose is her casting pose (his word, the same night), from behind too. Shown to him; not in the game yet.
Corrected by him the same night: "the wavy idle is bad": an idle moves in whole pieces, upper, middle, lower, the sword and its hand as one; nothing is slid row by row (`achlys.rise`).

**Achlys, as the author gave her** (25 December 2026; first called Leda, renamed by him the same night: "Achlys", in Greek the mist over the eyes at death): a devout, severe zealot; fanatical loyalty to Vaelen, and paranoia that goes off at a touch. Her whole self is serving Vaelen as a knight. Unchecked, she goes
straight to calling people traitors, and will "cull" allies she thinks unworthy. Cruel by calculation: quick to judge, but she always has a reason, and treats killing like housekeeping. Calm in speech, the one who
coordinates the others, cold and ceremonial even while she turns on you.
In battle (mine, from that): Close Ranks, Treason (one of the party is accused, the strongest first, and the whole guard goes after that one until she names another), Cull, On Your Feet (an order, not kindness).
Her words are to be ours alone, in the plain voice; another game has a knight of her first name and temper, so nothing of that one's lines, titles or story.
In the game's tables since 25 December (rows 217 to 219, animations 649 to 651, formations 456 to 458); no scene calls them yet. Lethe: Twin Cut, Red Wheel, Hamstring; she hunts whoever is nearest to falling. Nemesis: Black Oath,
Blood Price, Dark Tide, Last Rites; the heaviest hand. When one of the three falls, the others act twice a round. All face as Golden Sun's enemies do (`guard_sheets.py`; "make sure they arent back words").

**Lethe and Nemesis: APPROVED by the author, 25 December 2026 ("and i approve"), with the family who hid her and the child Nemesis sends** (he asked: "lethe and nemesis should be worse than achlys", "in regards to personality"; of the first draft: "thye need to be more evil than achlys").
Achlys believes in Vaelen, and that is why she kills. These two believe in nothing; Vaelen is only the one who lets them.
Lethe: the party meets her early, in a Nereth town, as a frightened girl on the run. They help her and a family hides her. When they come back the family is gone: she gave them up, and had stayed for supper first. She does it
town after town, because she likes being trusted. She tells people she can get their children out, and takes what they pay. The traitors' names she gives Achlys are people who were kind to her.
Nemesis: sent to empty towns that can't pay. She leaves one person alive in each, to walk to the next town and tell them, and it is always a child, because people believe a child. She began with her own town, her family in it, unasked.
In the fight: when Lethe falls and asks for help, Nemesis says no and leaves her there. (First: Nemesis finishes her. Changed by the author, 29 December 2026, 23:40: "ok keep her alive"; Achlys had already killed her own in front of the party. Lethe can be the one who has to tell Achlys that the names were made up.) Achlys, who had killed innocents on Lethe's word, is told so, and decides they must have been guilty of something.
Lines shown him with it, and approved. Lethe: "Run if you want. I'll count to twenty." "They gave me the good blanket. I felt a little bad." "No, I didn't." Nemesis: "My mother was in there. I heard her." "The girl from the last town. Did she make it here?" "Good. Then you know."
Achlys: "You knew?" Nemesis: "You didn't ask."

**The guard's roles in Nereth, approved** (the author, 25 December: "im pushing for a 10/10 in not only gameplay but narrative. so whenever [it] makes the story good im fine with [it]"; the lines are still shown to him first) (the author, 25 December: "now they need roles in nereth"). People below know what each of them does long before they hear Vaelen's name; nobody says it before Namaris.
- **Achlys, the captain.** Decides who is loyal. Her notices hang on doors, with the sun and the line under it: a name, and "found guilty". It was she who had the drains of the Drowned Reach locked. When Maelis's card is taken she gets
  Maelis's work as well. Seat: the Cathedral of the Unsetting Flame, in Namaris.
- **Lethe, the finder.** Goes ahead of the others as somebody in trouble, and learns who helps strangers. Met in Zealandia: Shoal-Market hides her with a family. After the Lockworks their house is empty and the table still laid; a notice of
  Achlys's is on the door. Met as herself only in Namaris.
- **Nemesis, the last to come.** Empties the towns that can't pay. In Namaris the party comes to one she has been to. The child she sent on has reached Duskwatch and will not say a word until somebody asks the right thing.
- **Their battles (the author: "make sure these new guards have battles too").** Three guards, not four; each fights twice at least. Groups 456 to 460, in this order, each harder than the last:
  1. Namaris, the violet forest: **Lethe alone**, who hunts the party for sport. She gets away.
  2. Namaris, the town she has emptied: **Nemesis alone**. She leaves when she has had enough of it.
  3. Namaris, the cathedral: **Lethe and Nemesis**. Lethe falls, asks for help, and Nemesis says no and walks away. Lethe lives.
  4. The last dungeon: **Nemesis and Achlys**. Achlys learns that the names were made up. Nemesis falls here.
  5. The last battle: **Vaelen and Achlys**.

**Lethe at the Shoal-Market: shown to the author and BUILT, 25 December 2026** (`scene/shoal_tess.inc`, FLAG_SHOAL_TESS_* to FLAG_SHOAL_DOLL; parts 1 to 3; part 4 waits for Duskwatch). Changed in building: the lamps stay lit, because the cart man lights them now ("The boy might come back"); "She can have the rug", as the hut has no stove; Tess asks the party for help herself (yes or no); Ivan and Isaac only own up to what the player really did. The family is the one the player already knows there: the woman with eight lamps and oil for five, and her boy, who found a doll with both her eyes and put her back.
They are given names here: the boy is Pim. Lethe calls herself Tess.
1. *Before the Lockworks, by the plank; she is wet and barefoot.* Lethe: "Please don't tell them I'm here." / Garet: "Tell who?" / Lethe: "The soldiers. They put my name on a door." / Mia: "You're shaking. Sit down." / Isaac, to the woman: "Can she stay with
   you?" (yes or no; on no, the woman offers it herself) / Woman: "I've got three children and one room." / Woman: "...She can sleep by the stove." / Pim: "What's your name?" / Lethe: "Tess. What's yours?" / Pim: "Pim." / Lethe: "I'll remember that."
   Mind Read on her: "They're nice. They're always so nice."
2. *After the Lockworks, if the party looks in.* Woman: "She does the lamps now. I slept a whole night." / Pim: "Tess says I can go back for the doll." / Lethe: "Has anyone asked about me?" / Isaac: "No." / Lethe: "Good."
3. *After the Trench. No lamp is lit. The table is laid for five.* The notice on the door, with the sun and the line under it: "Hid a traitor. Found guilty." / Cart man: "Soldiers came at supper. They knew which door." / Garet: "What about Tess?" / Cart man:
   "She came out first. She was still eating." / Ivan: "I heard what she was thinking. I should have told you." / Isaac: "I asked them to take her in." / *On the smallest blanket: a doll with both her eyes. The party keeps her.*
4. *Namaris, Duskwatch.* The child Nemesis sent on is Pim. He won't speak to anyone. Isaac gives him the doll. / Pim: "She said she'd remember my name."
Who is lost: his mother and the two little ones.

**The guard's names, as the author set them** (25 December 2026): **Achlys** (first Leda), **Lethe** (first Azuki, his sprites), **Nemesis** (first Rhea, from Menardi). All three are Greek: the mist over the eyes at death, the river that makes the dead forget, and the one who comes to collect. Where this file quotes him, the old names were changed too.

## The ending (shown to the author and approved, 25 December 2026: "yes this is a dark story")
Wren's father is dead and Vaelen had it done: he is the one nobody can save. Vaelen lives and faces the court (my recommendation, put to him with the lines). **Built 30 December 2026**: `story_obsidian.inc` (the seal, the side with the sun, the court), and before the ship sails from Lalivero the gate, Sarah and Kalay (`After_*`; scenes GateDay, ShoreDay, KalayDay, begun by the wharf's guard once FLAG_SUN_SEEN is set).
What it rests on: Vaelen knows sunburn (MsgLaidVaelenSunburn, the laid table) because she has been to the side with the sun; Wren's father came home once with a peeling nose (14205-14279).
1. **Vaelen is beaten.** Isaac: "There's sun on the other side of your world. Did you know?" / Vaelen: "I've been there." / Mia: "Why didn't you tell anyone?" / Vaelen: "Then nobody would have needed me." / Garet: "Wren's dad found it. He told people." / Vaelen: "Yes. I had him stopped." / Veyra: "Get up. You're going to tell the court that."
2. **`???`, before she leaves with Heart.** "I did not see this coming." / Isaac: "Is Vale still going to be destroyed?" / "I do not know anymore." / Garet: "I'll take that."
3. **The side with the sun.** Those who were helped come through; nobody wants to be first, so Wren is. Wren: "It's so bright!" / Garet: "Don't look right at it." / Wren: "Papa didn't make it up." / Garet: "No. He didn't." His camp: an empty jar with her name on it. Wren: "Is he coming back?" / Garet: "No. I'm sorry." / Wren: "He was getting me some." She holds the jar up to the light; Garet sits down next to her.
4. **The court.** Maelis: "You don't have to stay." / Veyra: "I know." She sits down beside her. The verdict is not told.
5. **Kalay.** Wraith: "I grew up here. It looks the same." / Ivan: "You could stay." / Wraith: "I can't. Not yet." / Ivan: "You never told me your name." / Wraith: "I know." / Ivan: "Will I see you again?" / Wraith: "Maybe. Be careful, all right?" She leaves; the original ending plays as it always did.
To settle when it is built: how the party knows of the sun's side by scene 1, and that Wren's father found it (the Warning Galleries can show the first; the second needs a line or a find before the last fight, shown to the author first).

### Into The Lost Age (shown to the author and approved, 25 December 2026; built 30 December, all but "After the credits": the original's own ending already has Jenna find Felix)
The original finale stays as it is. Three short scenes round it, built with the ending:
- **After the Fusion Dragon, the Tunnel Ruins: the gate has shut for good.** Garet: "It's shut. I told Wren I'd come back." / Mia: "She has people looking after her now." / Ivan: "If Babi hears about this place, he'll try to dig it open." / Isaac: "Then we don't tell him. We don't tell anyone." (Why nobody in The Lost Age speaks of Nereth.)
- **Sarah hears of Sheba.** Sarah: "Did anyone see her land?" / Isaac: "No." / Sarah: "Then I'm going to look." She goes along the coast. Who Sheba is to her is still not said.
- Then Kalay (above) and the original ending.
- **After the credits:** early morning on the drifting island. Jenna walks the shore, sees somebody lying in the sand, and runs. Jenna: "Felix!" Black.
`???`'s doubt about Vale is answered by The Lost Age's own ending.
**The author's own idea for the last scene (25 December 2026): "Vaelin and her guards appearing in Weyard".** It sets up The Lost Age. Details and lines still to be approved, and so is the stronger version of the scenes above (Vaelen's last offer; Garet's promise to Wren; the doubt about the Wise One outside Venus Lighthouse; Wren waiting by the gate with Veyra), shown to him the same day.

**Built 31 December 2026, with the author's yes ("yes its needed because it setup more story"):** `Cliff_WhoLitIt`, scene CliffDawn, after Jenna's island and before the logo. All three guards live through their last fights as written. How the four got out is not shown yet: no footprints.

**An Ashfall version of The Lost Age follows when this one is done (the author, 25 December 2026).** So Vaelen in Weyard is a thread to be picked up there, not a loose end. Nothing of it is begun before Ashfall is finished. My proposal for the scene, shown to him, his yes still to come: she breaks out before the court while the party climbs Venus Lighthouse (days go by below); four sets of footprints lead out of the shut gate; last of all, after Jenna and Felix, sunrise on a cliff, Vaelen with Achlys, Lethe and Nemesis, the lit lighthouse behind them. Achlys: "You said you'd bring us here." / Lethe: "Are there people?" / Vaelen: "More than you could count." / Nemesis: "What's that light?" / Vaelen: "I don't know. Find out who lit it." All three guards must then live through the last battle; Maelis stays with Veyra.

To check before it is built: the last scene against The Lost Age's real opening (`games/tla`), and that Nereth's gear and Djinn do not break the password that carries a party over.

## No demo and no wide release until it holds up (the author, 25 December 2026)
"not yet. i dont want release a broken product. remember all the issues i found in less than an hr". A straight playthrough of what is built, looking for what he would find, comes before more new lands than the one in hand.

## Kaelen (the author's sheets, 30 December 2026)

Vaelen's most trusted knight: fair hair, dark armor, a long pale coat, a longsword. Lines are shown to the author before each scene is built.

1. Namaris, Duskwatch: beside Vaelen. Polite; no fight. She believes that everybody will be taken up. Vaelen sends her ahead to the mine.
2. Cinderpost: she runs the mine and works people too hard, for Vaelen has given her a date. Her little sister is one of the miners.
3. The Broken Pillar: she stops the party at the gate. Her own fight.
4. Vaelen shuts the way behind her, with Kaelen, the sister and the miners inside.
5. The lava creature: if the party goes back, she stands in front of whoever is about to be hit; she is no fifth member.
6. Before Vaelen, if she was saved: she asks why.
7. The ending: saved, she takes the miners home. Not saved, she got them out by herself, is hurt, and won't speak to the party.

Battle (built 30 December 2026, row 266, formation 576; no scene calls it yet): On Guard turns most of a weapon aside and answers it, and a spell breaks it; Long Thrust, Coat Sweep, Falling Blade on whoever is weakest, Pommel, and Last Order at half her HP.

## Persephone (the author's sheets, 30 December 2026: "i'll let you find something for her. this took a very long time to make")

"you can have [her] show up in the story at times. we need to make her evil to fit the name"; the part below and the first meeting: "sure". She breeds the monsters of Nereth and lets them loose on people because she enjoys it. There is no sad reason. She is older than Vaelen and nobody's servant; Vaelen pays her to keep the monsters off her towns, in people. Some of those sent "somewhere warm" went to her.

1. Zealandia, after the Trench (built 30 December, `scene/berth_persephone.inc`, FLAG_PERSEPHONE_MET): she rises out of the hole at Deep Berth beside the path. **Persephone:** "You killed one of mine." / **Garet:** "It was eating people!" / **Persephone:** "I know. That's what I feed them." / **Mia:** "Where do you get them?" / **Persephone:** "A woman sends them to me. She's very polite." / **Isaac:** "Who is she?" / **Persephone:** "Ask her when you meet her. How many of mine have you killed?" / **Ivan:** "I don't know." / **Persephone:** "Keep count. I will."
2. Namaris, the emptied town: on a roof, looking for whoever was left behind. 3. Obsidian: the lava creature is hers, and she watches the fight. 4. The ending: she is still out there. 5. The Monsterpedia full: one of everything she made is dead, she isn't smiling, and she comes for them. The secret boss.

Battle (row 267, formation 577): no trick and no weak moment ("she should be hard but gimmicks like that will hurt her too much"); three moves a round; Dead Drop on the weakest, Tear, Wingbeat, Red Stare, Swallow (she holds on), Feeding Time, Call the Pack, Nightfall ("she doesnt have a hard hitting move like rangarok": the hardest single blow there is, once a round at most, never more than four fifths of somebody's HP), and Let Them Out at half her HP, which nothing stops.
