# What makes a fight tense here

The author, 29 December 2026: "I think making battles more tense would help us greatly overall. Isaac's party is so overwhelming powerful that they can trivialize fights easy"; "All our fights are generally 4vs1"; "I give full authority to do as you see fit. It would benefit you to research other turn based jrpgs".

Taken from elsewhere, and what it means for us:
- **Stakes, and an easy retry.** Metaphor: ReFantazio's battle lead wants a careless player to lose, and in the same breath asks for easy retries and quick filler fights (GamesRadar). Ours: a loss puts the party back near the fight; ordinary fights are few and short.
- **Turns are the real currency.** Shin Megami Tensei's Press Turn and Octopath's Break are both about winning or losing turns. Ours: enemies together take at least three turns to the party's four, by helpers (`sBossHelp`, namaris_four.c) or by a duel's boss acting twice; a warned move can be broken, which is our Break.
- **Say it before it happens, and let it be answered.** A stun of one round can't be answered; a warned blow can. Every boss has one warned move, and at least two ways to meet it (guard, and one element or status).
- **Statuses must work.** Bosses immune to everything throw away half the player's kit (Game Developer; Etrian Odyssey is the good example). Ours: a boss can be held once, then is wary for some rounds (`BOSS_WARY`), and its raised or lowered stats always move.
- **Small things at full strength beat a long trickle.** Chained Echoes heals after every fight and balances each one to use the whole kit. We keep Golden Sun's walking PP, so ordinary fights are balanced against a full party too.
- **What reviewers said of Golden Sun itself:** too easy, too much healing, summons that end a boss in a couple of hits. Ours: repeated summons do less to a boss (`sBossSummonShare`), and Wither and Kindled press on healing.

Numbers to hold a fight to (`/tmp/play/cb.py` style runs, the party at the level players arrive with):
- a party that only swings loses, with the boss under half;
- a party that heals and answers the warned move wins with somebody hurt, in six to twelve rounds;
- nobody whole falls to one unwarned blow (seven tenths of HP at most);
- no random instant deaths.

## Worth building, from other games (told to the author 29 December 2026; he asked "Is there anything else we can build from other jrpgs?")

In this order. Battle parts go in the Crucible first. Party talks are shown to the author before they are built.
1. Retry a lost fight from its start; a difficulty choice at a new game (The Lost Age gave hard mode only after an ending).
2. Break (Octopath): enough hits of the right element cost a boss its next turn.
3. Party talks (Tales): short, optional, at inns, about what just happened; Garet, Ivan and Mia about equal.
4. Hunts (Final Fantasy XII): a board asks for one named monster; a home for our own creatures.
5. Every major boss changes at half (moves, a line, a plan).
6. Towns that remember (Suikoden, Trails): lines change after great events.
7. Team attacks (Chrono Trigger): two characters, one move, both turns. Last, for each needs its own animation.

Base rules to change so that new bosses are not trivialised: repeated group healing weakens and recovers; a second weapon howl in a round is weaker; walking PP is slower in dungeons; statuses land on a boss once, then it is wary.

## Built 29 December 2026 (the author: "Ok I like that"; "I did give you permission to take stuff from other jrpgs")

