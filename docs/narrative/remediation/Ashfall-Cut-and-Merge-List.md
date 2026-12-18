# Golden Sun: Ashfall. Cuts and merges

**To:** Ayre and the author
**From:** Claude, 15 December 2026
**Status:** approved by the author on 15 December 2026. Ayre still needs to check it against R560 before removing anything.
**Checked against:** R553 text and scene code. I do not have R560, so Ayre should confirm each entry still matches.

## Part 1. Reply to Ayre

- **Agreed:** encounters and story repairs proceed together. The captain's scene and the Suhalla Gate battle become mandatory.
- **Attached:** the complete `Ashfall-Narrative-Review.md`.
- **Two corrections to my own work:**
  1. The review named Jezera in the grain-road scene at Babi's palace [13448–13458]. That character is **`???`**. The review is now fixed.
  2. Draft 2, section 2 uses the false Jenna sighting [11577–11578]. That scene plays in Tolbi **after** Colosso. Aja's docks scene plays **before** it. Use the earlier docks decoy [12117–12121, 12966–12969] instead, and retire the later one.
- **Kegare now has three mandatory meetings.** Each needs its own purpose:
  - Mogall: she takes the face.
  - Altin Peak: she profits from it.
  - Lalivero: she admits what it was for.

**Short lines that acknowledge the new encounters.** Drafts, to be played only if the meeting happened:

| Where | Line |
|---|---|
| Altin Peak, Mia to her double | "You had my face in Mogall. Now you have my manners. What's left?" |
| Lalivero, Mia to Kegare | "We've fought twice, and I still don't know your name." |
| Suhalla, Aja to Isaac | "You and I have already settled, at Kalay, what your sword is worth against a signature." |
| Suhalla Gate, Isaac to Ash Jenna | "The cave. The docks. Now this. You're done." |

The Aja line assumes Isaac did not stop her at Kalay. Adjust it to your result.

## Part 2. How to remove things safely

1. Stop the scene from starting. Keep its flags and message numbers reserved.
2. Later lines that check the flag will then stay silent in new games and still work in old saves.
3. Move any item or coin reward to the scene that survives.
4. Remove the character placement too, so nobody is left standing with nothing to say.

## Part 3. Character crossover scenes

There are 22. I recommend **12 cuts, 4 merges and 6 keeps**.

### Cut

| Scene | What it gives now | Does that survive? | Later lines affected |
|---|---|---|---|
| **Aja and Heart**, Suhalla [13599–13605] | Heart refuses help from anyone | Yes, in her private talks with Isaac at Kalay | Heart, desert |
| **Ash Jenna and Heart**, Altin [13606–13616] | Heart wants Isaac, not games | Yes, in the desert meeting | Ash Jenna, Lamakan |
| **Ash Jenna and Kegare**, Xian [13617–13625] | Kegare is tempted to replace Mia for good | Yes, at Altin and Lalivero | Kegare, Altin |
| **Ash Jenna and Isaac**, Mogall [13554–13560] | "You can't save all" | Yes, at Lamakan. Kegare now owns Mogall | Ash Jenna, Lamakan |
| **Sarah and Ash Jenna**, Lalivero [13284–13288, 13485–13486] | Sarah will not give up | Yes, in the lamps and the Faran scene | None elsewhere |
| **Sarah and Aja**, Tolbi [13289–13293] | Aja's workers are afraid to speak | Yes, in the dockside merchant scenes | None elsewhere |
| **Sarah and `???`**, Tolbi [13662–13669] | `???` names Sheba | It should **not** survive. Sarah must find the name herself | Sarah, Lalivero |
| **Jezera and Sarah**, Tolbi [13508–13514] | Jezera ignores other people | Yes, in her step 1 | None elsewhere |
| **Jezera and Aja**, Lalivero [13524–13532] | Aja's goal: "one road at a time" | Yes, in Aja's scenes. Already removed by Draft 2 | The execution. Check its opening lines |
| **Jezera and Ash Jenna**, Tolbi [13533–13537] | Two scornful villains | Nothing unique | Ash Jenna, Lalivero |
| **Jezera and Heart**, desert [13538–13546] | Isaac asks Heart to say what is wrong | Yes, in Heart's own scene | Heart, desert |
| **Jezera and `???`**, Xian [13590–13598] | Isaac refuses to perform | Yes, on the Venus road [12606–12612] | Heart, desert |

### Merge

