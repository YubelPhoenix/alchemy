<div align="center">

# GOLDEN SUN: ASHFALL

<img src="./ashfall_heart_lighting_refined.png" alt="Golden Sun: Ashfall promotional banner" width="100%" />

*The world you remember. A journey that no longer feels the same.*

**A darker reimagining of Golden Sun for the Game Boy Advance, with an expanded Weyard and a new world beyond it.**

[![Release status](https://img.shields.io/badge/status-in%20development-c58a43)](https://github.com/YubelPhoenix/alchemy/releases)
[![Platform](https://img.shields.io/badge/platform-Game%20Boy%20Advance-555555)](#installation)
[![Distribution](https://img.shields.io/badge/distribution-IPS%20patch-555555)](#download)

**[Story](#return-to-weyard) · [Characters](#a-new-cast) · [Nereth](#nereth--a-world-without-sunlight) · [Features](#features) · [Gallery](#gameplay-gallery) · [Download](#download) · [Credits](#credits)**

</div>

---

## Return to Weyard

The storm over Vale sets Isaac and his friends on a journey they were never prepared to undertake. The Elemental Stars are stolen, the lighthouses threaten to restore the power of Alchemy, and familiar places begin to feel increasingly uncertain.

Ashfall retains the foundations of the original adventure while giving Isaac, Garet, Ivan and Mia a more personal story. Their relationships, choices and encounters evolve as they travel. New settlements have their own troubles, rivalries and consequences; strange encounters leave questions that follow the party far beyond their first meeting.

The Umbral Rift offers glimpses of places that should not exist. The answers reach beyond Weyard itself.

## A new cast

New adversaries, rivals and troubled strangers intersect with the original campaign and the world of Nereth. Their identities and motives unfold through encounters rather than being revealed here.

| Character | Introduction |
| --- | --- |
| **Aja** | A calculating opponent who sees opportunity in a world she does not yet control. |
| **Ash Jenna** | A familiar face with a very different outlook on the world and the people around her. |
| **Heart** | A dangerous, recurring adversary whose interest in Isaac is deeply personal. |
| **Kegare** | An unsettling stranger whose appearances challenge what the party thinks it knows. |
| **Sarah** | A knight following fragments of information in search of someone she has lost. |
| **???** | A mysterious figure whose knowledge and intentions are not easily understood. |

Other recurring figures include a cloaked woman in the permanently dark village of Nythera and the Vengeful Wraith. Nereth introduces its own cast, including Veyra, the crown's sword.

## Nereth — A world without sunlight

Beyond Weyard is **Nereth**, a separate world shrouded in perpetual night. A pale moon hangs motionless over the Sunless Sea, where isolated civilizations struggle to survive.

Nereth is woven into Ashfall's late-game story. Its six lands have different communities, conflicts and dungeons, with ship-based exploration across the Sunless Sea and encounters aboard the ship itself. The new maritime system is exclusive to Nereth; the original surface-world travel remains separate.

| Land | Landscape and exploration |
| --- | --- |
| **Varethia** | Ports, divided kingdoms, ancient citadels and the tombs of kings. |
| **The Hollow Lands** | Remote shores, salt towns and paths into the deep interior. |
| **Zealandia** | A partially submerged land of harbours, markets and waterworks. |
| **The Drowned Reach** | Fragmented northern shores, terraced settlements and flooded streets. |
| **Namaris** | A vast eastern land of fractured terrain and the promise of warmth. |
| **The Obsidian Expanse** | Volcanic terrain at the edge of the deeper abyss. |

Development has progressed through Varethia, the Hollow Lands and Zealandia, with substantial work underway in the Drowned Reach. The remaining regions and the complete Nereth campaign are still in development and testing.

## Features

- **An expanded campaign:** rewritten dialogue, original cinematic sequences, recurring character encounters and new story events woven into the familiar adventure.
- **New settlements and dungeons:** explore original locations such as Alderwatch, Nythera, the Buried Observatory and the Umbral Rift, with new inhabitants, mysteries and Psynergy puzzles.
- **Maritime exploration:** travel through Nereth aboard a ship, discover ports and islands, and face enemies at sea.
- **Distinctive battles:** new enemies, enemy-specific moves, optional superbosses, custom animations and battle backgrounds, with selected encounters tuned to party progression.
- **Expanded progression:** revised class ladders and an expanded Djinn system designed for up to nine Djinn per element. Eight new Djinn are defined in the game; their placements and full progression remain under development.
- **Original music:** new themes for Nereth's overworld, settlements and battles, alongside custom character themes composed for the game's native instrument set.
- **Atmosphere:** time-of-day changes in Weyard, enhanced lighting, custom field presentation and environmental storytelling.
- **Familiar field Psynergy:** puzzles are designed around the original Broken Seal's field abilities.

## Gameplay gallery

| Alderwatch | Sepulcher of Kings |
| :---: | :---: |
| <img src="docs/round492-evidence/native/alderwatch-doors-roundtrip/hall-back.png" alt="Alderwatch village" width="360" /> | <img src="docs/round596-evidence/candidate/Sepulcher-gate/inside.png" alt="Entrance to the Sepulcher of Kings" width="360" /> |

<div align="center">

**Battle atmosphere — dusk and night**

<img src="docs/round509-evidence/native-screenshots.png" alt="In-game battle and lighting development captures" width="720" />

</div>

*Authentic captures from earlier development builds, not a preview of the latest release candidate. Locations, lighting and balance continue to be refined.*

## Download

> [!IMPORTANT]
> Ashfall is actively in development and gameplay testing. No public demo or first release has been published. A release will be considered after the necessary audits, fixes and full playthrough testing.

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

Ashfall is in active development. Recent work includes the Last Quays and Lower Quays, where a settlement can be seen flooded and dry; location and dialogue audits; and combat balance improvements for recurring adversaries.

The [official build workflow](.github/workflows/build-ashfall.yml) verifies that the project builds. A successful automated build does not establish that an uninterrupted playthrough, every optional encounter or all visual and collision checks have passed.

- [Development builds and workflow results](https://github.com/YubelPhoenix/alchemy/actions)
- [Technical status](STATUS.md)
- [Known problems and audit findings](docs/known-problems.md)
- [First-release readiness checklist](docs/ashfall-release-readiness.md)
- [Build instructions](INSTALL.md)

Development documents may contain story spoilers. The original [Alchemy documentation](https://alchemy.pascalpixel.com) describes the upstream technical foundation.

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
