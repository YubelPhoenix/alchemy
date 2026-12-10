<div align="center">

# GOLDEN SUN: ASHFALL

<img src="./ashfall_heart_lighting_refined.png" alt="Golden Sun: Ashfall — the Wraith, the mysterious cloaked figure and Heart beneath an eclipse" width="100%" />

*The world you remember. A journey that no longer feels the same.*

**A darker, story-driven reimagining of Golden Sun for the Game Boy Advance.**

[![Release status](https://img.shields.io/badge/status-active%20development-c58a43)](https://github.com/YubelPhoenix/alchemy/releases)
[![Platform](https://img.shields.io/badge/platform-Game%20Boy%20Advance-555555)](#installation)
[![Distribution](https://img.shields.io/badge/distribution-IPS%20patch-555555)](#download)

**[About](#return-to-weyard) · [Features](#features-in-development) · [Characters](#new-faces-of-weyard) · [FAQ](docs/public/faq.md) · [Download](#download) · [Installation](#installation) · [Development](#development-status) · [Credits](#credits)**

</div>

---

## Return to Weyard

The storm over Vale sets Isaac and his friends on a journey they were never prepared to undertake. The Elemental Stars are stolen, the lighthouses threaten to restore the power of Alchemy, and familiar places begin to feel increasingly uncertain.

As their journey unfolds, new encounters test the bonds between the Adepts. Strangers carry grievances the party cannot understand, and a breach known as the Umbral Rift offers glimpses of a world that should not exist.

Ashfall preserves the foundations of the original adventure while exploring the consequences of its events through a darker, more personal narrative. The familiar world of Golden Sun remains at its heart.

## Features in development

- **A reimagined campaign:** rewritten dialogue, expanded character interactions and new story events woven into the original adventure.
- **New encounters:** optional superbosses with distinct attack patterns, custom battle artwork and animations.
- **Expanded Weyard:** additional settlements, dungeons, optional quests and maritime exploration are being developed.
- **The Umbral Rift:** an unsettling additional area built around familiar places made unfamiliar.
- **Expanded combat:** new abilities, battle mechanics and tactical challenges.
- **Custom presentation:** new sprites, portraits and other visual additions alongside the original game's art style, with environmental lighting and a day/night cycle in development.

These describe the project's scope, not a feature-complete public build. Some features remain experimental or are undergoing integration and gameplay testing.

## New faces of Weyard

Not everyone Isaac encounters belongs to the story you remember.

<table>
<tr>
<td width="50%" align="center"><img src="docs/public/art/aja-idle.png" width="96" alt="Aja development sprite" /><br/><strong>Aja</strong><br/>A composed, calculating stranger whose ambitions extend beyond the party's immediate struggle.</td>
<td width="50%" align="center"><img src="assets/ash_jenna/v2/idle1.png" width="96" alt="Ash Jenna development sprite" /><br/><strong>Ash Jenna</strong><br/>A disturbing reflection of a familiar face, whose presence calls the party's sense of certainty into question.</td>
</tr>
<tr>
<td width="50%" align="center"><img src="assets/kegare/idle1.png" width="96" alt="Kegare development sprite" /><br/><strong>Kegare</strong><br/>An unsettling adversary with a particular interest in Mia.</td>
<td width="50%" align="center"><img src="assets/sarah/idle_new.png" width="96" alt="Sarah development sprite" /><br/><strong>Sarah</strong><br/>An independent investigator following a trail of her own.</td>
</tr>
<tr>
<td width="50%" align="center"><img src="assets/heart/v3/idle1.png" width="96" alt="??? Heart development sprite" /><br/><strong>??? Heart</strong><br/>A disfigured warrior with an unexplained hatred of Isaac.</td>
<td width="50%" align="center"><img src="assets/mystery/idle0.png" width="96" alt="??? development sprite" /><br/><strong>???</strong><br/>A concealed figure whose purpose and identity remain unknown.</td>
</tr>
</table>

*Development sprite artwork from the existing project. These are not battle screenshots, and the designs may be refined before release. Character origins and story outcomes are intentionally withheld.*

## Download

> [!IMPORTANT]
> Ashfall is in active development. No first public release has been published yet.

[Official releases page](https://github.com/YubelPhoenix/alchemy/releases)

Public downloads are intended to be IPS patch packages, accompanied by installation instructions, checksums and release notes. Temporary [GitHub Actions artifacts](https://github.com/YubelPhoenix/alchemy/actions) are development builds, may expire and are not a substitute for a tested release.

## Gameplay screenshots

A spoiler-free gallery of authentic mGBA captures is being prepared to show exploration, new locations and combat. The banner is promotional artwork; the character sprites above are development art, not gameplay screenshots.

See the [development roadmap](docs/public/roadmap.md) for the scope of the upcoming previews.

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

For players and visitors:

- [Development roadmap](docs/public/roadmap.md) — priorities and milestones, without release-date promises.
- [Frequently asked questions](docs/public/faq.md) — scope, compatibility, downloads and feedback.
- [Report a bug or share feedback](https://github.com/YubelPhoenix/alchemy/issues/new/choose) — use the relevant template and identify the build.

For contributors and technical readers:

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
