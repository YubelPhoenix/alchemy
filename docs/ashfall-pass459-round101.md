# Round 101 — Lunpa Cell Key recovery

Base `c4e3c4ba61`. The original key is rare, not indispensable. The native full-bag prompt permits declining the new item, but the original pickup consumed the collection flag and hid the actor unconditionally. Only set the flag and hide the key after checking actual inventory possession. On upper-floor entry, a held key hides the pickup; a stale collected flag with no key before Dodonpa's judgment is cleared so the actor is available again. Preserve the prior post-judgment hidden state. Original acquisition animation, full-bag prompt, doors, guard fights, Hammet rescue, Donpa/Tonic, map and dialogue unchanged.

Three exact-source host tests pass (decline/accept, eight reentry combinations, original rescue and tables). Four final native headless mGBA diagnostic cases, 71 steps: normal acquisition and native Save/Continue, stale collected-flag recovery/acquisition, full-inventory decline through actual Yes selection, full-inventory exchange of a carried item for exactly one key. Initial wrong-height approach failed; retained. These are separate diagnostic runs, not a continuous decline-to-retry or complete natural rescue. Post-judgment preservation is host-only. A pre-existing source comment identifies a potential third ground-floor door index mismatch; actual reachability has not been established. No main merge.

ROM 75c68dc372073248fa02bb9e105754084a2c01aaca8dfeca90365b2a8a26ef0d
ELF 3b0874a50d90a1069a2513edc33eea62af2dc90859fd1b565da040e0facfc6aa
