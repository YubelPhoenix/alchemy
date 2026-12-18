# Buried Observatory • Return light

AshFix English ROM SHA-256 `6daf059d4df6a7a6a3469fe68091ca9a7725e7b5d2a92ddc8ec969676803499c`

Campaignforge passed 112 steps on headless mGBA. The diagnostic begins in the Hall with two lenses set. The party used Reveal to finish alignment, activated the relay and entered the Ascent. The wrong wheel pointed up the ladder. Reveal on the upper floor identified the wheel turning against the light. Neither interaction granted the reward.

The cache added one Psy Crystal (0xba). A second interaction, native Save and Continue, two projections and the walk back to the Hall left the gain at one. Continue preserved the relay and chest flags and restored the upper floor height. The chart in frames/chart-early.png is unlit. A diagonal line appears in projection.png and chart-late.png, then disappears in chart-end.png as the camera returns. These are visual observations. The runner checks flags, height, dialogue state, inventory and transitions.

The dormant control only samples the floor with the relay off. The Isaac-only childhood save could not sustain both casts in the first test. A separate diagnostic save supplies an adult level 30 party including Ivan, with Reveal assigned to L and inventory cleared at scenario start. This leaves natural access, bypass attempts, migration, guardian balance and the four-map collision review outstanding. observatory-r233-01 stays open. No game code or ROM changes.

## Repeat from source with fresh output paths

Use the recovery kit host and matching ROM and ELF. Reports retain the original temporary scenario filenames wheels.json and dormant19.json. The scenario copies below are byte-identical.

```bash
set -e
export ASHFALL_MGBA_HOST="$(realpath ../kit/mgba-headless/mgba_host)"
d=tools/ashfall_devkit/runner
b=out/tbs-en/tbs-en
t=$(mktemp -d)
python3 "$d/ashfall_runner.py" "$d/scenarios/ashfix-storm-save-continue.json" --backend headless --rom "$b.gba" --elf "$b.elf" --out "$t/storm"
PYTHONPATH="$d" python3 docs/ashfix-observatory/prepare.py "$t/storm/native-save-13.sav" "$t/adult.sav"
python3 "$d/endgame_fixture.py" --rom "$b.gba" --elf "$b.elf" --base "$t/adult.sav" --out "$t/party.sav" --level 30
for name in observatory-return-light observatory-dormant-control
do
  python3 "$d/ashfall_runner.py" "$d/scenarios/$name.json" --base-save "$t/party.sav" --backend headless --rom "$b.gba" --elf "$b.elf" --out "$t/$name"
done
echo "$t"
```
