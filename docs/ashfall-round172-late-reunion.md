# Pass 459 — Round 172: late-game character continuity

Author-directed priority: Heart in Suhalla Desert South and ??? at Venus Lighthouse exterior. Source commit `74d0c26aafc0e32adb44889f5078be06e0c0c8ce`; base `0d379a75e2`. This supersedes the proposed Observatory round. No mandatory playthrough, terrain change, main merge or Claude-reserved content edits.

## Implementation
32 appended English messages. Both duels now distinguish prior meetings from unseen routes; early pair and Rift flags gate Heart recognition, early pair/Rift/road contact gate ??? recognition. Prior callbacks (Kalay, patrol, road choice, survey) retained, and old first-meeting text remains intact for missed encounters or legacy saves. Heart's returning exchange acknowledges Isaac, Matthew's injury, fear of her commander, and her unsuccessful search for home. After losing, she addresses Isaac by name and leaves fearing her commander. ??? treats Isaac's Psynergy as a continuing investigation, retains Heart's authority relationship, party bind, concealed identity, Grave Eclipse and thirty-year foreshadowing. No new flags, combat changes, movement changes or name reveal. Existing scene portrait wrappers preserved; no new Eventforge choreography was needed for dialogue-only work.

## Native results
Exact ROM SHA256 `24768f08f2de1b468098bb808992b34da020a9d3e6237b8a04b32d27061de9bf`; ELF `c49a3bc005e34098407b773e2fd41d0d3e422feecd0bef76e09a3f8adf6ed65a`. Native build passed after interrupted rebuild was resumed. All nine diagnostic scenarios passed on this exact build:
- heart-early-only
- heart-returning
- heart-returning-victory
- heart-unseen
- mystery-early-only
- mystery-returning
- mystery-returning-victory
- mystery-road-only
- mystery-unseen

Both actual victories reached revised aftermath, completion flags and Save/Continue. Strengthened four-member diagnostic save from Round169; not natural campaign progression or representative difficulty. Native sampled dialogue captures reviewed, no fresh defeat-route or paired throne validation. No author release acceptance implied.

## Validation
16 focused tests passed, one expected historical scope failure. Additional older combat test in initial wider run failed to compile its extracted host C harness because of later unrelated enemy AI identifiers; source and that test are unchanged by this round. Initial gate prefix harness needed to omit the new unused local, with its assertions unchanged. Updated live story contract to cover both dialogue branches without weakening original protected catalogue pins. 8,468 story contracts passed; 280 protected messages unchanged; 1,786 messages, 2,172 pages, max 27 columns, zero width violations. Strict tracker and beat validation rerun after metadata update. Full repository suite and remote CI not rerun.

## Next
User review of these late-game exchanges; broader paired throne outcomes and natural acquisition still open. Resume Observatory rotation afterward.
