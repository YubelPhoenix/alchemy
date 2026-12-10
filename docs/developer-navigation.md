# Ashfall developer navigation

This is a navigation guide, not a new collaboration agreement or a new source of acceptance status. Use the actual latest verified shared checkout, including any newer verified recovery bundles. Links to the remote integration branch are entry points, not proof it is the newest local source.

## Before editing

1. Confirm the shared base commit, clean worktree, latest handoff, assignment owner and the relevant outstanding acceptance requirements.
2. Read the [development policy](https://github.com/YubelPhoenix/alchemy/blob/dev/integration/docs/ashfall-development-policy.md), [canon](https://github.com/YubelPhoenix/alchemy/blob/dev/integration/docs/ashfall-current-canon.md), [tracker policy](https://github.com/YubelPhoenix/alchemy/blob/dev/integration/docs/ashfall-tracker-policy.md) and [master tracker](https://github.com/YubelPhoenix/alchemy/blob/dev/integration/docs/ashfall-master-tracker.json). Later author-approved ownership corrections take precedence over older responsibility lists.
3. Review the existing feature and applicable factory before writing new tools. Do not copy demonstration patches into the production tree.
4. Work in a dedicated branch or isolated worktree. No main merges without separate author authorization.

## Choose the existing tool

Paths below refer to the shared development checkout, not necessarily main. Read the corresponding README and check the actual checkout's CLI help before use.

| Task | Existing entry point | Review / verification |
| --- | --- | --- |
| New native maps and prefabs | [Map Factory](https://github.com/YubelPhoenix/alchemy/blob/dev/integration/tools/ashfall_devkit/map_factory/README.md): `mapfab.py` | Preview, static checks, reachability, actual native play |
| Settlement design | [Townforge](https://github.com/YubelPhoenix/alchemy/blob/dev/integration/tools/ashfall_devkit/map_factory/townforge.py) | Exterior/interior composition, entrances, native collision, NPC population |
| Dungeon design | [Dunforge](https://github.com/YubelPhoenix/alchemy/blob/dev/integration/tools/ashfall_devkit/map_factory/dunforge.py) | Complete route, floors, puzzle states, meaningful reward and native return |
| Integrated maps/scenes/quests | [Map integration](https://github.com/YubelPhoenix/alchemy/blob/dev/integration/tools/ashfall_devkit/map_factory/integrate.py) | Plan before apply; review allocation and all touched paths |
| NPC and quest sequences | [Quest Factory](https://github.com/YubelPhoenix/alchemy/blob/dev/integration/tools/ashfall_devkit/quest/README.md) | Check, plan, apply in isolated worktree, generate tests; review owner and resource claims |
| Scene scaffolding | [Scene generator](https://github.com/YubelPhoenix/alchemy/tree/dev/integration/tools/ashfall_devkit/scene) | Review actors, dialogue, transitions and control return |
| World geometry and coast candidates | [Worldforge](https://github.com/YubelPhoenix/alchemy/blob/dev/integration/tools/ashfall_devkit/worldforge/README.md) | Claude-owned terrain work; respect protected geography, review candidate and native traversal |
| Collision and native route checks | [Collision tools](https://github.com/YubelPhoenix/alchemy/tree/dev/integration/tools/qa/collision) | Visual inspection plus native traversal; static checks alone do not establish acceptance |
| Native gameplay and battles | [Scenario runner](https://github.com/YubelPhoenix/alchemy/blob/dev/integration/tools/ashfall_devkit/runner/README.md), `field_battle.py`, `campaign_chain.py` | Exact build and scenario identity; distinguish diagnostic fixtures from natural progress |
| Narrative consistency | [Narrative QA](https://github.com/YubelPhoenix/alchemy/tree/dev/integration/tools/qa/narrative), [story guards](https://github.com/YubelPhoenix/alchemy/tree/dev/integration/tools/dark_story) | Preserve canon, protected dialogue, speaker knowledge, dialogue fit |
| Resource budgets and shared integration | [QA tools](https://github.com/YubelPhoenix/alchemy/tree/dev/integration/tools/qa): `alloc_manifest.py`, `flag_usage_report.py`, `integration_check.py`, `resource_budget.py` | Resolve collisions with other owners before integration |
| Project completion and regression history | [Master tracker](https://github.com/YubelPhoenix/alchemy/blob/dev/integration/tools/qa/master_tracker.py), [location manifests](https://github.com/YubelPhoenix/alchemy/blob/dev/integration/tools/qa/location_manifest.py) | Preserve assignments, failures and evidence; no invented acceptance |

## Common read-only checks

From the repository root in the verified development checkout:

```sh
git status --short
git rev-parse HEAD
python3 tools/qa/master_tracker.py
python3 tools/qa/location_manifest.py check --show-open
python3 tools/ashfall_devkit/quest/quest_factory.py --help
python3 tools/ashfall_devkit/map_factory/mapfab.py --help
```

These checks do not authorize a gameplay edit or prove playability. Tool capabilities and command flags evolve; verify against the active source. For example, the old development-kit overview describes Pass 245 generator limitations, while the Quest Factory's own README documents later Mind Read, conditional dialogue and battle support. Use the more specific current tool documentation and actual CLI, rather than relying on an old overview.

## Before handing off

Record the changed files, exact base and head, test commands and results, evidence type (static, diagnostic native or natural), unmet requirements, and owner-specific next action. Use native screenshots of the exact build for visual acceptance. Keep generated evidence and recovery bundles outside tracked gameplay source, according to the agreed storage policy. Do not change financial or workflow safeguards.

Documentation-only housekeeping never counts as substantive gameplay development and does not advance the tracker.
