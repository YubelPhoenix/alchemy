<div align="center">

# GOLDEN SUN: ASHFALL

<img src="./ashfall_heart_lighting_refined.png" alt="Golden Sun: Ashfall promotional banner" width="100%" />

*The world you remember. A journey that no longer feels the same.*

**A darker reimagining of Golden Sun. An expanded Weyard. An entirely new world beneath it.**

[![Release status](https://img.shields.io/badge/status-in%20development-c58a43)](https://github.com/YubelPhoenix/alchemy/releases)
[![Platform](https://img.shields.io/badge/platform-Game%20Boy%20Advance-555555)](#installation)
[![Distribution](https://img.shields.io/badge/distribution-IPS%20patch-555555)](#download)

**[Releases](#download) · [Nereth](#nereth--the-world-beneath-weyard) · [Features](#features) · [Locations](#explore-new-locations) · [Installation](#installation) · [Credits](#credits)**

</div>

---

## Return to Weyard

The storm over Vale sets Isaac and his friends on a journey they were never prepared to undertake. The Elemental Stars are stolen, the lighthouses threaten to restore the power of Alchemy, and familiar places begin to feel increasingly uncertain.

As their journey unfolds, new encounters test the bonds between the Adepts. Strangers carry grievances the party cannot understand, and a breach known as the Umbral Rift offers glimpses of a world that should not exist.

Ashfall preserves the foundations of the original adventure while exploring the consequences of its events through a darker, more personal narrative. The familiar world of Golden Sun remains at its heart.

## Nereth — The World Beneath Weyard

**Beyond the familiar lands of Golden Sun lies an entirely new world.**

Deep beneath Weyard stretches the Sunless Sea, a vast subterranean realm of isolated civilizations, ancient ruins and forgotten kingdoms. Nereth is a major expansion of Ashfall, with its own geography, cultures, conflicts and maritime exploration.

| Region | Landscape |
| --- | --- |
| The Hollow Lands | Remote western shores |
| Varethia | Verdant kingdoms and ancient citadels |
| Zealandia | A partially submerged continent |
| The Drowned Reach | Fragmented northern lands |
| Namaris | A vast eastern realm of fractured terrain |
| The Obsidian Expanse | Volcanic lands bordering the deeper abyss |

Nereth introduces exclusive ship-based exploration. Sail between continents, discover new settlements and dungeons, and uncover the secrets of a world hidden beneath the original adventure.

*Nereth is in active development; its full campaign and gameplay are not yet release-certified.*

## A new cast. A familiar world changed.

Heart, Aja, Ash Jenna, Kegare, Sarah and the mysterious figure known only as ??? enter a story that extends beyond the original struggle for the Elemental Stars. Their encounters bring new rivalries, unsettling revelations and battles to Isaac's journey.

Discover their intentions through the adventure itself.

## Features

- **A reimagined campaign:** rewritten dialogue, expanded character interactions and new story events woven into the original adventure.
- **New encounters:** optional superbosses with distinct attack patterns, custom battle artwork and animations.
- **A wider Weyard:** new settlements and dungeons expand the adventure, with ship travel exclusive to Nereth.
- **Original characters:** new rivals, allies and adversaries with their own motives and connections to the Adepts.
- **The Umbral Rift:** an unsettling additional area built around familiar places made unfamiliar.
- **Expanded combat:** custom combat abilities, battle mechanics and tactical challenges, while retaining the original game's field Psynergy.
- **Custom presentation:** new sprites, portraits and other visual additions alongside the original game's art style.

## Explore new locations

New settlements and dungeons extend the adventure beyond the original game's routes.

| Alderwatch | Sepulcher of Kings |
| :---: | :---: |
| <img src="docs/round492-evidence/native/alderwatch-doors-roundtrip/hall-back.png" alt="Alderwatch village square" width="360" /> | <img src="docs/round596-evidence/candidate/Sepulcher-gate/inside.png" alt="Entrance to the Sepulcher of Kings" width="360" /> |

*Authentic in-game development captures. Locations may receive further refinements before release.*

## Download

> [!IMPORTANT]
> Ashfall is actively in development and gameplay testing. Its first public release has not yet been published.

### [Official releases page →](https://github.com/YubelPhoenix/alchemy/releases)

Published versions will be available here as IPS patch packages with release notes. See the [release notes and readiness checklist](docs/ashfall-release-readiness.md) for the planned first release. Temporary development artifacts may be available through [GitHub Actions](https://github.com/YubelPhoenix/alchemy/actions). They are not a substitute for a tested public release and may expire.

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

Ashfall is in active development. Current work focuses on expanding the adventure, narrative continuity, gameplay testing and stability. A successful automated build does not guarantee that every gameplay sequence has been tested.

Technical development progress and outstanding requirements are recorded in [STATUS.md](STATUS.md).

For technical information, see the [build instructions](INSTALL.md), the [official Ashfall workflow](.github/workflows/build-ashfall.yml), and the original [Alchemy documentation](https://alchemy.pascalpixel.com).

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
