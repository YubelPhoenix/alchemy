"""Materialize only in the disposable arena CI checkout, after campaign audits."""
import json
import os
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
TBS = HERE.parents[2] / 'games/tbs'

# Name, formation, music, minimum and maximum defeated. Dresk replaces
# each of the two keepers at most once. No retreat (999) is a win.
FIGHTS = [
    ('Vengeful Wraith', 390, 33, 1, 1),
    ('Aja', 424, 68, 1, 1), ('Ash Jenna', 386, 57, 1, 1),
    ('Kegare', 394, 65, 1, 1), ('Heart', 393, 13, 1, 1),
    ('Sarah', 383, 52, 1, 1), ('Jezera', 430, 66, 1, 1),
    ('Menardi Atropos', 391, 52, 1, 1), ('???', 388, 69, 1, 1),
    ('Royal Sentinel', 429, 52, 1, 1), ('Veyra', 438, 49, 1, 1),
    ('Corvus', 446, 36, 3, 3), ('Saltmaw', 447, 36, 1, 1),
    ('Dresk', 451, 36, 3, 5), ('Lamp Moth', 453, 36, 1, 1),
    ('Maelis', 462, 48, 1, 1), ('Vaelen', 463, 47, 1, 1),
    ('Achlys', 464, 36, 1, 1), ('Lethe', 456, 36, 1, 1),
    ('Nemesis', 457, 36, 1, 1), ('Lethe and Nemesis', 458, 36, 2, 2),
    ('Nemesis and Achlys', 459, 36, 2, 2), ('Vaelen and Achlys', 460, 47, 2, 2),
    ('Maelis and Veyra', 465, 48, 2, 2),
]
EXTRA = {462: [208], 463: [209], 464: [217], 465: [208, 200]}
LINES = {
    'Welcome': 'Ashfall / Boss trials\nYes to fight, No to skip.\nProgress lasts this run.',
    'Won': 'Victory! The party has\nfully recovered.',
    'Retry': 'The party has recovered.\nTry again or move on.',
    'End': 'All 24 trials cleared.\nThank you for playing\nGolden Sun: Ashfall.',
    'BeforeA': "Wraith\nWhat's wrong, Dad?\nLook me in the eye.",
    'BeforeB': "Ivan\nDad...? But I've never\nseen you before.",
    'BeforeC': "Wraith\nI know. You still have\nthat to look forward to.",
    'BeforeD': "Ivan\nLet me read your mind.\nI want to understand.",
    'BeforeE': "Wraith\nStay out of my head!",
    'BeforeF': "Wraith\nCome closer, Dad. I want\nto feel your neck snap.",
    'AfterA': "Ivan\nWait! At least tell me\nyour name!",
    'AfterB': "Wraith\nYou gave it to me, Dad.",
    'AfterC': "Wraith\nI hate you every time\nsomeone says it.",
}


def replace(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f'Expected one anchor {old!r}')
    return text.replace(old, new)


def scene():
    lines = LINES.copy()
    rows = []
    for i, (name, formation, music, low, high) in enumerate(FIGHTS, 1):
        lines[f'Fight{i}'] = f'Trial {i:02} / 24\n{name}\nFight now?'
        rows.append(f'  {{{formation}, {music}, {low}, {high}, MsgArenaFight{i}}},')
    for key, line in lines.items():
        if len(line.splitlines()) > 3 or max(map(len, line.splitlines())) > 27:
            raise ValueError(key)
    return replace((HERE / 'room.inc').read_text(), '@FIGHTS@', '\n'.join(rows)), lines


def overlay():
    edits = {}
    def read(path):
        return (TBS / path).read_text()
    room, lines = scene()
    path = 'src/scene/another_vale.c'
    edits[path] = read(path).split('/// His own field sprite', 1)[0] + room
    path = 'src/game/game/units.c'
    source = read(path)
    start = source.index('/// Sets FLAG_CHILDHOOD')
    end = source.index('/// The party set-up after', start)
    edits[path] = source[:start] + (HERE / 'party.inc').read_text() + source[end:]
    path = 'src/battle/another_vale_battle.c'
    source = read(path)
    start = source.index('/// The prologue\'s party:')
    end = source.index('/// Puts back exactly', start)
    edits[path] = source[:start] + 'void AnotherVale_PrepareParty(void) { Party_StartChildhood(); }\n' + source[end:]
    path = 'src/menu/file_screen.c'
    source = replace(read(path), '  // FILE_SCREEN_FROM_TITLE, after', '  goto menu_top;\n  // FILE_SCREEN_FROM_TITLE, after')
    edits[path] = replace(source, 'menu_top:;\n  v6 = Save_ScanRecordFlags();', 'menu_top:;\n  v6 = 0;')
    path = 'src/battle/formations.c'
    source = read(path)
    if re.search(r'\[46[2-5]\]\s*=', source):
        raise ValueError('Arena formation collision')
    extra = ''
    for number, members in EXTRA.items():
        ids = ', '.join(map(str, members))
        counts = ', '.join('1' for _ in members)
        extra += f'    [{number}] = {{.layout = 2, .memberIds = {{{ids}}}, .minimumCounts = {{{counts}}}, .maximumCounts = {{{counts}}}}},\n'
    marker = '};\n\n/// The 20 enemies'
    edits[path] = replace(source, marker, extra + marker)
    path = 'src/battle/battle/formation.c'
    edits[path] = replace(read(path), '#define FORMATION_COUNT (FORMATION_KINGS_SOLDIERS + 1)', '#define FORMATION_COUNT 466')
    path = 'text/en.po'
    catalogue = read(path)
    last = int(re.findall(r'^msgid "(\d{5})"$', catalogue, re.M)[-1])
    if 'msgctxt "MsgArenaWelcome"' in catalogue:
        raise ValueError('Demo already staged')
    for i, (key, line) in enumerate(lines.items(), last + 1):
        value = json.dumps(line + '{end_wait}')
        catalogue += f'\nmsgctxt "MsgArena{key}"\nmsgid "{i:05}"\nmsgstr {value}\n'
    edits[path] = catalogue
    return edits


if __name__ == '__main__':
    if os.getenv('GITHUB_REF') != 'refs/heads/ashfall-arena-verify' or os.getenv('GITHUB_ACTIONS') != 'true':
        raise SystemExit('Only stage in the disposable arena verification checkout')
    for path, content in overlay().items():
        (TBS / path).write_text(content)