| Scene | Keep this part | Put it here |
|---|---|---|
| **Sarah and Kegare**, Altin [13651–13661] | Sarah asks, "Then what's your name? If your friends are hurt, we'll go to them." She is the first person to ask | The Altin medicine scene. It prepares Kegare giving her name |
| **Jezera and Kegare**, Lalivero [13515–13523] | "Would he thank me if I wore my own face?" | Kegare's scene with the old man, said to Mia |
| **Jezera and Kegare**, Xian [13547–13553] | Jezera watches people carry food and will not help | Becomes Jezera's step 1. Cut her later taunt |
| **Sarah and Heart**, Survey Cavern [13358–13367] | Sarah sees that Heart is hiding something and offers to help | Heart's shortened search, in Part 4 |

### Keep, with trimming

| Scene | Why it stays |
|---|---|
| **Aja and `???`**, palace [13448–13458] | Aja refuses someone far stronger. Nothing else shows her courage |
| **Aja and Ash Jenna**, Tolbi docks [13459–13466] | It leads straight into Isaac's first mistake |
| **Heart and Kegare**, Suhalla [13632–13641] | One lost a face, the other borrowed one. The best pairing in the game |
| **Kegare and `???`**, Xian [13642–13650] | The prediction that hurts: a man gives up his last medicine |
| **Ash Jenna and `???`**, Altin [13626–13631] | The second prediction. It pays off at Lamakan, which everyone plays |
| **Kegare alone with Isaac**, Suhalla [13583–13589] | "Would she ask for me a second time?" leads to her name |

## Part 4. Errands

### Sarah's search: many errands become one story

**Keep this chain:** the list at Kalay, then the false passenger list at Tolbi, then Sheba's plea from the palace, then the lamps at Lalivero, then Faran. Keep Elias and his brother.

| Errand | What it gives now | Recommendation |
|---|---|---|
| Public notice at Tolbi [12035–12042] | Others are warned of the swindler | **Cut.** The dock worker already warns them [11822–11823] |
| Kolima road message [12073–12081] | Sarah learns travelers go in groups | **Cut.** Kolima's own scene shows it |
| Lamakan tracks and strap [12199–12200, 12334–12339] | Clues that identify nobody | **Cut the reports only.** The Lamakan search itself is required before the docks and must stay |
| Mogall reports [12180 onward, 12659–12660] | Sarah hears of the injured man | **Merge** into one line. The rescue itself stays |
| Relief parcel to Kalay [11618, 11641] | Another sealed delivery | **Cut.** The lamp oil does the same job better |
| Lamp oil [12977–12982, 13034–13037] | The lamps stay lit, with a reward | **Keep.** It leads to the window lamp |
| Xian night watch [12661–12666] | A lamp burns for travelers | **Keep.** It prepares the same image |

### Heart's search at Kalay

| Part | What it gives now | Recommendation |
|---|---|---|
| Map and water questions [11485–11524] | Heart and `???` study the land | **Trim by half** |
| The tunnel disturbance [11525–11560] | Heart loses the trail and fears failure | **Keep** |
| The guard's report [11796–11807] | A dead end is filed | **Cut** |
| The fragment copy [11843–11858] | A mark nobody recognises is copied twice | **Cut** |
| Heart returns alone [11592–11600, 13221–13225] | She hides her failure and asks Isaac for time | **Keep.** Her best scene |
| Comparing the drains [12523–12531] | "It ruled out one path" | **Rewrite.** The fragment should point to the Rift |

### Aja's paperwork: the one place documents belong

| Errand | What it gives now | Recommendation |
|---|---|---|
| The clerk's testimony [11672–11684] | A man puts right his own silence | **Keep** |
| Warning about the letter [11954–11961] | Merchants stop trusting the seal | **Merge** into the clerk's ending |
| Wage statement [12960–12964] | Iodem hears of unpaid men | **Cut.** Draft 2's merchant carries it |
| Separate grain reserve [12886–12892, 13014–13018] | A 100-coin choice and a Vial | **Cut.** Move the Vial to the Suhalla guards |
| Refusing the seal [11722–11734, 12707–12710] | Soldiers stop obeying her | **Merge** into Aja's defeat. The player's help should decide who speaks up |

### Ash Jenna's trail

| Errand | What it gives now | Recommendation |
|---|---|---|
| Hired man's testimony [11784–11795] | One of her men confesses | **Merge** with the next |
| Hidden letter [11688–11697] | Proof she planned to separate the party | **Keep** as the single follow-up |
| Kolima road warning [12043–12051] | People travel together | **Merge** into the bridge keeper's ordinary lines |
| False sighting after Colosso [11577–11585] | A second decoy | **Cut.** Reuse the sailor's shame in the docks scene |
| Dressings for the gate [11870–11885] | Suhalla helps men it resents | **Keep.** It follows naturally from Isaac's second mistake |