- **Break** (`battle/added_effects.c`): four hits of the element a boss resists least put it down: it loses its next turn, forgets what it was getting ready for and takes a third more. Each time it needs one more hit, seven at most.
- **Company** (`namaris_four.c`, `sBossHelp`): with helpers beside it a boss acts once a round; alone, twice.
- **Against a boss only:** healing one hero round after round gives 100, 84, 67, then 50 of 100, and comes back when it is left; a weapon that howled last round too does 70 of 100.
- **A boss loses one turn to a stun or sleep**, never more.
- **Bosses side by side keep one size** (`Battle_StepEvenSizes`): the camera made whoever stood nearer up to a third larger (the author, 30 December 2026, of "???" and Heart). Her rifle and her dash are gone.
- **The Rift's bosses for a party just come from the gate**: "???" and Heart 2000 HP each and 55 of 100 of their damage, the Wraith 4000; the test party wins at 32 and 36 with one or two down.
- **One of the party who has lost a turn to ice, sleep or a stun can't be frozen, stunned or put to sleep again until they have had one** (a player's comment, 29 December 2026).
- **Test party** (it hits the weak element and casts Wish Well, no Djinn, no summons; the healing before this day's afternoon picked the wrong spell, so older numbers from it are too gloomy): Cistern Beast won, 7 rounds; Rusk won with one standing; Saltmaw won, 12; Undertow won with three standing, 20; Corvus won, 14; Dresk won, 15; Jezera at level 8 won, 6; Lamp Moth lost with it at a tenth; Royal Sentinel lost at an eighth; Veyra lost with 28 HP left of 4199.
- **Halfway** (`boss_halfway.c`): the first turn a boss has at half its HP it gets ready for something. The game shows it and never says what stops it (the author: "You don't want the hints too obvious"): fire is put out by Mercury, water and ice by Mars, wind and sparks by Venus, rocks by Jupiter, a swing by three weapon hits, and Break always. It comes last in the next round, so everyone has a turn to answer. Unanswered it takes about four tenths of everyone's HP, half that for whoever defends, and the boss keeps it. From half on, a boss with no company acts twice a round. Not for Veyra, Atropos, the Wraith, "???" and the Crucible's own bosses, which have their own.
- **A lost fight can be fought again at once** (`battle_retry.c`), with everything as it was when it began, and the Djinn and gear changed first if wanted. Not where the story goes on from a loss.
- **Normal and Hard** in the settings menu, where auto-sleep was: on Hard foes hit a quarter harder and take a sixth less.
- **The first game's own bosses have about half as much HP again**, for a test party with no Djinn and no healing went through Saturos in four rounds. Now 7 to 13 rounds, Saturos and the Hydros Statue the closest.
- **Two together** (`duo.c`): six attacks, one for each pair, in one hero's Psynergy list (Isaac: Twin Blades with Garet 14, Frozen Earth with Mia 20; Garet: Firestorm with Ivan 18; Ivan: Dust Storm with Isaac 17; Mia: Ice Storm with Ivan 22, Steam Burst with Garet 24). It takes the turn of the one who calls it, and the other joins in and keeps theirs (the author, 30 December 2026: losing it was annoying), for which it costs more PP and the second part does three fifths; each hero joins once a round, and nobody who is asleep or stunned does; each part is of its own element, so together they answer two weaknesses.
- **Nobody of the party wastes a turn on a foe who has already fallen** (`retarget.c`; a player's comment, 30 December 2026). As the turn begins, before anything is paid, the aim moves to the nearest foe who stands; of two as near, the one with more foes in reach. The range and its falloff are counted from there, so an area attack is a little stronger than when it was left on the empty place. Only abilities against foes: heals, revivals and potions stay on the party. Enemies choose at their own turn and never needed it. Not in link battles, where both consoles must play the same round. Checked by `watch/retarget.py`.
- **More enemies than a byte can count** (`UNIT_KIND`, `battle/battle_unit.h`): an enemy past the 247th has ENEMY_ID_WIDE for its id and its own in `enemyId`; code that wants to know which enemy a unit is asks UNIT_KIND. `Formation.memberIds` are halfwords (24 bytes a formation), and the wide ones' "beaten" flags start at FLAG_ENEMY_WIDE_BEATEN. The boss AI is its own object now: the battle's bank was full.
- **Namaris has its own enemies** (30 December 2026; `creatures/namaris_beasts.py`): Snow Jackal, Rime Vulture, Thicket Imp, Choir Knight, Slag Scorpion, Stoker, two moves of their own each. Every place in Nereth has five to eight mixed groups.
- **What makes an ordinary fight tense** (`battle/pressure.c`; the author, 30 December 2026, after a freeze caught him: "the tension was up there in a good way"). Each is laid by a few monsters, and each has an answer. *Grabbed* (Frost Trunk, Grotto Maw, Cistern Drake): one hero at a time is held, can't act and loses 7 of 100 HP a round for three rounds, until the holder has lost 18 of 100 of its HP (6 for one of 1800 HP and more), sleeps, is stunned, frozen or falls; never the last hero standing. *In front* (Choir Knight, Crown Armor): for two rounds it takes every single blow meant for the others; what reaches several goes past it. *Stolen* (Thicket Imp): it takes a set Djinni, which comes back when it falls or the fight ends in any way. *Marked* (Sundial Hawk, Headsman): it picks somebody, and the blow comes a turn later, so defend or heal them. *Help* (Rust Beetle, Dust Scorpion): they call their own kind. *Furious* (Snow Jackal, Rite Keeper, Horn Raptor): the last of a group hits three tenths harder and pulses red. `watch/grabbed.py` plays every way a grab can end and checks that everybody stands where they stood. An enemy's HP written in a test needs its gauge (unit+0x14) too, or the game works the old HP out again.
- **One rare monster for each part of the world** (`creatures/rares.py`, `overworld/overworld/rares.inc`; Final Fantasy XII and Xenoblade): Longlegs, Old Briar, Grumm, Linen Jack, Marrow, Brand, Verdigris in Weyard; Kingsmane, Hobnail, Deepwing, Burrtail, Old Gold in Nereth and the Rift. One encounter in forty, one in a hundred and twenty once beaten, with a boss's music. Three moves of their own each, and each always leaves a thing nothing else does, for a smith.
- **The Monsterpedia counts** (`field/enemy_book.c`): "93 of 200", with those that can be missed for good in neither number (`watch/monsterpedia.py` works it out and fails when nobody has said whether a new enemy can be missed). A quarter: Water of Life; a half: Cleric's Ring; three quarters: Hyper Boots; all: Tracker's Band, and the author's own secret boss when it is drawn.
- **A boss with company counts as beaten however many fell** (tools/qa/test_boss_company_results.py).
- **Next:** a journal, the enemy book, party talks, hunts. No official promotional art in the talks: our own mugshots.

## Brenna's twelve weapons (built 30 December 2026)

In the domed house by Caer Vareth's gate (`Brenna_Talk` in `field/story_scenes.c`, room `map_factory/brenna_forge.py`). She takes what a rare monster leaves, and it has cooled once a battle has been won. Each weapon's Unleash calls the monster it came from (`battle_anim/parts/forged_beasts.inc`), drawn as large as when it is fought and never larger (the author). Another of the same material makes another of the same weapon.

| Material | Weapon | Attack | Unleash |
|---|---|---|---|
| Long Plume | Plume Rapier | 136 | Long Kick: one enemy, may stun |
| Briar Heart | Briar Staff | 126 | Full Bloom: three, may put to sleep |
| Grumm's Tusk | Tusk Mace | 146 | Grumm's Club: one, defense down |
| Grave Linen | Linen Ankh | 132 | Wrapped Up: one, seals Psynergy |
| Black Marrow | Marrow Sword | 152 | Three Lights: one, may haunt |
| Red Horn | Red Horn Axe | 158 | Red Rush: three |
| Green Clasp | Clasp Knife | 154 | Green Rot: one, deadly poison, and howls more often |
| King's Mane | Kingsmane Sword | 164 | King's Roar: everyone near, attack down |
| Hob Iron | Hob Hammer | 170 | Hook and Hammer: one, defense down hard |
| Deep Scale | Deep Rod | 158 | Low Tide: everyone near, may blind |
| Thorned Tail | Thorn Axe | 176 | Burr Swing: three, deadly poison |
| Gold Scale | Goldscale Sword | 182 | Old Gold: three, resistance down |

## Runa counts them (built 30 December 2026; lines approved the same day)

She sits by the notice board in Caer Vareth (`Runa_Talk`, `field/story_hunts.inc`) and counts the five hunts and the twelve rare monsters. Two: 2000 coins. Six: her whistle, and rare monsters come twice as often. Eleven: Runa's Coat (Defense 50, Agility +20, HP +40). All seventeen: Runa's Ring (weapons Unleash a fifth more often).

## The later four hunts (built 30 December 2026; lines approved by the author the same day)

Each belongs to a town and to the person there who asks (`field/story_hunts.inc`), and each has one rule of its own (`battle/hunts.c`):

- **Saltpaw**, Bleakwatch, asked for by Maud once the square has heard the letter. It goes under the salt, where next to nothing reaches it, and in the next round comes up beneath whoever is defending.
- **The False Lamp**, off the Shoal-Market's pier, asked for by Berit once the Lockworks are drowned. Its lamp keeps two fifths of everything away; Mercury or Jupiter puts it out for four of its turns.
- **Old Thatch**, top of High-Roost, asked for by Aja. A weapon does four tenths to it in the air; Venus or Jupiter brings it down for four of its turns.
- **The Baker**, the bakery in the Lower Quays, asked for by the shopkeeper. Its flour hangs in the air, and any fire then burns everybody, itself most of all; Mercury or Jupiter lays the flour.

## Bosses and the 9999 HP limit

Every boss already grows with the party (`BattleUnit_Set`, game/party.c), up to level 99. HP stops at 9999, which only Vaelen, Persephone and Achlys reach. Past level 46 (Achlys, 56) they take less from each blow instead, by what the limit cut off (`Hunt_PastLimit`, hunts.c). Don't add a second scaler.
