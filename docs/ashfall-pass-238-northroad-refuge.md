# Pass 238 — Northroad refuge: native rest service

Baseline 422bf8e8960ccee68e4cce4460f2fb45dc96cd21. All four existing Northroad maps, actors, art, exits and original messages are unchanged. The refuge's hearthkeeper offers the native inn menu after her original welcome. Mind Read retains its original message. A hand-authored service table overrides only the refuge, keeping the generated dispatch for other maps. No new persistent flags, items, dialogue IDs or map edits.

Provisional balance: 8 coins flat per party, distinct service ID 13. Alderwatch's 10-coin flat rate and vanilla inn prices remain unchanged. Native sleep charges only after Yes with sufficient coins, restores living members' HP and PP, and does not revive downed members. Reuses the existing custom inn portrait fallback before and after sleep.

Verification: static source inspection, explicit imports. Native compilation and emulator acceptance outstanding. Test ordinary entrance, talk and Mind Read, decline, insufficient coins, exactly 8 coins, successful rest with injured living members and downed members, repeated paid rests, native fade/music and return to player control. Confirm service accessibility, exit, and no effect on other Northroad interiors, Alderwatch or vanilla inns. Confirm overlay capacity and imports in CI.

Pass 237 CI was in progress when prepared. Stage on dev/pass-238 to avoid cancelling its per-branch workflow. Continuation checkpoint is dev/pass-238, pending reconciliation with dev/pass-214. Main untouched.
