# Pass 239 — Survey Cavern: deliberate guardian challenge

Baseline 475904dae9376e9977871829320ad3037fba1ec9. Pass 237 CI 47171960171 and Pass 238 CI 47172873251 both completed successfully. The native Rift Golem interaction now shows an Isaac warning and an explicit Yes/No choice before attempting to queue the existing scripted encounter. No declines set pending flags or request battle. A rejected native request displays a retry message. Existing transaction guards, victory entrance, pending/beaten flags, native chest and inventory-full behavior remain unchanged. No battle statistics, formations, reward or approved art were changed. New materialized PO IDs 11911–11914, max visible line width 22, at most three rows per page; all previous IDs remain fixed. Choice uses the native Fuchin Temple pattern with an explicit end_now message and the existing Yes/No actor animation import.

## Excavation topology check

Independent four-neighbor source grid flood fill, using only wall behavior ff as blocked, started at the southern arrival (13,33). The closed barrier yields 222 reachable cells; the staged open-state copies yield 335. Release (7,23) and winch (21,18) are in the southern component: true, true. North exit (24,3) unreachable closed and reachable open. The existing record sign cell (16,9) is unreachable closed and reachable open. This is a coarse topology test, not terrain-height, actor-contact, camera, examination or emulator evidence. No map changes are necessary for this finding.

## Acceptance still outstanding

Natural travel from Kalay Tunnel through all five maps, examine release/winch in both orders, save/reload open barrier, inspect existing survey record, enter sanctuary, decline challenge and leave/reenter, accept and test defeat/retry, victory and chest persistence (including full inventory). The native Battle_Run victory result is defeated-enemy count, so preserve the existing single-golem result predicate of 1. No gameplay acceptance or screenshot produced here. Pass 239 continues on dev/pass-238; main and dev/pass-214 untouched.
