# Quest Factory (quest_gen v2)

One JSON quest config becomes reviewable source, static checks and headless playthrough tests.

```sh
python3 quest_factory.py check CONFIG.json REPO [--json out.json]   # validate + generate in memory + lint the quest graph
python3 quest_factory.py plan  CONFIG.json REPO                     # the diff, touching nothing
python3 quest_factory.py apply CONFIG.json REPO                     # write it (an isolated worktree), all-or-nothing
python3 quest_factory.py test  CONFIG.json REPO --out DIR           # after apply: runner scenarios for the quest's paths
python3 ../runner/ashfall_runner.py DIR/quest-<id>-golden.json --backend headless --rom R --elf E --base-save S --out runs/x
```

CI: push a branch matching `dev/*quest-factory*` and `.github/workflows/quest-factory-verify.yml` applies the
demonstration (`examples/demo_watch_patrol.json`) to the runner's checkout, builds the ROM with it, generates the
scenarios and plays them headless in parallel. The demonstration is never committed to the campaign.

## What it generates (append-only)
- Flags: next free values in 0xa0d-0xee1 (not in flags.h, the registry, retired, or any hex literal in flags.h), defined in flags.h.
  Declared `flags`, plus `stage_<s>` for each stage and `<battle>_pending` / `<battle>_won` for each battle.
- Messages at the end of `games/tbs/text/en.po`, contiguous IDs, named `Msg<Quest><Key>`, paginated 27x3 at sentence/clause boundaries.
- `games/tbs/src/scene/quest_<id>.inc`: one event per NPC and trigger kind, the battle requests, and `Quest<Id>_OnEnter`.
- One `#include` after `include_after`; one trigger row per NPC and kind at the **top** of its table; overlay imports for every
  engine routine the code calls; for battles, one `Quest<Id>_OnEnter();` line after `enter_hook.after`.

## Trigger wiring (Scene_FindTrigger takes the first match per request and actor)
Our row goes first. When the quest has nothing to say, the event reproduces the actor's original rows of that kind in order,
with the engine's condition rules: `CONDITION_ALWAYS`; a plain flag holds while the flag is **clear**; `IF_FLAG_SET(flag)` while set.
Conditional multi-row NPCs are therefore supported. Rejected (wire by hand): another trigger form naming the actor
(`TALK_TRIGGER_FACING`, `TRIGGER_TALK_HALTED`, phased Mind Read), an unparsable row, an actor symbol that cannot be resolved.
`chain_first` shows the original line before the quest's `script`.

## Config
```jsonc
{ "id": "watch_patrol", "scene_file": "games/tbs/src/scene/alderwatch.c", "include_after": "alderwatch_services.inc",
  "stages": ["accepted", "done"], "flags": ["bombs_given"],
  "battles": {"patrol": {"zone": "ENCOUNTER_ZONE_…", "slot": 0, "formation": "FORMATION_…", "enemies": 3,
              "return_scene": "SceneId_…", "return_entrance": 1, "backdrop": "ResourceId_… (optional)", "music": "MUS_… (optional)"}},
  "enter_hook": {"file": "<scene file or an .inc it includes after the quest>", "after": "<an exact, unique line in the initializer>"},
  "messages": {"key": "text"},
  "npcs": [{"name": "…", "table": "s…Triggers", "actor": 12,
            "when": [{"if": COND, "script": [STEP…]}], "script": [STEP…], "chain_first": true,
            "mind_read": {"when": […], "script": […]}}],
  "test": {…} }
```
Steps: `say`, `say_leader`, `ask` {`yes`,`no`}, `if` {`then`,`else`}, `set`, `clear`, `stage`, `give_coins` {`once_flag`},
`take_coins`, `give_item` {`count`, `stackable`, `once_flag`, `full_say`}, `take_item` {`count`}, `battle` (last step of its branch).
Conditions: `flag`, `not_flag`, `stage`, `not_stage`, `won`, `has_item` {`count`}, `coins_at_least`, `all`, `any`.