### Kegare's effect on Mia

| Errand | What it gives now | Recommendation |
|---|---|---|
| Altin shop refuses Mia [11859–11869] | Mia pays for Kegare's lie | **Keep** |
| Replacing the medicine [11503 onward] | Mia repairs the harm | **Keep** |
| Caravan warning [13024–13031] | Families are told to be careful | **Cut.** Kalay already learns this [11601–11604] |
| Name on the Xian receipt [12065–12072] | A clerk omits or records "Mia" | **Cut.** Later lines in Altin, Xian and Lalivero check it |

### Smaller mainland errands

| Errand | Recommendation |
|---|---|
| Kolima rebuilding [11965–11981] | **Keep.** The best small quest on the mainland |
| Lunpa's stolen food [11997–12016] | **Keep.** It ends with people eating |
| Waystation firewood [12253–12259] | **Keep** |
| Xian training tree [11986–11995] | **Keep** |
| Vault messages [11908–11910] | **Cut.** It repeats Kalay's list |
| Ship's record of the crossing [12017–12024] | **Cut** the signature. Keep one line of thanks |
| Tolbi passenger roll [12124–12132, 12135–12136, 12164] | **Stop it blocking the ticket keeper.** Keep the waiting sister as an optional scene |
| Gondowan guards' dispatch [12282–12291] | **Merge** with Heart's new confrontation. The north or south choice must survive, because it decides which supplies reach Suhalla later [12402–12410] |

### Blackmere, Mournhollow, the Ossuary and Veilrest

**Proposal: one story. "Where did the people of Mournhollow go?"**

1. Mournhollow: empty homes and a child's drawing.
2. Blackmere: the ration clerk knows the carts were turned away.
3. The gaol: the people were held there. The party frees a survivor.
4. The Ossuary: some were buried. The party gives them peace.
5. Veilrest: some escaped, and one recognises the drawing.

| Errand | Recommendation |
|---|---|
| Boy who steals the purse [12800–12844] | **Keep.** The most human scene here |
| Gaol rescue [13674–13683] | **Keep.** Step 3 |
| Parish shelter hearing [12413–12426] | **Keep**, as a separate story |
| Veilrest fever and herb garden [12430–12435, 12714–12721] | **Keep** |
| Yard and dispatch tallies [12695–12696, 12726–12728, 12750–12755] | **Cut.** The freed bread survives in the boy's ending |
| Mournhollow date comparison [12389–12395, 12761–12763] | **Merge** into one talk with the clerk |
| Copying the grave marks [12541–12547, 12630–12632, 12705–12706] | **Cut the copying.** Let the marks name the families |
| Veilrest water errand [12496–12509] | **Cut.** The garden covers it |

**This changes existing story.** The text now says their fate is unknown [12385, 12400]. The proposal answers it.

### Varethia

| Errand | Recommendation |
|---|---|
| Eldermere levy and the miller [13306–13320] | **Keep.** A real choice with two good answers |
| Caer Vareth hearing and tomb rolls [13346–13355] | **Keep the hearing. Cut the extra trip** to the registrar |
| Dunrath captain and clerk [13376–13393] | **Merge.** Let them meet face to face. Today the player carries messages between two people in one building |
| Hollow Crown and Sepulcher | **Keep**, with Draft 2's answer |
| Veylan's overdue boat [12569–12581, 12673–12680] | **Keep** |
| Veylan lamp, shoal warning, medicine and rope [13195–13199, 13209–13214, 13226–13230, 13278–13283] | **Merge four into one:** fit out the rescue boat, then see it sail |

## Part 5. What must not be lost

- **The Lamakan search check** at the docks. Cutting it would let players skip required events.
- **Rewards:** the grain-reserve Vial, the dispatch boots, the Ossuary armlet, Veylan's payments and every chest.
- **Fights, puzzles and maps:** none are proposed for removal.
- **Mia's reputation thread:** all of it depends on Altin, which stays.
- **Old saves:** anyone partway through a cut errand must be able to finish it or have it close quietly.

## Part 6. Questions

**For the author:** both answered yes on 15 December 2026. The cuts and merges are approved, and Mournhollow's answer is written in `Ashfall-Mournhollow-Story.md`.

**For Ayre**
1. Does anything here conflict with R554 to R560?
2. In R553 the passenger roll shares one check with the Lamakan search (`KalayTolbiDocks_ManifestReady`). Can you release the roll and leave the Lamakan part untouched?
3. Can Heart's Gondowan scene absorb the two guards and their choice?
4. Which rewards have I missed?
