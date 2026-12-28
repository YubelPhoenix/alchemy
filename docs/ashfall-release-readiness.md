# Golden Sun: Ashfall — first release

> [!IMPORTANT]
> The first release candidate, `v0.9.0-rc.1`, is in preparation. The project is under audit. The campaign has no public patch yet. [The Crucible](https://github.com/YubelPhoenix/alchemy/releases/tag/boss-arena-1), where the bosses can be fought, is a separate download.

[Release notes](#release-notes) · [Installation](#installation) · [Testing checklist](#test-and-packaging-checklist) · [Candidate record](#candidate-record)

## Release notes

A black tower rises near Vale. Strangers recognize Isaac for things he has never done. Beyond the Umbral Rift, another Vale burns.

Golden Sun: Ashfall reimagines the original Game Boy Advance adventure. Isaac, Garet, Ivan and Mia pursue the stolen Elemental Stars through an expanded Weyard and beyond, to a world where the moon never moves.

### What to expect

- Meet recurring rivals whose motives emerge over several encounters.
- Explore new settlements and dungeons, from Nythera to the Buried Observatory.
- Sail the Sunless Sea in Nereth, visit isolated ports and fight on deck.
- Use familiar Psynergy in new ways. In the Salt-Vein Catacombs, Douse can dissolve the salt holding up the roof.
- Take on optional superbosses and explore the Umbral Rift.

These highlights describe the project in development. The final feature list and known issues will reflect the build tested for release.

## Installation

When the patch is available, download it from [GitHub Releases](https://github.com/YubelPhoenix/alchemy/releases). The patch package should include `Golden-Sun-Ashfall.ips` and the build record `ashfall-build.txt`. No ROM is included.

1. Back up your saves and make a working copy of your clean English **Golden Sun** cartridge dump. The Lost Age is incompatible.
2. Compare the clean ROM’s SHA-1 with the value below. If it differs, stop before patching.
3. Compare the IPS file’s SHA-256 with the published release checksum. Check the extracted patch itself.
4. Apply the IPS once to the working copy using an IPS patcher. Keep the original ROM unchanged.
5. Start a new game. Compatibility with original saves and earlier development builds remains unverified.

**Clean ROM SHA-1** ([source](../rom.sha1))

```text
5c4695205413df7db52b9a184815a07783999971
```

### Reporting problems

Use the [bug report checklist](../README.md#report-a-problem) to record what happened. The build record in the patch package identifies the version you tested.

### Credits

Ashfall is an unofficial, non-commercial fan project by YubelPhoenix, built on [Alchemy](https://github.com/PascalPixel/alchemy) by Pascal Pixel and contributors. Camelot developed the original Golden Sun and Nintendo published it. See the [project credits](../README.md#credits).

---

## Test and packaging checklist

- [ ] Confirm every advertised feature against the selected candidate and list any unavailable content.
- [ ] Verify Nereth ship travel, disembarking, deck encounters, saving and returning to Weyard.
- [ ] Identify the exact candidate source commit and successful workflow run. Record both here or in the draft release.
- [ ] Download and preserve the corresponding versioned patch artifact before it expires. The package includes `Golden-Sun-Ashfall.ips` and `ashfall-build.txt`.
- [ ] Verify the clean English Golden Sun base ROM against SHA-1 `5c4695205413df7db52b9a184815a07783999971` (see [rom.sha1](../rom.sha1)).
- [ ] Apply the patch to a copy of that ROM, verify it launches, and start a fresh save.
- [ ] Play the main campaign from Vale through the original ending; verify choices, dialogue, portraits, event sequencing, travel and save/load.
- [ ] Test optional encounters independently, including losses, retries and revisits where supported; do not assume an enforced boss defeat order.
- [ ] Test Umbral Rift entrances, exits, optional paths, collision, battle triggers and return travel.
- [ ] Test custom Psynergy, battle effects, resource costs and animations; record reproducible problems.
- [ ] Resolve release-blocking bugs and retest the exact patched build; don't mark untested paths as passed.
- [ ] Capture genuine, spoiler-free gameplay: exploration, dialogue, battles and custom mechanics. Do not use simulated gameplay images.
- [ ] Record any known limitations and supported save compatibility in the release notes.
- [ ] Review upstream permissions, third-party artwork/music credits, and distribution rights; patch-only distribution does not by itself establish permission.
- [ ] Package the tested IPS, source/build record, installation instructions and SHA-256 checksum of the distributed patch. Do not include a complete ROM.
- [ ] Pin the release tag to the tested source commit, not an untested newer branch head.
- [ ] Review the draft and its attachments, then publish only with the author's approval.

## Candidate record

| Field | Value |
| --- | --- |
| Version | Planned v0.9.0-rc.1 |
| Source commit | Pending selection |
| Workflow run | Pending selection |
| IPS SHA-256 | Pending calculation |
| Emulator / hardware | Pending testing |
| Save compatibility | Not yet established |
| Gameplay acceptance | Pending |
| Distribution review | Pending |

The [official build workflow](../.github/workflows/build-ashfall.yml) creates a versioned IPS artifact; an automated build is not a complete gameplay test. The [release page](https://github.com/YubelPhoenix/alchemy/releases) is the intended location for public downloads after approval.

Do not trigger or modify builds solely for documentation changes.
