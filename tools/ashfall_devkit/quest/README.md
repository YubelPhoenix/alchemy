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
