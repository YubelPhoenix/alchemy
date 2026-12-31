# The Obsidian Expanse

Lines shown to the author 30 December 2026, 18:28; "yes", 18:30.

**Cinderpost.** The woman at the cookhouse: "If you're here to dig, eat first." / **Garet:** "We're not here to dig." / **Woman:** "Eat anyway. Somebody should." Then Kaelen and her little sister, **Ebba**, one of the miners. **Ebba:** "They've been down there since yesterday." / **Kaelen:** "Four more days, and nobody ever has to dig again." / **Mia:** "One of them fell asleep standing up." / **Kaelen:** "I know. I carried him out." / **Isaac:** "Vaelen only has six places." / **Kaelen:** "That's not true." / **Ivan:** "She told us after you left." / **Kaelen:** "Get out of my mine."

**The Broken Pillar,** after Kaelen's fight. The gate shuts with her, Ebba and the miners behind it. **Kaelen:** "Ma'am? We're still in here." / **Ebba:** "Is she coming back?" / **Kaelen:** "She knows we're in here." / **Garet:** "Isaac, Vaelen's getting away." The player chooses: go back for them, or go after Vaelen.

**The lava creature,** if they go back. **Persephone,** watching: "That one took me a year. Be careful with it." In the fight Kaelen steps in front of whoever is about to be hit. **Ebba,** after: "You can put the sword down now." / **Kaelen:** "In a minute."

**In front of Vaelen,** if Kaelen was saved. **Kaelen:** "You shut the gate on us." / **Vaelen:** "Yes." / **Kaelen:** "Why didn't you tell me it was six?" / **Vaelen:** "You would have stopped digging."

**The ending.** Saved: **Kaelen:** "I'm taking them home. All of them this time." Not saved: she walks past, hurt, with Ebba, and doesn't look at the party. **Ebba:** "She got us out. You didn't."

**The Monsterpedia full.** **Persephone,** not smiling: "That was the last one." / **Garet:** "You told us to keep count." / **Persephone:** "I raised that one by hand." / **Isaac:** "How many people did it eat?" / **Persephone:** "I don't count those." After she loses: "I can make more." / **Isaac:** "No. You can't."

## Looks (shown to the author 30 December 2026, 19:10; approved 19:24)
The lava creature: `battleforge/creatures/lava_creature.py`, sculpted as distances and rendered small, nothing of the game's recoloured; about twice Isaac's height.. Moves proposed: Slam; Burning Hands (Grabbed, and burning); Molten Spit (two, may set on fire); Crust Over (weapons barely hurt it until water or ice cracks the shell); Eruption (all, a turn's warning).
The woman at the cookhouse and Ebba: `sprites/story_people/cinderpost.py` (in the game as sprites 794 and 795).

## Built, 30 December 2026

- **The rooms** (`map_factory/old_hall.py`, `the_seal.py`, `lava_altar.py`, `warning_galleries.py`): what the first people laid, in one old stone. The seal: a causeway over a drop, a hall with columns, steps and the sun in its floor. The altar: faces over the fire, the way out to it gone down. The galleries: brick, columns between the pictures. The camera shows the altar and the door before anybody speaks.
- **Persephone's last visit** (`scene/berth_persephone.inc`): when the Monsterpedia is full and Nereth has seen its sun, at the hole at Deep Berth; formation 577; the journal says where to go.
- **Vaelen's battle music**: "No Room for You" (47), made over with the drop (`tools/music/compose_four.py`, `no_room`).
- **Balance** (a party of level 42 that heals with Mia and strikes at the weakness, no Djinn and no summons): Kaelen down to a quarter, Nemesis to a third, Vaelen to a fifth, Menardi Atropos to two fifths. A party that uses its Djinn wins. Atropos at the altar has her own measure (FLAG_ALTAR_PENDING), for her fire was made for the end of the Rift.
- **The towns afterward** (`field/story_later.inc`): what people say once something has changed for them; one table, looked up when a line that has always been said is about to be shown.
