<div align="center">

# GOLDEN SUN: ASHFALL

<img src="./ashfall_heart_lighting_refined.png" alt="Ashfall promotional artwork: three enigmatic figures beneath an eclipse" width="100%" />

*The world you remember. A journey that no longer feels the same.*

**A story-driven ROM hack of the original Golden Sun for Game Boy Advance.**

Return to Weyard through a rewritten story, new settlements and dungeons, original adversaries, and battles that challenge familiar strategies.

[![Release status](https://img.shields.io/badge/status-active%20development-c58a43)](https://github.com/YubelPhoenix/alchemy/releases)
[![Platform](https://img.shields.io/badge/platform-Game%20Boy%20Advance-555555)](#installation)
[![Distribution](https://img.shields.io/badge/distribution-IPS%20patch-555555)](#download)

**[The story](#return-to-weyard) · [Gameplay](#gameplay-preview) · [Features](#what-ashfall-is-building) · [Characters](#new-faces-of-weyard) · [Roadmap](docs/public/roadmap.md) · [Dev journal](docs/public/changelog.md) · [FAQ](docs/public/faq.md) · [Download](#download)**

</div>

---

## Return to Weyard

The theft of the Elemental Stars sends Isaac and his friends beyond Vale. As they travel across Weyard, they encounter settlements struggling to survive, strangers with their own ambitions, and adversaries whose motives they cannot yet understand. In the Umbral Rift, even the boundaries of their world become uncertain.

Ashfall revisits the first Golden Sun through a darker, more personal narrative, while preserving the original game's Psynergy, exploration and pixel-art identity. It is not a sequel or simply a difficulty hack.

> **In active development.** The first public patch has not been released. Follow the [roadmap](docs/public/roadmap.md) for milestones rather than a promised release date.

## Gameplay preview

<table>
<tr>
<td width="50%" align="center"><img src="docs/screenshots/blackmere-street.webp" width="360" alt="Isaac exploring Blackmere, a new settlement with stone paths and weathered buildings" /><br/><strong>Blackmere</strong><br/>An original settlement shaped by scarcity.</td>
<td width="50%" align="center"><img src="docs/screenshots/archive-exploration.png" width="360" alt="Isaac beside a luminous object in an optional dungeon archive" /><br/><strong>Beyond the familiar route</strong><br/>An additional dungeon interior.</td>
</tr>
</table>

*Authentic 240 × 160 mGBA captures from development builds. No filters or mockups; image encoding is lossless. The banner and character sprite previews are artwork rather than gameplay. [Capture details](docs/screenshots/README.md).*

[View the gameplay gallery and capture details](docs/screenshots/README.md)

## What Ashfall is building

| Story and characters | A world worth exploring |
| --- | --- |
| Rewritten dialogue, new encounters and original characters woven into the first game's adventure. | New settlements, dungeons and optional quests, with additional maritime exploration in development. |
| **Combat and progression** | **Atmosphere and presentation** |
| New abilities, equipment, optional superbosses and tactical encounters. | Native-style sprite art, environmental lighting, original additions to the soundtrack and a day/night system in development. |

The original journey remains the foundation; the new locations, encounters and systems are intended to give returning players reasons to explore beyond it. These features are at different stages of development, and some mechanics remain experimental.

## New faces of Weyard

Not everyone Isaac encounters belongs to the story you remember.

<table>
<tr>
<td width="50%" align="center"><img src="docs/public/art/aja-idle.png" width="96" alt="Aja development sprite" /><br/><strong>Aja</strong><br/>A calculating stranger with ambitions beyond the Adepts' immediate struggle.</td>
<td width="50%" align="center"><img src="assets/ash_jenna/v2/idle1.png" width="96" alt="Ash Jenna development sprite" /><br/><strong>Ash Jenna</strong><br/>A disturbing reflection of someone Isaac knows.</td>
</tr>
<tr>
<td width="50%" align="center"><img src="assets/kegare/idle1.png" width="96" alt="Kegare development sprite" /><br/><strong>Kegare</strong><br/>An unsettling adversary whose attention is fixed on Mia.</td>
<td width="50%" align="center"><img src="assets/sarah/idle_new.png" width="96" alt="Sarah development sprite" /><br/><strong>Sarah</strong><br/>An independent investigator following a trail of her own.</td>
</tr>
<tr>
<td width="50%" align="center"><img src="assets/heart/v3/idle1.png" width="96" alt="??? Heart development sprite" /><br/><strong>??? Heart</strong><br/>A disfigured warrior whose hatred of Isaac has no apparent explanation.</td>
<td width="50%" align="center"><img src="assets/mystery/idle0.png" width="96" alt="??? development sprite" /><br/><strong>???</strong><br/>A concealed figure whose purpose and identity remain unknown.</td>
</tr>
</table>

[Explore the character showcase](docs/public/characters.md)

*Development sprite artwork from the existing project. These are not battle screenshots, and the designs may be refined before release. Character origins and story outcomes are intentionally withheld.*

## Download

> [!IMPORTANT]
> Ashfall is in active development. No first public release has been published yet.

[Official releases page](https://github.com/YubelPhoenix/alchemy/releases)

Public downloads are intended to be IPS patch packages, accompanied by installation instructions, checksums and release notes. Temporary [GitHub Actions artifacts](https://github.com/YubelPhoenix/alchemy/actions) are development builds, may expire and are not a substitute for a tested release.

## Installation

Ashfall is intended for the original **English Golden Sun (The Broken Seal)** on Game Boy Advance, not Golden Sun: The Lost Age.

1. Obtain a clean, lawfully sourced dump of your original game cartridge.
2. Verify that its SHA-1 matches the supported base ROM below.
3. Download the IPS patch from the Releases page once a release is available.
4. Apply the patch to a copy of your clean ROM using an IPS-compatible patcher, such as Floating IPS.
5. Open the patched ROM in a compatible GBA emulator or on compatible hardware.

**Supported base ROM SHA-1**

```text
5c4695205413df7db52b9a184815a07783999971
```

Reference: [rom.sha1](rom.sha1).

Keep a backup of your original ROM and save files. A fresh save is recommended for final testing; compatibility across development builds is not guaranteed. The intended release download is a patch, not a complete playable ROM.

## Development status

Ashfall is under active development across story, exploration, combat and technical integration. The first public release remains subject to gameplay acceptance and distribution review. A successful build alone does not establish gameplay readiness.

**Follow Ashfall:** star the repository to support development. To receive a notification when a patch is published, open GitHub's Watch menu, choose Custom, and select Releases. Constructive feedback is welcome.

For players and visitors:

- [Development roadmap](docs/public/roadmap.md) — priorities and milestones, without release-date promises.
- [Development journal](docs/public/changelog.md) — spoiler-free progress updates.
- [Frequently asked questions](docs/public/faq.md) — scope, compatibility, downloads and feedback.
- [Report a bug or share feedback](https://github.com/YubelPhoenix/alchemy/issues/new/choose) — use the relevant template and identify the build.

For contributors and technical readers:

- [Contribution guidelines](CONTRIBUTING.md) — feedback, collaboration and verification.
- [Documentation index](docs/README.md) — start here for project records and development resources.
- [Build instructions](INSTALL.md) and [official build workflow](.github/workflows/build-ashfall.yml).
- [Release readiness checklist](docs/ashfall-release-readiness.md).
- [Shared development branch](https://github.com/YubelPhoenix/alchemy/tree/dev/integration) — ongoing integration; not a public release.
- [Upstream Alchemy documentation](https://alchemy.pascalpixel.com).

## Credits

**Golden Sun: Ashfall** — YubelPhoenix

**Technical foundation:** [The Alchemy Project](https://github.com/PascalPixel/alchemy), by Pascal Pixel and its contributors. Alchemy reconstructs the original Golden Sun games for video game preservation. Its documentation and upstream development remain separate from Ashfall.

With thanks to the contributors acknowledged by Alchemy:

- Tarpman and Karathan, for compiler and build research.
- Coaltergeist, for [camelot-gcc](https://github.com/Coaltergeist/camelot-gcc).
- [pret](https://github.com/pret), including the [agbcc](https://github.com/pret/agbcc) compiler project.
- [Simon Lindholm](https://github.com/simonlindholm/decomp-permuter), for decomp-permuter.
- [mGBA](https://mgba.io) and the [Golden Sun community](https://www.reddit.com/r/GoldenSun/).

Golden Sun, its original code, characters, artwork and music belong to their respective rights holders. The original game was developed by Camelot Software Planning and published by Nintendo.

Ashfall is an unofficial, non-commercial fan project. It is not affiliated with or endorsed by Nintendo, Camelot or the upstream Alchemy project. No ownership of the original game's intellectual property is claimed.

---

<div align="center">

[Releases](https://github.com/YubelPhoenix/alchemy/releases) · [Development builds](https://github.com/YubelPhoenix/alchemy/actions) · [Release readiness](docs/ashfall-release-readiness.md)

</div>
