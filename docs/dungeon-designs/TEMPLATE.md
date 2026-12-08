# Dungeon design brief: <name>

> Copy this file to `docs/dungeon-designs/<id>.md`. A brief is written and approved **before** any map is
> generated or rebuilt. Dunforge, the hall brush and the quest solver carry out an approved brief; they do not
> decide any part of it.

| Field | Value |
|---|---|
| Master tracker assignment | `docs/ashfall-master-tracker.json` entry `<id>` |
| Location manifest | `docs/locations/<id>.json` |
| Brief status | draft / under review / approved (date, by whom) |
| Owners | design: Raven · brief and generation: Claude · native verification and tracker: GPT/Ayre |
| Source checkout | commit the brief was written against |

## 1. Identity
- **Premise (one sentence):** what this place is and why it is the way it is.
- **Theme and mood:** two or three words, then what they mean for the space.
- **Signature mechanic:** the one idea the whole dungeon develops. Name it and say how it changes what
  the party can reach.
- **What the player should remember:** the image or moment they will describe afterwards.

## 2. Campaign fit
- When the party can enter, and what it must not require (Psynergy, items or flags from later in the campaign).
- Party composition at that point.
- Mandatory or optional; the bypass that must keep working.
- Narrative purpose: what the visit changes for the world or the characters, and what it must not contradict.
- Entrance and exit coordinates, kept unless a change is approved separately.

## 3. Existing functionality (keep)
List everything already implemented and verified, with flag numbers, message symbols, items, scenes and native
evidence reports. Anything listed here is preserved unless section 9 names it and the author approves the change.

## 4. Set-pieces
For each (two or three): purpose, what the player sees first, what it teaches or pays off, and whether it is
hand-built, pinned from a native map, or generated.

## 5. Progression (teach, develop, test, pay off)
A numbered sequence of steps. For each: what the player sees, what they do, what changes (water, doors, routes),
the flag it sets, and how a player who is stuck learns what to try (inscription, visible state, message).
Every state needs a safe retreat to the entrance.

## 6. Floor plans
One plan per room, in cells, with entrances and exits at their existing coordinates. Show the route in each
mechanism state. Legend first. These are proposals for approval, not tile geometry.

## 7. Art direction
Native source maps (tileset family), what to use and what to avoid, animation requirements, density limits.

## 8. Rewards, encounters, guardians
Existing rewards kept; anything new is marked **proposed, needs approval**.

## 9. Changes proposed (needs approval)
Each change on its own line with its reason, risk (flags, saves, resources, entrances) and what stays the same.

## 10. Old-save compatibility
How every existing combination of flags maps to the new layout's state, so no save can load into an impossible
or trapped state.

## 11. Acceptance criteria (four gates)
1. **Implementation:** what must be built, with static checks (collision containment, reachability per state,
   quest-solver proof of the chain, no shortcut past the mechanism).
2. **Native verification:** diagnostic runs, animation captures, every state, Save/Continue.
3. **Natural progression:** an unseeded campaign arrival to completion and return, with the bypass intact.
4. **Author approval:** visual and narrative sign-off by Raven.
A gate is never marked passed on evidence from a lower gate (a diagnostic run is not natural progression).

## 12. Open questions
Decisions only the author can make.