Battles reuse existing encounter zones and formations (combat data is GPT's domain); the request mirrors the campaign's
scripted battles (survey_cavern.c, gaol.c). `<battle>_won` is set only for the exact defeated count on the exact return
scene and entrance; a defeat, retreat or stale result clears the pending flag without winning.

## Checks (`check`)
Errors: a message never shown, a flag read but never set or never used, a battle nothing reacts to, a `when` that repeats an
earlier condition (dead), plus every validation and generation refusal. Warnings: record flags never read, stages nothing tests,
empty guards. `check` also simulates the paths and fails if the golden path changes nothing.

## Tests (`test`)
The simulator plays the config: **golden** (every offer accepted, NPCs revisited until nothing changes, battles fought with
the runner's `fight` step, Mind Read lines checked with the L shortcut, then a native save, a power-cycle reload and a second round
of talks that must change nothing), **decline** (first question answered No with the cursor, then accepted on retry), and
**full_bag** (every party member's bag full at the first item reward; the reward must stay claimable). Each step asserts flags,
coins and item deltas. Scenarios are diagnostic starts (patched save) with ordinary key input afterwards: evidence that the
quest plays as configured, never natural campaign acceptance.

```jsonc
"test": {"start": {"scene": "SceneId_…", "entrance": 1, "flags": ["0x…"], "coins": 100},
         "npcs": {"<name>": {"scene": "SceneId_…", "stand": [x, z], "face": "DOWN"}},
         "mind_read_shortcut": "0x88d",          // the L shortcut: party member << 10 | ABILITY_MIND_READ (shortcuts.c)
         "items_not_held": ["ITEM_…"],           // asserted at the start: item deltas assume the party holds none
         "base_save": "goma-bridge-early.sav"}    // ci-fixtures/field save whose party can win the battles
```
NPCs in one scene are reached with `walk_to`; another scene starts a new diagnostic segment carrying the flags, and a segment
that would need items carried across is refused rather than faked.

## Runner additions used by the tests
`fight` (wait for the requested battle, fight it with Attack through `battle_controller.fight`, require the ending),
`free` with `pre` (a key before each A: RIGHT answers No), and `fill_inventory: "party"` (all eight characters' bags).

## Known limits
- A Mind Read line from a generated event shows in the ordinary message window (MSGNO rows use the engine's own display).
- `give_item` with `count` > 1 sets its once-flag after the first item is confirmed; the rest stack onto it (stackable items only).
- Item deltas assume the party starts without the quest's items (`items_not_held` is asserted, not assumed silently).
- Walking uses the runner's straight-line walker: `stand` positions need an open path from wherever the party is.
- No formation, encounter zone, NPC placement or map editing: those come from their own owners and tools (Map Factory for maps).

### State-aware dungeon review (Round 269)
`solve.py PLAN.json --json REPORT` searches reachable components after each cast, preserving cast order and the actual standing side of a closing gate. Optional `cast_from: [[x,y],...]` limits valid cast positions on the puzzle's floor; `goal_requires: [key,...]` prevents accepting an accessible reward without mandatory puzzle flags. Successful reports include `cast_positions` corresponding to `order`. A blocked starting cell cannot seed movement. Still static: no heights, actor blocking, abilities/PP, moving platforms, forced player displacement or repeatable toggles. These require additional authored and native checks. Existing `walkable_now` is a declaration-order snapshot helper, not the chronological solver.

### Bounded NPC progression contracts (Round 279)

Optional `progression_review` on a quest config checks the actual modeled talk and Mind Read branches instead of only the golden path. It gates `quest_factory check`, `plan` and `apply` (including direct `quest_gen` plan/apply). `python progression_review.py CONFIG.json` emits a standalone JSON diagnostic after config validation. Existing configs without this block retain the previous workflow.

See `docs/round279-evidence/Patrol-Contract.json` for a complete scratch fixture. Declare:

- `cases`: named starts with coins, local flags, external flags, items and optional `bag_full` (defaults false). A full-bag start has an abstract make-space recovery edge.
- `goals`: named alternative completion conditions in the existing condition language. Every reached state must have a route to some goal, and each declared alternative must be reached in at least one case.
- `invariants`: `{"if": COND, "requires": COND}` implications checked at interaction boundaries.
- `clues`: local flag -> list of message keys that must have been shown in **prior visits** before that flag is first acquired. This checks message availability, not whether the language is helpful or the NPC is physically reachable.
- `award_limits`: cumulative modeled awards per run, e.g. `{"coins":70,"ITEM_SMOKE_BOMB":3}`. Spending cannot hide duplicate awards. Counts start at zero even for declared old-save cases.
- `max_states`: per-case exploration bound (default 1024, maximum 8192); bounded question depth and transition count also apply. Exhaustion is unverified, never a pass.

The review explores each modeled NPC interaction, all reached yes/no choices, victory/defeat outcomes, and retries; a failure carries a shortest discovered witness to its predecessor and offending choice. It checks unguarded costs and net losses on full-bag reward failure. Defeat is modeled as a return to the same quest state without awarding victory. It does not model actual save migration, native defeat return travel, finite inventory stacks, battle rewards, resource acquisition outside the config, original chained handlers, cross-config quest networks, clue quality, map reachability, or casts. Physical puzzle configs are refused by this NPC-only contract; use `solve.py` separately. Authored cases and rules are coverage inputs, not inferred from source. No static pass substitutes for native tests or author acceptance.

### Required recovery routes (Round 314)

A reachable completion goal alone does not demonstrate that a particular adverse branch is recoverable. Optional `progression_review.required_routes` declares up to eight named, case-specific ordered event sequences (one to eight steps), each ending at an existing named goal. For example:

```json
{"name":"full-bag-retry","case":"full-bag","goal":"complete","steps":[
  {"event":"victory","battle":"patrol"},
  {"event":"bag_full","reward":"ITEM_SMOKE_BOMB","count":3},
  {"event":"make_space"},
  {"event":"award","reward":"ITEM_SMOKE_BOMB","count":3}
]}
```

`defeat` and `victory` name a declared battle; `award` names the exact item or `coins` and count; `bag_full` names the exact blocked item and count; `make_space` has no other fields. Distinct interaction edges are required for each step, including state-preserving defeat/refusal/retry loops. Other modeled actions may intervene. The goal must hold after the ordered events, and a passing route includes its actual modeled action and event witness with matched-step numbers. Missing routes fail the normal review/check/plan/apply gate; bounded graph exploration exhaustion is unverified. These are existential modeled recovery paths, not assertions about every ordering of player inputs. `make_space` remains an assumption, and an `accepted-old-save` initial case remains an abstract flag fixture, not a loaded cartridge or migration result. Native tests must verify real defeat routing, inventory capacity/stacking, rewards, and save/continue. Existing contracts without `required_routes` retain their existing gate semantics.

### Connected NPC contract review (R418)

`python tools/ashfall_devkit/quest/quest_factory.py connected docs/round418-evidence/connected-plan.json . --json /tmp/connected.json` inventories the existing quest configuration/include pairs, joins selected local flags by their engine symbol, checks explicit outside assumptions and rejects internal seeds or numeric aliases. It explores the existing progression-review model with a shared wallet, items, flag state and cumulative reward limits. Reports include shortest witnesses, source hashes and a fail-closed state budget. Use `quest_connected` in a Forge Director check to bind the live plan and inputs. Physical travel, triggers beyond the declared NPC contracts, puzzle casts, battles, entry hooks, native saves and actual C semantic equivalence are outside this model; selected unsupported scopes are rejected. An abstract pass does not imply narrative or release acceptance.
