#!/usr/bin/env python3
"""Static story-continuity guard for Ashfall's optional encounter logic.

This catches regressions in character field sprites, important actor speakers,
one-time encounter flags, and explicit choice-message cursor resets. It cannot
substitute for playing every branch in the built ROM.
"""
from __future__ import annotations

import hashlib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STORY = ROOT / "tools" / "dark_story"
SCENES = ROOT / "games" / "tbs" / "src" / "scene"

checks = 0


def require(condition: bool, explanation: str) -> None:
    global checks
    if not condition:
        raise SystemExit(f"ASHFALL STORY CONTRACT FAILURE: {explanation}")
    checks += 1


def read(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def scene(name: str) -> str:
    return (SCENES / name).read_text(encoding="utf-8")


def function(source: str, name: str) -> str:
    """Get the function body, including nested if/else blocks, without a C parser."""
    match = re.search(
        r"\b(?:static\s+)?(?:void|s32|int|const\s+struct\s+(?:ActorTemplate|Trigger)\s*\*)\s*"
        + re.escape(name)
        + r"\s*\(\s*void\s*\)\s*\{",
        source,
    )
    require(match is not None, f"Missing expected scene function: {name}")
    start = match.end()
    depth = 1
    for index in range(start, len(source)):
        char = source[index]
        if char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                return source[start:index]
    raise SystemExit(f"ASHFALL STORY CONTRACT FAILURE: unclosed function {name}")


def template(source: str, name: str) -> str:
    match = re.search(
        r"\bstruct\s+ActorTemplate\s+" + re.escape(name)
        + r"\s*\[\s*\]\s*=\s*\{(.*?)\n\};",
        source,
        re.S,
    )
    require(match is not None, f"Missing template: {name}")
    return match.group(1)


def messages(filename: str) -> dict[str, str]:
    result = {}
    for line in (STORY / filename).read_text(encoding="utf-8").splitlines():
        if not re.match(r"^N\d+\t", line):
            continue
        parts = line.split("\t", 2)
        require(len(parts) == 3, f"Malformed message TSV: {filename} {line[:25]}")
        key, context, value = parts
        require(key not in result, f"Duplicate custom message in {filename}: {key}")
        require(bool(context), f"Missing context for {filename}: {key}")
        result[key] = value
    return result


def assert_speaker(body: str, message: str, actor: str) -> None:
    pattern = (
        r"Event_SetMessageId\(" + re.escape(message) + r"\);\s*"
        r"(?:GameFlag_Set\([^)]+\);\s*)?"
        r"Event_ShowMessage(?:ThenWait|AndWait)\("
        + re.escape(actor) + r"\s*,"
    )
    require(re.search(pattern, body) is not None, f"Speaker mismatch: {message} must be {actor}")


def check_visual_identity() -> None:
    """Ash Jenna uses the supplied sprite art in all five appearances."""
    for file, table in (
        ("lamakan_desert.c", "gLamakanDesertManticoreActorTemplates"),
        ("tolbi.c", "gTolbiActorTemplates"),
        ("suhalla_gate.c", "gSuhallaGateCheckpointActorTemplatesAfterAudience"),
        ("vale.c", "gVale_ActorTemplatesAfterKalay"),
        ("lalivero.c", "gLaliveroActorTemplatesAfterLighthouse"),
    ):
        require(re.search(r"\{\s*SPRITE_ASH_JENNA\s*,", template(scene(file), table)) is not None,
                f"{file}: Ash Jenna must use her supplied overworld sprite")
    lamakan = scene("lamakan_desert.c")
    require(re.search(r"ACTOR_LAMAKAN_ASH_JENNA\s*=\s*ACTOR_FIRST_PLACED\s*\+\s*2\b", lamakan) is not None,
            "Lamakan Ash Jenna must be third placed NPC (10), not party Jenna (5)")
    require("if (gSaveBlock.sceneId != (s32)&SceneId_LamakanDesertManticore)" in lamakan
            and "LamakanDesert_AshJennaWatches();" in lamakan,
            "Lamakan must keep Ash Jenna present and stage her before Manticore")
    ids = read("games/tbs/include/sprite_ids.h")
    sprites = read("games/tbs/src/graphics/sprite/sprites.tsv")
    layout = read("games/tbs/src/graphics/sprite/layout.tsv")
    workflow = read(".github/workflows/build-ashfall.yml")
    require("SPRITE_ASH_JENNA = 0x5e" in ids, "Ash Jenna sprite id is missing")
    require(re.search(r"^SPR_094\t32\t32\t", sprites, re.M) is not None,
            "SPR_094 must be a real field sprite")
    require("SPR_094" in layout.splitlines(), "SPR_094 must be packed into the ROM")
    require("python3 tools/dark_story/build_ash_jenna_overworld.py" in workflow,
            "CI must generate Ash Jenna's supplied overworld art")
    for n in range(1, 5):
        require((ROOT / f"assets/ash_jenna/overworld_{n}.png").exists(),
                f"Missing supplied Ash Jenna pose {n}")
    lalivero = scene("lalivero.c")
    require("SPRITE_KEGARE = 0x5f" in ids and "SPR_095" in layout.splitlines(),
            "Kegare must have independent field art")
    for name in ("gLaliveroActorTemplates", "gLaliveroActorTemplatesAfterLighthouse"):
        require("SPRITE_KEGARE" in template(lalivero, name),
                "Kegare must be available on both Lalivero visits")
    require("ACTOR_VAULT_KEGARE" not in scene("vault_revisit.c"),
            "Kegare must not spawn in Vault")


def check_ash_jenna_walk() -> None:
    """The moving figure must use the same six-step timing as Jenna, and
    visibly change above the boots in each of its four distinct views."""
    from PIL import Image
    sprite = ROOT / "games/tbs/src/graphics/sprite"
    native = (sprite / "spr_005.tsv").read_text().splitlines()[2]
    ash = (sprite / "spr_094.tsv").read_text().splitlines()
    sequence = lambda script, stride: [(int(f) // stride, int(t))
                                        for f, t in re.findall(r"frame (\d+) (\d+)", script)]
    require(sequence(ash[2], 8) == sequence(native, 5) and ash[2].endswith("loop"),
            "Ash Jenna's walking animation must match the regular six-step cadence")
    expected = [step * 4 + facing for step in range(11)
                for facing in (0, 1, 1, 1, 2, 3, 3, 3)]
    require(list(map(int, ash[-1].split()[1:])) == expected,
            "Ash Jenna's independent facing pointers must resolve all walk frames")
    with Image.open(sprite / "spr_094.png") as art:
        require(art.mode == "P" and art.size == (32, 44 * 32),
                "Ash Jenna's 8-bit sheet must retain all 44 frames")
        for facing in range(4):
            frames = [art.crop((0, (step*4+facing)*32, 32,
                                (step*4+facing+1)*32))
                      for step in (10, 5, 6, 7, 8, 9)]
            require(len({f.tobytes() for f in frames}) == 6,
                    "Ash Jenna must have six distinct walk poses in every view")
            require(all(any(f.crop((0, 30, 32, 32)).tobytes()) for f in frames),
                    "Ash Jenna's walk must keep a foot at ground level")
            upper = [f.crop((0, 0, 32, 25)).tobytes() for f in frames]
            require(sum(sum(a != b for a, b in zip(x, y)) >= 100
                        for x, y in zip(upper, upper[1:] + upper[:1])) >= 4,
                    "Ash Jenna's shoulders and body must move through the walk cycle")


def check_flags_and_quest_order() -> None:
    flags = read("games/tbs/include/flags.h")
    dark = re.findall(r"^\s*#define\s+(FLAG_DARK_\w+)\s+(0x[0-9a-fA-F]+)\b", flags, re.M)
    require(len(dark) >= 25, "Expected persistent Ashfall flags were removed")
    values = [int(v, 16) for _k, v in dark]
    require(len(set(values)) == len(values), "Two Ashfall flags share the same bit")
    # Vanilla Crossbone Isle uses contiguous base+offset ranges, not just
    # the named first flags. A custom event must never mark a guardian beaten,
    # sink a pillar, remove ivy, or inherit those states in the opposite direction.
    defs = {name: int(value, 0) for name, value in re.findall(
        r"^#define\s+(FLAG_\w+)\s+(0x[0-9a-fA-F]+|[0-9]+)\b", flags, re.M)}
    crossbone_ranges = {
        "FLAG_CROSSBONE_ISLE_FIRST_IVY_BLOWN_AWAY": (0x8c4, 4),
        "FLAG_CROSSBONE_ISLE_FIRST_EAST_DOOR_MONSTERS_DEFEATED": (0x8c8, 9),
        "FLAG_CROSSBONE_ISLE_DEADBEARD_DEFEATED": (0x8d1, 1),
        "FLAG_CROSSBONE_ISLE_FIRST_PASSAGE_OPENED": (0x8d2, 9),
    }
    reserved = set()
    for name, (base, count) in crossbone_ranges.items():
        require(defs.get(name) == base, f"Vanilla Crossbone flag moved: {name}")
        reserved.update(range(base, base + count))
    custom = {name: value for name, value in defs.items()
              if name.startswith("FLAG_DARK_") or name == "FLAG_CHEST_UMBRAL_RITUAL"}
    require(len(set(custom.values())) == len(custom), "Ashfall custom flags overlap")
    # Check every named flag, not only Ashfall-to-Ashfall aliases or Crossbone ranges.
    for name, value in custom.items():
        aliases = [other for other, bit in defs.items() if other != name and bit == value]
        require(not aliases, f"Ashfall flag {name} ({value:#x}) aliases {aliases}")
        require(0 <= value < 0x1000, f"Ashfall flag wraps outside save storage: {name}")
        require(value not in reserved, f"Ashfall flag aliases Crossbone Isle: {name} ({value:#x})")
    # Also protect the relocated range from named vanilla flags and from reuse.
    for name, value in defs.items():
        if 0xa00 <= value <= 0xa0c:
            require(name in custom, f"Non-Ashfall flag in reserved custom range: {name}")
    retired_bits = {0xa03, 0xa06, 0xa08, 0xa09}
    require(not {0x884, 0x885, 0x886, 0x88c, 0x8f7, 0x8fa}.intersection(defs.values()),
            "Retired Ashfall watcher, portrait or Rift visit bit reused")
    require(not retired_bits.intersection(defs.values()),
            "A retired Ashfall save bit was reused")
    require({v for v in custom.values() if 0xa00 <= v <= 0xa0c} ==
            set(range(0xa00, 0xa0d)) - retired_bits,
            "Crossbone repair must preserve its nine active relocated bits")
    retired_names = ("FLAG_DARK_WATCHER_", "WatcherAppears", "ACTOR_CORRIDOR_WATCHER",
                     "ACTOR_STATUE_WATCHER", "ACTOR_VAULT_WATCHER",
                     "FLAG_DARK_MINERS_FREED", "FLAG_DARK_MINER_STAYED",
                     "FLAG_DARK_ASH_JENNA_ACCEPTED", "FLAG_DARK_ASH_JENNA_REFUSED",
                     "AltinPeak_TalkToTrappedMiner", "MsgDarkPeakMiner",
                     "MsgDarkPeakMiaDig", "MsgDarkPeakGaretDig", "MsgDarkPeakMiaAlex",
                     "MsgDarkPeakIsaacDig", "MsgDarkPeakIvanHears", "MsgDarkEchoMiner",
                     "FLAG_DARK_MIA_SPEAKING", "MercuryLighthouseAerie_DarkMiaSays",
                     "WorldState_ApplyTintOnly", "MsgDarkMiaTolbi", "MsgDarkManticore",
                     "MsgDarkTolbiJennaAccepted", "MsgDarkTolbiJennaRefused",
                     "FLAG_DARK_RIFT_APPROACH_SEEN", "FLAG_DARK_RIFT_CROSSBONE_SEEN",
                     "UmbralRift_SeeCrossbone", "UMBRAL_CROSSBONE_STEP",
                     "MsgReservedAshfall")
    for root in (ROOT / "games/tbs/src", ROOT / "games/tbs/include"):
        for source in root.rglob("*"):
            if source.suffix in (".c", ".h", ".s", ".inc"):
                content = source.read_text(encoding="utf-8")
                for name in retired_names:
                    if name in content:
                        require(False, f"Retired story symbol {name} in {source.relative_to(ROOT)}")
    # Author-retired recurring watcher and early Alex appearances must not return.
    scene_dir = ROOT / "games/tbs/src/scene"
    for filename in ("sol_sanctum_elemental_star_room.c", "sol_sanctum_eruption.c",
                     "mercury_lighthouse_aerie.c"):
        require("SPRITE_ALEX" not in (scene_dir / filename).read_text(encoding="utf-8"),
                f"Retired early Alex sprite returned in {filename}")
    stars = (scene_dir / "sol_sanctum_elemental_star_room.c").read_text(encoding="utf-8")
    require("Actor_SetPosition(ACTOR_ALEX" not in stars and
            "SolSanctumElementalStarRoom_FelixTakesStars();" in stars,
            "Felix's Star handover or early Alex retirement regressed")
    storm = (scene_dir / "vale_stormy_night.c").read_text(encoding="utf-8")
    require("SPRITE_GAROH_HOODED_FIGURE" not in storm and
            "ACTOR_HOODED_FIGURE" not in storm and
            "SPRITE_TLA_GAROH_VILLAGER" not in storm,
            "Author-retired storm-night figure returned")
    require("Actor_SetPosition(ACTOR_ALEX, PIXELS(7644), PIXELS(3460));" in
            (scene_dir / "world_map.c").read_text(encoding="utf-8"),
            "Existing later Alex appearance was accidentally removed")
    slots = {f"N{n}" for n in (*range(115, 119), *range(140, 154), 158, 159,
                              *range(169, 175), 203)}
    # Ordinary enemies must use their original catalogue names, not the retired fever storyline.
    retired_enemy_overrides = {"00656", "00657", "00658", "00659", "00660",
                               "00661", "00662", "00663", "00665", "00666", "00667"}
    found = set()
    for file in STORY.glob("*.tsv"):
        for line in file.read_text(encoding="utf-8").splitlines():
            fields = line.split("\t")
            require(fields[0] not in retired_enemy_overrides,
                    f"Retired fever enemy override returned: {file.name}:{fields[0]}")
            if fields[0] in slots:
                key, context, value = fields
                require(file.name == "reserved_message_slots.tsv" and key not in found and
                        context == "MsgReservedAshfall" + key and
                        value == ("{end_now}" if key in ("N140", "N172") else "{end_wait}"),
                        f"Retired message slot was changed or reactivated: {key}")
                found.add(key)
    require(found == slots, "Retired message slots must not shift later message IDs")
    icons = read("games/tbs/src/graphics/ui/icons/icons.tsv").splitlines()
    require(icons[65] == "-" and icons[66:70] ==
            ["ICON_66", "ICON_67", "ICON_68", "ICON_69"],
            "Retired Mia portrait must stay empty without shifting live portraits")
    require(not (ROOT / "assets/mia/dark_mia_portrait.png").exists() and
            not (ROOT / "games/tbs/src/graphics/ui/icons/icon_65.png").exists(),
            "Retired alternate-Mia art returned")
    require(icons[70:72] == ["ICON_70", "ICON_71"] and
            read("games/tbs/src/graphics/ui/icons/icons_ja.tsv").splitlines()[72] == "ICON_71",
            "Kegare must have her own portrait without shifting existing icons")
    mia = (ROOT / "games/tbs/src/graphics/ui/icons/icon_03.png").read_bytes()
    require(hashlib.sha1(b"blob " + str(len(mia)).encode() + b"\0" + mia).hexdigest()
            == "a1dda57b2634ccb4e1b95099c0fca375108e8163",
            "Kegare's portrait must not change Mia's approved original art")
    kegare_icon = (ROOT / "games/tbs/src/graphics/ui/icons/icon_71.png").read_bytes()
    # R505 owner explicitly authorized black hair on Kegare's independent mug.
    # Mia's donor remains byte-identical; compare against the deterministic recolor.
    from PIL import Image
    import numpy as np
    from kegare_palette import portrait
    with Image.open(ROOT / "assets/kegare/mugshot_32.png") as source, Image.open(ROOT / "games/tbs/src/graphics/ui/icons/icon_71.png") as revised:
        expected = portrait(source)
        require(np.array_equal(np.array(revised), np.array(expected)) and revised.getpalette() == expected.getpalette(),
                "Kegare portrait differs from approved black-hair recolor")
    require((ROOT / "assets/kegare/mugshot_32.png").read_bytes() == mia,
            "Kegare's original Mia portrait donor changed")
    # Kegare has an independent actor ID; never fall back to the default male voice.
    speakers = read("games/tbs/src/overworld/fxdata.c")
    # Voice tables are now sentinel-terminated, not fixed at 134 rows.
    table = re.search(r"gSpeakerDefinitions\[\]\s*=\s*\{(.*?)\n\};", speakers, re.S)
    require(table is not None, "Missing sentinel-terminated speaker table")
    rows = re.findall(r"\{([^{}]+)\}", re.sub(r"//[^\n]*", "", table.group(1)))
    ids = [row.split(",", 1)[0].strip().lower() for row in rows]
    require(bool(ids) and ids[-1] == "0xffff" and ids.count("0xffff") == 1,
            "Speaker fallback must occur once, at the end of the table")
    require(len(ids) == len(set(ids)), "Speaker table contains duplicate source IDs")
    for sprite in (3, 5, 95):
        require(any(re.fullmatch(rf"\s*{sprite},\s*12,\s*0x00\s*", row) for row in rows),
                f"Sprite {sprite} must use the native young-female voice")
    lookup = read("games/tbs/src/overworld/overworld/speakers.c")
    require(re.search(r"while\s*\(entry->id != id && entry->id != 0xffff\)\s*\{\s*entry\+\+;\s*\}\s*return entry;", lookup) is not None
            and "entry = gSpeakerDefinitions" in lookup,
            "Speaker lookup must walk from the first row and stop at match or sentinel")
    portraits = read("games/tbs/src/window/window/messages.c")
    require("if (value == SPRITE_KEGARE)" in portraits and "return 128 + 55;" in portraits,
            "Kegare's independent sprite must select icon 71")
    require("if (value == SPRITE_MYSTERY_LEADER || value == SPRITE_MYSTERY_SEEN)" in portraits and "return 128 + 54;" in portraits,
            "Mystery leader must retain icon 70")
    require("speaker == SPRITE_KEGARE" in portraits,
            "Kegare's portrait must close unrelated portrait windows")

    required = {
        "FLAG_DARK_ASH_JENNA_LAMAKAN_MET", "FLAG_DARK_FINALE_DONE",
        "FLAG_DARK_ASH_JENNA_TOLBI", "FLAG_DARK_ASH_JENNA_LALIVERO",
        "FLAG_DARK_MANTICORE_RETURN_SEEN", "FLAG_DARK_ASH_GATE_FOUGHT",
        "FLAG_DARK_HEART_BEATEN",
        "FLAG_DARK_KEGARE_BEATEN",
    }
    require(required.issubset({k for k, _v in dark}), "An Ashfall story flag is missing")

    lamakan = scene("lamakan_desert.c")
    finale = function(lamakan, "LamakanDesert_AshJennaFinale")
    check = function(lamakan, "LamakanDesert_ManticoreAftermath")
    require("GameFlag_Set(FLAG_DARK_MANTICORE_RETURN_SEEN)" in check and
            "Event_ShowMessage" not in check,
            "The Manticore aftermath must only record the return, without discarded dialogue")
    require("MsgDarkManticoreMiaGloat" not in lamakan,
            "The discarded Mia anger subplot must not play")
    require(function(lamakan, "LamakanDesert_SayMia").strip() ==
            "Event_ShowMessageThenWait(ACTOR_MIA, 0, 20);",
            "Normal Mia must not use a retired alternate portrait")
    # The author-approved navigation detour is not a recruitment choice.
    require(finale.count("Event_AskYesNo") == 1 and
            re.search(r"if \(GameFlag_Get\(FLAG_WEYARD_LAMAKAN_SURVEY_PENDING\)\) \{\s*"
                      r"Event_SetMessageId\(MsgWeyardAshCaveBait\);\s*"
                      r"LamakanDesert_AshJennaSays\(\);\s*"
                      r"Event_SetMessageId\(MsgWeyardAshCaveChoice\);\s*"
                      r"Event_OpenMessage\(ACTOR_PARTY_LEADER, 0\);\s*"
                      r"if \(Event_AskYesNoWithActorAnimation\(ACTOR_PARTY_LEADER, 0\) == 0\) \{\s*"
                      r"GameFlag_Set\(FLAG_WEYARD_ASH_CAVE_DETOUR\);\s*"
                      r"Event_SetMessageId\(MsgWeyardAshSearchAccepted\);\s*\} else \{\s*"
                      r"Event_SetMessageId\(MsgWeyardAshSearchRefused\);\s*\}\s*"
                      r"LamakanDesert_AshJennaSays\(\);\s*\}", finale) is not None and
            "FLAG_DARK_ASH_JENNA_ACCEPTED" not in finale and
            "FLAG_DARK_ASH_JENNA_REFUSED" not in finale,
            "Lamakan permits only the fresh-survey navigation choice, never recruitment")
    require(re.search(r"Event_SetMessageId\(MsgDarkFinaleJenna2\);\s*LamakanDesert_AshJennaSays\(\);", finale) is not None,
            "Lamakan Jenna2 must use Ash Jenna speaking helper")
    ash_says = function(scene("lamakan_desert.c"), "LamakanDesert_AshJennaSays")
    require(re.search(r"GameFlag_Set\(FLAG_DARK_ASH_JENNA_SPEAKING\);\s*Event_ShowMessageThenWait\(ACTOR_LAMAKAN_ASH_JENNA, 0, 20\);\s*GameFlag_Clear\(FLAG_DARK_ASH_JENNA_SPEAKING\);", ash_says) is not None,
            "Lamakan Ash Jenna speaker and portrait must be scoped")
    require("MsgDarkFinaleJennaThreat" in finale and
            "GameFlag_Set(FLAG_DARK_FINALE_DONE)" in finale,
            "The linear Lamakan scene must end cleanly")

    tolbi = scene("tolbi.c")
    meeting = function(tolbi, "Tolbi_MeetAshJenna")
    require("MsgDarkTolbiJennaProtest" in meeting and
            "GameFlag_Set(FLAG_DARK_ASH_JENNA_TOLBI)" in meeting,
            "Tolbi's linear Ash Jenna encounter must complete")
    for obsolete in ("MsgDarkTolbiJennaAccepted", "MsgDarkTolbiJennaRefused",
                     "MsgDarkMiaTolbiConcern", "FLAG_DARK_ASH_JENNA_ACCEPTED",
                     "FLAG_DARK_ASH_JENNA_REFUSED"):
        require(obsolete not in meeting, f"Tolbi retained an obsolete branch: {obsolete}")

    lalivero = scene("lalivero.c")
    coda = function(lalivero, "Lalivero_TalkToAshJenna")
    init = function(lalivero, "Lalivero_Initialize")
    require("FLAG_DARK_ASH_JENNA_TOLBI" in init and
            "FLAG_DARK_ASH_JENNA_LALIVERO" in init,
            "Lalivero must remain an optional follow-up to Tolbi")
    require("MsgDarkLaliveroIsaacInnocents" in coda and
            "MsgDarkLaliveroAshStrangers" in coda and
            "GameFlag_Set(FLAG_DARK_ASH_JENNA_LALIVERO)" in coda,
            "Lalivero's linear coda must end once")
    require("FLAG_DARK_ASH_JENNA_ACCEPTED" not in coda and
            "FLAG_DARK_ASH_JENNA_REFUSED" not in coda,
            "Lalivero cannot assume a discarded choice")
    require("ACTOR_LALIVERO_ASH_JENNA" not in
            template(lalivero, "gLaliveroActorTemplates"),
            "Ash Jenna must not appear in pre-Venus Lalivero")

    vale = scene("vale.c")
    gate = scene("suhalla_gate.c")
    # Vale_Initialize contains mutually exclusive preprocessor branches.
    # Require both Colosso completion and a prior encounter before revealing her.
    require(
        re.search(
            r"if\s*\(\s*GameFlag_Get\(FLAG_KALAY_REACHED\)\s*!=\s*0\s*\)\s*\{\s*"
            r"if\s*\(\s*GameFlag_Get\(FLAG_COLOSSO_OVER\)\s*==\s*0\s*\|\|\s*"
            r"\(\s*!GameFlag_Get\(FLAG_WEYARD_ASH_AMBUSH_DONE\)\s*&&\s*"
            r"!GameFlag_Get\(FLAG_ASH_JENNA_BILIBIN_WON\)\s*\)\s*\)\s*\{\s*"
            r"Actor_SetPosition\(ACTOR_ASH_JENNA_AFTER_KALAY,\s*"
            r"PIXELS\(0\),\s*PIXELS\(0\)\);",
            vale, re.S,
        ) is not None,
        "Vale Ash Jenna must remain hidden until after Colosso",
    )
    require("SuhallaGate_AshJennaBlocksPassage" not in gate,
            "Suhalla's Ash Jenna boss must not trigger just by crossing")
    require("TRIGGER_TALK, ACTOR_ASH_JENNA" in gate,
            "Suhalla's Ash Jenna boss must remain talk-triggered")


def check_optional_battles() -> None:
    desert = scene("suhalla_desert.c")
    lalivero = scene("lalivero.c")
    for body, setup, boss, entrance, destination, encounter in (
        (desert, "SuhallaDesert_SetupHeart", "HEART", "SUHALLA_FROM_HEART_BATTLE", "SceneId_SuhallaDesertSouth", 3),
        (lalivero, "Lalivero_SetupKegare", "KEGARE", "ENTRANCE_FROM_KEGARE", "SceneId_Lalivero", 2),
    ):
        name = "SuhallaDesert_TalkToHeart" if boss == "HEART" else "Lalivero_TalkToKegare"
        talk = function(body, name)
        entry = function(body, setup)
        require("Event_SetDefeatDestination(-1, -1)" in talk and destination in talk and entrance in talk,
                f"{boss}: dedicated battle return and Sanctum defeat")
        require(f"ENCOUNTER_ZONE_SCRIPTED_MIA_MENARDI, {encounter}" in talk, f"{boss}: encounter slot changed")
        victory = ("gSaveBlock.sequenceResult == 1" in entry and
                   "!GameFlag_Get(FLAG_KEEP_PARTY_POSITION)" in entry)
        if boss == "KEGARE":
            require("gFieldWork->encounter != FORMATION_KEGARE_CAMPAIGN" in talk
                    and talk.index("Field_RequestBattleFromEncounterTable") < talk.index("GameFlag_Set(FLAG_DARK_KEGARE_PENDING)"),
                    "KEGARE: exact campaign formation before pending state")
        require(f"gSaveBlock.entrance == {entrance}" in entry and victory,
                f"{boss}: only actual victory at the correct return point")
        require(f"GameFlag_Clear(FLAG_DARK_{boss}_FOUGHT)" in entry and "FLAG_COLOSSO_OVER" in entry,
                f"{boss}: retry and late-game gate")
    require("ACTOR_HEART" not in scene("kolima.c"), "Heart must not spawn in Kolima")
    require("GameFlag_Set(FLAG_DARK_HEART_BEATEN)" in function(desert, "SuhallaDesert_HeartAftermath"), "Heart victory flag preserved")
    require("FLAG_DARK_RIFT_BEATEN" in function(desert, "SuhallaDesert_TalkToHeart") and "FLAG_DARK_HEART_BEATEN" in scene("umbral_rift.c"), "Rift continuity")
    require("GameFlag_Set(FLAG_DARK_HEART_MET)" in function(desert, "SuhallaDesert_TalkToHeart")
            and "GameFlag_Set(FLAG_DARK_KEGARE_MET)" in function(lalivero, "Lalivero_TalkToKegare"),
            "Encounter memory must be set by conversation, not victory")
    require("ACTOR_ROAD_HEART" not in scene("babi_lighthouse.c"), "Heart must no longer appear on the road")
    seq = read("games/tbs/src/overworld/overworld/sequence_manager.c")
    require(all(f in seq for f in ("FLAG_DARK_ASH_VALE_PENDING", "FLAG_DARK_ASH_GATE_PENDING", "FLAG_DARK_HEART_FOUGHT", "FLAG_DARK_KEGARE_PENDING")), "Defeat cleanup")


def check_mystery_rescue_encounter() -> None:
    """Guard Isaac's solo opening, three companion rescues, and dialogue."""
    vale = scene("vale.c")
    venus = scene("venus_lighthouse.c")
    road = scene("babi_lighthouse.c")
    approach = function(venus, "VenusLighthouse_TalkToMysteryLeader")
    aftermath = function(venus, "VenusLighthouse_MysteryLeaderAftermath")
    setup = function(venus, "VenusLighthouse_SetupMystery")
    require("Vale_TalkToMysteryLeader" not in vale and
            "ACTOR_MYSTERY_LEADER_AFTER_KALAY" not in vale and
            "ACTOR_ROAD_MYSTERY" not in road and
            "BabiLighthouse_TalkToMysteryLeader" not in road,
            "Mystery must only appear at Venus Lighthouse exterior")
    require("TRIGGER_TALK, ACTOR_VENUS_MYSTERY_LEADER, FLAG_DARK_MYSTERY_DONE" in venus and
            "EXAMINE_TRIGGER(EXAMINE_SILENT), MB_VENUS_MYSTERY_TALK, FLAG_DARK_MYSTERY_DONE" in venus and
            "VENUS_LIGHTHOUSE_ENTRY_FROM_MYSTERY_BATTLE" in approach and
            "SceneId_VenusLighthouseEntry" in approach and
            "ENCOUNTER_ZONE_SCRIPTED_MIA_MENARDI, 6" in approach,
            "Mystery must remain an optional post-Colosso exterior encounter with A-button fallback")
    require("gSaveBlock.entrance == VENUS_LIGHTHOUSE_ENTRY_FROM_MYSTERY_BATTLE" in setup and
            "gSaveBlock.sequenceResult == 1" in setup and
            "!GameFlag_Get(FLAG_KEEP_PARTY_POSITION)" in setup,
            "Only a genuine win at the dedicated exterior return may play the aftermath")
    require("GameFlag_Get(FLAG_COLOSSO_OVER) == 0" in approach and
            "GameFlag_Get(FLAG_DARK_MYSTERY_DONE) != 0" in approach,
            "Mystery cannot be challenged before Colosso or after victory")
    require("TRIGGER_STEP, ACTOR_VENUS_MYSTERY_LEADER" not in venus and
            "TRIGGER_STEP, MB_VENUS_MYSTERY_TALK" not in venus,
            "Mystery must not block the campaign route")
    mystery_template = template(venus, "gVenusLighthouseEntryActorTemplates")
    require("SPRITE_MYSTERY_SEEN, IF_FLAG_SET(FLAG_COLOSSO_OVER)" in mystery_template and
            "PIXELS(MYSTERY_X), 0, PIXELS(MYSTERY_Z)" in mystery_template,
            "Mystery must spawn on-map with her independent sprite after Colosso")
    require(all(anchor in setup for anchor in (
        "mystery->layer = 0",
        "MapGrid_GetTerrainHeight(0, mystery->x.fixed, mystery->z.fixed)",
        "mystery->y.fixed = mystery->groundHeight",
        "mystery->collisionFlags = ACTOR_SOLID | ACTOR_NEAR_TALK",
        "VenusLighthouse_MysteryGone();",
        "MapGrid_SetMetatileBehaviorAt(0, PIXELS(MYSTERY_X), PIXELS(MYSTERY_Z), MB_VENUS_MYSTERY_TALK)",
    )), "Mystery must be grounded, solid and talkable until beaten")
    require("Actor_SetPosition(ACTOR_VENUS_MYSTERY_LEADER" not in setup and
            "VenusLighthouse_MysteryGone();" in aftermath and
            all(x in function(venus, "VenusLighthouse_MysteryGone") for x in ("ACTOR_NOT_TARGETED", "PIXELS(-64), PIXELS(-64)",
                "MapGrid_SetMetatileBehaviorAt(0, PIXELS(MYSTERY_X), PIXELS(MYSTERY_Z), 0)")),
            "Disable targeting and map fallback after victory")
    require("gSaveBlock.battleMusic = MUS_ASHFALL_MYSTERY;" in approach,
            "Mystery must use her approved dedicated battle music")
    map_rows = read("games/tbs/src/map/venus_entrance/map.txt").splitlines()
    require(map_rows[16].split()[4] == "70" and map_rows[17].split()[4] == "409a",
            "Mystery spawn and return cells must remain flat and free of existing events")
    require(all(x in approach for x in ("FLAG_DARK_HEART_MET", "FLAG_DARK_HEART_BEATEN",
            "FLAG_DARK_KEGARE_MET", "FLAG_DARK_KEGARE_WON", "MsgDarkMystery04",
            "MsgDarkMysteryHeartUnknown", "MsgDarkMysteryMatthewUnknown", "MsgDarkMysteryHeartExplains",
            "MsgDarkMystery11", "MsgDarkMysteryOthersUnknown", "MsgDarkMysteryIsaacUnknown")),
            "Optional order needs both the approved and unknown-encounter branches")
    require(set(messages("phase_mystery_optional_order.tsv")) == {f"N{i}" for i in range(1000, 1005)},
            "Append conditional dialogue after the existing keys")
    legacy = read("tools/dark_story/phase26_early_leftovers.tsv")
    tret = read("tools/dark_story/phase87_kolima_tret_live_gaps.tsv")
    require(not re.search(r"^049(?:07|08|09|10)\t", legacy, re.M)
            and not re.search(r"^05332\t", tret, re.M),
            "Restore the original Vault Djinn and Tret awakening dialogue")
    for name in ("GARET", "IVAN", "MIA"):
        require(f"Party_RemoveMember({name});" in approach,
                f"Mystery duel must bench {name}")
        require(f"Party_AddMember({name});" in aftermath,
                f"Mystery aftermath must restore {name}")
    # Garet, Ivan and Mia are not on the map (only the leader walks the
    # field), so her bind is shown as a screen-wide flash before their lines.
    require("PaletteFade_SetTarget(RGB(31, 31, 31), PALETTES_ALL);" in approach,
            "Missing the visible flash of her Psynergy bind")
    require(approach.index("PaletteFade_SetTarget(RGB(31, 31, 31), PALETTES_ALL);")
            < approach.index("Event_SetMessageId(MsgDarkMysteryGaretBound)"),
            "Her bind must flash before the companions speak")
    require(approach.index("Event_SetMessageId(MsgDarkMysteryGaretBound)")
            < approach.index("Party_RemoveMember(GARET)"),
            "Companions must respond before Isaac fights alone")
    require(aftermath.index("Party_AddMember(MIA);")
            < min(aftermath.index("Event_SetMessageId(MsgDarkMystery15)"),
                  aftermath.index("Event_SetMessageId(MsgWeyardMysteryVenusAfterQuestion)")),
            "Restore Mia before showing the victory sequence")
    require("Event_SetMessageId(MsgDarkMysteryMiaAfter)" in aftermath,
            "Mia's thirty-year foreshadowing is missing")
    require("Event_SetDefeatDestination(-1, -1);" in approach
            and "gSaveBlock.sequenceResult != 1" in aftermath and
            "GameFlag_Get(FLAG_KEEP_PARTY_POSITION)" in aftermath,
            "Solo duel must retain the safe defeat/restart flow")
    sequence = read("games/tbs/src/overworld/overworld/sequence_manager.c")
    defeat = sequence.split("void Scene_ReturnFromSequence(s32 result)", 1)[1]
    defeat = defeat.split("} else {\n    // An after-battle destination", 1)[0]
    require("GameFlag_GetFar(FLAG_DARK_MYSTERY_PENDING)" in defeat
            and all(f"Party_AddMember({name});" in defeat
                    for name in ("GARET", "IVAN", "MIA"))
            and "GameFlag_ClearFar(FLAG_DARK_MYSTERY_PENDING);" in defeat,
            "Defeat must restore Garet, Ivan, and Mia before the Sanctum return")
    require(defeat.index("Party_AddMember(MIA);")
            < defeat.index("if (result == -1) {"),
            "Restore all companions before loading either destination scene")

    require("if (result != 1)" in defeat and
            approach.index("gFieldWork->encounter != FORMATION_MYSTERY_CAMPAIGN")
            < approach.index("gSaveBlock.sequenceResult = 0;")
            < approach.index("Party_RemoveMember(GARET)"),
            "Mystery must reset stale results only after confirming the duel and release non-victory pending state")

    # Author-locked Mystery exchange: pin both original Git blobs from a88d3ad.
    # Editing the reference and the live table together must not bypass this guard.
    # A new approved revision requires explicit authorization and updated pins.
    for filename, approved_blob in (
        ("phase118_mystery_leader.tsv", "1b4e886fa1178952b3bd1a463a7fbc0890728f77"),
        ("approved_mystery_prebattle.txt", "57c93bfb669016e5b635b2d63c0af05a23cb4109"),
    ):
        content = read("tools/dark_story/" + filename).encode("utf-8")
        header = f"blob {len(content)}\0".encode("ascii")
        require(hashlib.sha1(header + content).hexdigest() == approved_blob,
                f"Author-locked Mystery dialogue changed without approval: {filename}")

    lines = messages("phase118_mystery_leader.tsv")
    require({f"N{i}" for i in range(356, 395)} == set(lines),
            "Mystery exchange requires N356-N394 without missing lines")
    require("Your friends are bound." not in lines["N369"],
            "Binding must not be announced before the screen flash")
    # Optional superbosses have no required defeat order. This pre-battle
    # exchange assumes previous sightings or attempts, not victories.
    # These approved lines must not be rewritten without explicit approval.
    approved_prebattle = {}
    for row in read("tools/dark_story/approved_mystery_prebattle.txt").splitlines():
        if not row.startswith("N"):
            continue
        parts = row.split("\t", 2)
        require(len(parts) == 3, "Malformed approved Isaac/??? dialogue")
        approved_prebattle[parts[0]] = parts[2]
    require(set(approved_prebattle) == {f"N{i}" for i in range(356, 370)} | {"N387"},
            "Approved Isaac/??? pre-battle reference is incomplete")
    for message_id, approved_text in approved_prebattle.items():
        require(lines[message_id] == approved_text,
                f"Isaac/??? pre-battle dialogue changed without approval: {message_id}")
    require("Event_SetMessageId(othersKnown ? MsgDarkMysteryIsaacSuspects :" in approach
            and "Event_SetMessageId(othersKnown ? MsgWeyardMysteryVenusOthersSeenIsaac :" in approach
            and "Event_SetMessageId(MsgDarkMysteryGaretAfter);" in aftermath
            and "Event_SetMessageId(MsgDarkMysteryIsaacAfter);" in aftermath,
            "Isaac's discovery and full-party aftermath must be staged")
    for key, value in lines.items():
        for page in value.split("{page_break}"):
            visible = re.sub(r"\{[^{}]*\}", "", page)
            dialogue_lines = visible.split(r"\n")
            require(len(dialogue_lines) <= 3,
                    f"Mystery dialogue {key} exceeds three lines")
            for dialogue in dialogue_lines:
                require(len(dialogue) <= 27,
                        f"Mystery dialogue {key} exceeds 27 characters")

    enemies = read("games/tbs/src/game/enemies.c")
    boss = enemies.split("// ???, Heart's Dark Adept leader:", 1)[1]
    boss = boss.split("    },", 1)[0]
    require(".hp = 10000," in boss and ".turns = 1," in boss,
            "Mystery's four-person rescue battle HP/turn balance regressed")
    # She opens against Isaac alone, then faces Mia, Garet, and Ivan.
    # Her own attacks remain non-lethal/non-sealing in the scripted opener.
    # P-Storm uses the new summon presentation, with its original balance.
    require(".abilities = {ABILITY_GOTTERKANONE, ABILITY_P_STORM_SUMMON, ABILITY_P_VORTEX, "
            "ABILITY_PERFECTI_EXPLOSION, ABILITY_GLEPNIR, ABILITY_EX_GOTTERKANONE, "
            "ABILITY_STERNBRECHER, ABILITY_RANSNETZ}," in boss,
            "Solo duel must keep the Mystery Leader's own non-lethal, non-sealing moveset")
    # Validate the new story mechanics, not just the old solo setup.
    join = read("games/tbs/src/battle/party_join.c")
    boss_ai = read("games/tbs/src/battle/battle/boss_ai.c")
    require("#define PARTY_JOIN_ENABLED 1" in join
            and "#define RESCUE_ROUND 3" in join
            and "if (battle->joinRound >= RESCUE_ROUND)" in join,
            "Mia must arrive only after three solo rounds")
    # Each arrival names the friend first, then their element and the gloom
    # their light leaves.
    for name in ("MIA", "GARET", "IVAN"):
        require(f"PartyJoin_Arrive({name}," in join,
                f"Mystery battle must bring {name} into the live battle")
    require(join.index("PartyJoin_Arrive(MIA,") <
            join.index("PartyJoin_Arrive(GARET,") <
            join.index("PartyJoin_Arrive(IVAN,"),
            "Rescue companions must arrive Mia, Garet, then Ivan")
    require("#define GARET_BELOW_PERCENT 75" in join
            and "#define IVAN_LATEST_ROUNDS 5" in join
            and "mystery->hpMax * GARET_BELOW_PERCENT" in join,
            "Mystery's companion arrival thresholds changed unexpectedly")
    require("#define SAY_HOLD_FRAMES 150" in join
            and "#define SAY_KEY_LINE_FRAMES 180" in join
            and "#define SAY_QUIET_FRAMES 15" in join
            and "TextPrinter_AllFinishedFar()" in join
            and "gKeysHeld & (KEY_ADVANCE | KEY_B)" in join,
            "Rescue text must remain readable and resist held-button skipping")
    require("PartyJoin_SayKeyLine(MsgMysteryEnraged)" in boss_ai,
            "Mystery's awakened revelation needs protected reading time")
    battle_lines = messages("phase_fight_together.tsv")
    # The expanded fight includes each companion's answer to the leader's
    # prophecy; validate the complete set rather than the earlier 12-line cut.
    require(set(battle_lines) == {f"N{i}" for i in range(399, 418)} | {f"N{i}" for i in range(9900, 9904)},
            "Mystery rescue must retain all 19 original dialogue IDs and four label continuations")
    for context in ("MsgPartyJoinMysteryProphecyMia", "MsgPartyJoinMiaForgotten",
                    "MsgPartyJoinMysteryProphecyGaret", "MsgPartyJoinGaretCount",
                    "MsgPartyJoinMysteryProphecyIvan", "MsgPartyJoinIvanForesee",
                    "MsgPartyJoinIvanNotToday"):
        require(f"PartyJoin_Say({context})" in join,
                f"Mystery rescue must actually play {context}")
    for context in ("MsgPartyJoinMysteryProphecyMia", "MsgPartyJoinMysteryProphecyGaret",
                    "MsgPartyJoinMysteryProphecyIvan"):
        require(f"PartyJoin_Say({context});" in join and
                f"PartyJoin_Say({context}Continuation);" in join,
                f"Mystery battle continuation is missing: {context}")
    require("PartyJoin_SayKeyLine(MsgMysteryEnragedContinuation)" in boss_ai,
            "Mystery awakening continuation must retain protected reading time")
    battle_table = read("tools/dark_story/phase_fight_together.tsv")
    awakened = [row.split("\t", 2)[2] for row in battle_table.splitlines()
                if row.startswith("10732\tMsgMysteryEnraged\t")]
    require(len(awakened) == 1, "Mystery awakening label missing")
    battle_lines["10732"] = awakened[0]
    for key, value in battle_lines.items():
        require(value.startswith(("???: ", "Mia: ", "Garet: ", "Ivan: ", "{actor_name:3}: ")),
                f"Mystery battle {key} lacks speaker attribution")
        require("{page_break}" not in value and "{end_" not in value,
                f"Mystery battle {key} must use plain battle text")
        short_lines = value.split(r"\n")
        require(len(short_lines) <= 2,
                f"Mystery battle {key} exceeds the two-line battle window")
        require(all(len(re.sub(r"\{actor_name:[1234]\}", "XXXXXXXX", line)) <= 27 for line in short_lines),
                f"Mystery battle {key} exceeds 27 characters per line")
    require("We couldn't do a thing" not in lines["N388"]
            and "I kept my word" not in lines["N371"],
            "Post-battle dialogue must reflect companions breaking free")

    table = read("games/tbs/src/game/abilities.c")
    own = table.split("// Gotterkanone: Mystery Leader (ability ID 519).", 1)[1]
    own = own.split("// Sarah's pike techniques", 1)[0]
    rows = re.findall(r"\{\s*\.targetMode.*?\}", own, re.S)
    require(len(rows) == 8, f"Mystery Leader needs 8 ability rows after Gotterkanone's, found {len(rows)}")
    for row in rows:
        require(".ppCost" not in row, "A Mystery Leader attack costs PP, so it would count as Psynergy")
        for banned in ("INSTANT_DEATH", "KILL", "SEAL", "STUN", "SLEEP", "HAUNT"):
            require(banned not in row, f"Mystery Leader attack has a forbidden effect: {banned}")


def check_story_text() -> None:
    # This is a presentation check only; it does NOT certify whether writing
    # is good or whether a visible scene's meaning is earned.
    coda = messages("phase76_lalivero_ash_jenna_coda.tsv")
    require(set(coda) == {f"N{i}" for i in range(300, 319)},
            "Lalivero coda must have N300-N318 with no missing messages")
    for key, value in coda.items():
        pages = value.split("{page_break}")
        for page in pages:
            lines = page.split(r"\n")
            require(len(lines) <= 3, f"Coda {key} exceeds three lines per page")
            for line in lines:
                visible = re.sub(r"\{(?:actor_name:\d+|protagonist_name)\}",
                                 "XXXXXXXX", line)
                visible = re.sub(r"\{[^{}]*\}", "", visible)
                require(len(visible) <= 27,
                        f"Coda {key} overflows: {len(visible)} columns")
        require(re.search(r"\{end_(?:wait|now)\}$", value) is not None,
                f"Coda {key} must terminate explicitly")
    heart = messages("phase38_heart.tsv")
    require("We will meet again" not in heart["N132"],
            "Heart must not promise an unimplemented rematch")


def check_dormant_palette_cache_is_disabled() -> None:
    color = read("games/tbs/src/overworld/overworld/color.c")
    scene_manager = read("games/tbs/src/overworld/overworld/scene_manager.c")
    require("ASH_TINT_BYTES" not in color,
            "Dormant ash tint must not allocate unused EWRAM")
    # The R421 staged day/night renderer reserves an actual scene-local
    # preparation buffer, not the old dormant ash-tint cache. Guard the
    # entire allocation expression and the zero-scratch policy for other
    # scenes; do not waive the original no-unused-cache invariant.
    init = function(color, "PaletteFade_Initialize")
    if "AshfallTown_PrepBytes" in init:
        require(re.search(r"unsigned\s+bytes\s*=\s*sizeof\(\*work\);\s*"
                          r"#if ASHFALL_DAY_NIGHT\s*bytes\s*\+=\s*AshfallTown_PrepBytes\(\);\s*#endif", init) is not None,
                "Palette fade must start from the original allocation and add only enabled lighting scratch")
        require(re.findall(r"\bbytes\s*(?:[+*/-]?=)[^;]+;", init) ==
                ["bytes=sizeof(*work);", "bytes+=AshfallTown_PrepBytes();"],
                "Palette fade must not add another heap cache")
        require("work = AllocHeapSlotEwram(HEAP_SLOT_PALETTE_FADE, bytes);" in init and
                "Dma_Fill32(0, work, bytes);" in init,
                "Palette fade must allocate and clear the same scene-local size")
        lighting = read("games/tbs/src/game/ashfall_lighting.c")
        require(re.search(r"unsigned\s+AshfallTown_PrepBytes\(void\)\s*\{\s*return AshfallTown_Policy\(\)\s*\?\s*sizeof\(struct AshfallPalettePrep\)(?:\s*\+\s*3\s*\*\s*AshfallTown_ColorCount\(\)\s*\*\s*sizeof\(u16\))?\s*:\s*0;\s*\}", lighting) is not None,
                "Ineligible scenes must allocate zero staged palette scratch")
        if "AshfallTown_ColorCount" in lighting:
            require(re.search(r"static unsigned AshfallTown_ColorCount\(void\)\s*\{\s*return gSaveBlock.sceneId == \(s32\)&SceneId_BilibinBarricade \? 2 \* COLOR_HALF : COLOR_HALF;\s*\}", lighting) is not None,
                    "Only the barricade may reserve scratch for the shared object palette")
    else:
        require("work = AllocHeapSlotEwram(HEAP_SLOT_PALETTE_FADE, sizeof(*work));" in init,
                "Palette fade must use original heap allocation size when staged lighting is absent")
    require("PaletteFade_KeepAshTint" not in scene_manager,
            "Disabled palette renderer must not be scheduled")


def check_mercury_lighthouse_chronology() -> None:
    sequence = read("games/tbs/src/overworld/overworld/sequence_manager.c")
    mercury = scene("mercury_lighthouse_aerie.c")
    state = read("games/tbs/include/world_state.h")
    require("GameFlag_GetFar(FLAG_AREA_VISITED(0x13))" not in sequence,
            "Merely visiting Mercury Lighthouse must not mark its beacon lit")
    require("GameFlag_ClearFar(FLAG_MERCURY_LIGHTHOUSE_LIT)" not in sequence,
            "The genuine Mercury beacon flag must survive area changes")
    require("GameFlag_Set(FLAG_MERCURY_LIGHTHOUSE_LIT);" in mercury,
            "Only Mercury's actual aerie/beacon scene sets its lit state")
    require("FLAG_MERCURY_LIGHTHOUSE_LIT" in state,
            "World-stage weather must read the genuine lit flag")


def check_lalivero_first_postvenus_entry() -> None:
    source = scene("lalivero.c")
    helper = function(source, "Lalivero_IsPostVenusState")
    for requirement in [
        "FLAG_VENUS_LIGHTHOUSE_PARTY_RETURNED",
        "ENTRANCE_FROM_AERIE",
        "ENTRANCE_FROM_AERIE_QUIETLY",
    ]:
        require(requirement in helper,
                "First post-Venus Lalivero must recognize " + requirement)
    require(
        "Lalivero_IsPostVenusState()" in
        function(source, "Lalivero_GetActorTemplates"),
        "Post-Venus actors must be selected before Lalivero_Initialize",
    )
    require(
        "Lalivero_IsPostVenusState()" in
        function(source, "Lalivero_GetTriggers"),
        "Post-Venus event triggers must load on the first return",
    )
    require(
        "GameFlag_Set(FLAG_VENUS_LIGHTHOUSE_PARTY_RETURNED)" in
        function(source, "Lalivero_Initialize"),
        "Post-Venus arrival must save its state after entering",
    )


def check_named_scene_exit_wiring() -> None:
    # Only direct literal requests can be checked without evaluating the C
    # scene interpreter; dynamic, computed, and default exits remain manual.
    edited_scenes = [
        "altin.c", "altin_peak.c", "imil.c", "kolima.c",
        "lalivero.c", "lamakan_desert.c", "mercury_lighthouse_aerie.c",
        "mogall_forest.c", "sol_sanctum_corridor.c",
        "sol_sanctum_elemental_star_room.c", "sol_sanctum_eruption.c",
        "sol_sanctum_luna_sol_rooms.c", "sol_sanctum_statue.c",
        "tolbi.c", "vale.c", "vale_stormy_night.c", "vault.c",
        "vault_revisit.c", "world_map.c",
    ]
    # Vale's immutable tables were moved to ROM in Pass 137. Use its
    # actual getter and explicitly named table, not a global source search.
    relocated_exits = {"vale.c": ("vale_rom.c", "Vale_GetExits", "gVale_Exits")}
    inspected = 0
    for filename in edited_scenes:
        source = scene(filename)
        destinations = set(re.findall(
            r"Import_EventSetExitRequest\(\s*([A-Z_][A-Z0-9_]*)\s*\)",
            source,
        ))
        exit_source = source
        if filename in relocated_exits:
            rom_file, getter, table = relocated_exits[filename]
            require(re.search(r"\b" + re.escape(getter) + r"\(void\)\s*\{\s*return\s+" + re.escape(table) + r"\s*;\s*\}", source) is not None,
                    f"Relocated exit getter changed: {filename}")
            rom_source = scene(rom_file)
            match = re.search(r"\bconst\s+u32\s+" + re.escape(table) + r"\[\]\s*=\s*\{(.*?)\};", rom_source, re.S)
            require(match is not None, f"Missing relocated exit table: {rom_file}:{table}")
            require(f"games/tbs/src/scene/{Path(rom_file).stem}\t.rodata" in read("games/tbs/objects.tsv"),
                    f"Relocated exit table not registered as ROM data: {rom_file}")
            exit_source = match.group(1)
        for destination in destinations:
            require(re.search(
                r"\bSCENE_EXIT\s*\(\s*" + re.escape(destination)
                + r"\s*,", exit_source,
            ) is not None,
                    f"Unmapped named exit in {filename}: {destination}")
            inspected += 1
    require(inspected > 15, "Exit check did not inspect enough source exits")


def check_live_sequential_dialogue() -> None:
    """Guard the sequential scenes the earlier named-message audit missed.

    These scripts start at one named ID and advance through unnamed messages.
    A named-context-only audit can pass while most of the on-screen exchange
    remains vanilla. These checks prove full table coverage, not prose quality.
    """
    imil = function(scene("imil.c"), "Imil_MiaSaysFarewellToApprentices")
    require("Event_SetMessageId(MSGNO(MsgImilMia))" in imil,
            "Mia's Imil farewell must still start at message 05723")
    spoken = re.findall(r"FieldEvent_ShowMessageThenWait\(\s*([^,]+)", imil)
    require(len(spoken) == 21,
            f"Mia's farewell changed: expected 21 spoken lines, got {len(spoken)}")

    farewell_rows = {}
    for line in (STORY / "phase17_imil_mercury_b.tsv").read_text(encoding="utf-8").splitlines():
        parts = line.split("\t", 2)
        if len(parts) == 3 and parts[0].isdigit():
            farewell_rows[parts[0]] = parts[2]
    missing = sorted(f"{n:05d}" for n in range(5723, 5744)
                     if f"{n:05d}" not in farewell_rows)
    require(not missing,
            "Live Imil farewell has unrewritten sequential IDs: " + ", ".join(missing))

    goma = function(scene("goma_cave_entrance.c"), "GomaCaveEntrance_IvanRejoins")
    require("Event_SetMessageId(MsgGomaNoUsePsynergy)" in goma,
            "Ivan's Goma Cave rejoin must start at message 05007")
    ivan_rows = {}
    for line in (STORY / "phase_goma_ivan_rejoin.tsv").read_text(encoding="utf-8").splitlines():
        parts = line.split("\t", 2)
        if len(parts) == 3 and parts[0].isdigit():
            ivan_rows[parts[0]] = parts[2]
    missing = sorted(f"{n:05d}" for n in range(5008, 5025)
                     if f"{n:05d}" not in ivan_rows)
    require(not missing,
            "Live Goma/Ivan rejoin has unrewritten sequential IDs: " + ", ".join(missing))


def check_integrated_gameplay() -> None:
    """Catch the omission of tested Claude AI, boss stats and sprite facing."""
    ai = read("games/tbs/src/battle/battle/boss_ai.c")
    battle = read("games/tbs/objects.tsv")
    require("games/tbs/src/battle/battle/boss_ai\n" in battle,
            "Tactical boss AI implementation is not built")
    for symbol in ("BOSS_AI_KEGARE", "BOSS_AI_ASH_JENNA", "BOSS_AI_HEART"):
        require(re.search(r"#define\s+" + symbol + r"\s+1\b", ai) is not None,
                f"Missing or disabled tactical boss AI: {symbol}")
    for symbol in ("BossAI_BeginRound", "BossAI_ChooseSlot",
                   "BossAI_ChooseTarget", "BossAI_NoteTurn"):
        require(symbol in ai, f"Missing boss AI lifecycle: {symbol}")
    enemies = read("games/tbs/src/game/enemies.c")
    for comment, hp, defense in (
        ("// Ash Jenna, the optional super boss of Vale", 11000, 90),
        ("// Heart (Chalice), the secret super boss of Kolima", 11500, 100),
        ("// Kegare, the otherworldly demon mimicking Mia", 9500, 80),
    ):
        require(comment in enemies, f"Boss balancing anchor missing: {comment}")
        row = enemies[enemies.index(comment):enemies.index(comment) + 300]
        require(f".hp = {hp}," in row and f".def = {defense}," in row,
                f"Missing balanced boss HP/Defense: {comment}")
    animation = read("games/tbs/src/battle_anim/battle_anim_internal.h")
    volcano = read("games/tbs/src/battle_anim/parts/volcano.c")
    plasma = read("games/tbs/src/battle_anim/parts/plasma.c")
    camera = read("games/tbs/src/battle/battle/setup.c")
    for label, source in (("helper", animation), ("volcano", volcano),
                          ("plasma", plasma)):
        require("BattleCamera_FlipBossesInFrontView" in source,
                f"Missing boss sprite-facing integration: {label}")
    require("flipCaster = 0" in camera,
            "Boss facing reset missing from battle camera")


def main() -> None:
    check_integrated_gameplay()
    check_live_sequential_dialogue()
    check_lalivero_first_postvenus_entry()
    check_named_scene_exit_wiring()
    check_mercury_lighthouse_chronology()
    check_dormant_palette_cache_is_disabled()
    check_visual_identity()
    check_ash_jenna_walk()
    check_flags_and_quest_order()
    check_optional_battles()
    check_mystery_rescue_encounter()
    check_story_text()
    print(f"Ashfall: {checks} static story contracts passed "
          "(visual/branch playthrough still required).")


if __name__ == "__main__":
    main()


def speaker_defines():
    """The engine's speaker bits (event_layer.h), as C #defines for host harnesses, so a harness checks the
    framing the game really uses instead of a stand-in value."""
    import re as _re
    text = (ROOT / 'games/tbs/include/event_layer.h').read_text()
    return '\n'.join(_re.findall(r'^#define SPEAKER_\w+ [^\n/]*', text, _re.M))
