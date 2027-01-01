# Weyard native runtime blocker — 1 January 2027

Candidate base: `67d800ab10eff25061b9554f8d44b091f9d80b5c` (claude/r664).

- The older Ashfall workspace contains a statically linked x86-64 mGBA headless host. Its executable starts and exits, but the retained symbols.elf builds belong to earlier source. No matching current ELF or complete current checkout was found.
- Tried `GIT_TERMINAL_PROMPT=0 timeout 8 git ls-remote https://github.com/YubelPhoenix/alchemy.git refs/heads/claude/r664`. Git exited 128: `SSL certificate problem: self-signed certificate in certificate chain`. Do not disable certificate verification.
- Exact individual current-source blobs are accessible through the GitHub connector; checked each against its Git SHA. This is not a complete build checkout. A candidate could be rendered and tested with the current source terrain/collision modules, but neither the current ROM build nor a loaded scene could be verified from this workspace.
- Re-run the six required source suites, the full scene approval commands, the official build, and the native scene watcher on the actual candidate. Prior builds are not evidence of the proposed changes.
- Handoff rule: no jobs 6–10 until native playback is available; no movement of main without the official successful candidate build.
- Attempted the real `python tools/qa/collision/approve.py NorthroadMoonlightVillage NorthroadMoonlightMeetingHouse`. It stopped at `FileNotFoundError: './games/tbs/src/field/scenes.s'` in worldscan.py because the checkout is incomplete. Isolated per-map scan evidence is not the full approval command.
