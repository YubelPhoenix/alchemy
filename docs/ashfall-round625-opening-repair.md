# R625 — urgent Another Vale remediation (candidate, not accepted)

Base R624 414709bbf5; Claude's R622 patch imported in 02a9fde49b. All 13 shots preserved. Author requested unscripted combat and urgent visual repair; Varethia paused.

Reviewed supplied 131.2-second native MP4 (no audio, shortened combat/walking). Visible defects: detached houses and hard horizon 15–21s, flat pond overlay 42–49s, disappearing Wise One 72–78s, dithered rain ascent 105–114s, pale title and abrupt green door 117–129s.

Production combat: no round-based damage or forced Meteor/command bypass. Native damage formula redirects positive damage into shell integrity; clamped above zero to avoid bodily injury. Non-damage enemy-target effects blocked. Native passive observer and round-based environmental damage retained. Final break uses existing shell fragmentation and departure; music ends at break. The obsolete unlinked R564 prototype and its forced-summon unit tests are retired, retained in Git history. Normal encounter hook is formation/target scoped; broader runtime regression still required.

Film: shared ground/object depth fog, lower horizon, matched sky gradient (native 4bpp tile edits using existing palette, 24-pixel sky, bottom blended toward backdrop), darker and flowing pond, eye closure and actual upward motion. Native final screenshots still show an imperfect haze edge, visible cloud dithering and discontinuous field/title/door palette. Not an artistic acceptance.

English ROM rebuilt; 36 focused host tests passed. Two ordinary controller-input fresh New Game replays (first intermediate film build and final film build) reached scene 8 entrance 20, without Meteor. Final shell trace 1200→552→417→284→152→1; five physical Attack selections including native Vengeance procs. Final trace records Jenna HP correctly and break bit set. Walking timeout route only; no seeded party or damage. Evidence: docs/round625-evidence/full-opening.json and host.log. User recording and large intermediate frame captures not added to source.

Open: native manual damaging Psynergy and summon, extended defend/HP-zero, field skip and save/RNG isolation, ordinary encounter regression, natural balance, collision along scripted pond route, full native performance and audio. Further art repairs and author review required. No main merge.
