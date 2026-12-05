## Battle motion verification: FAIL (2 of 4)

Evidence collection and gameplay verification are separate: this verdict is the gameplay result.

- source: commit 07d41a665125d490805bed46d961094d0675a5c8 tree 5d28ca36fd03233a312638552961b80a3514b940
baseline 5508cb3c1c23a34a50cf2d2029034721611e309d plus the diagnostic hooks
- rom: `7e7c2e6ac412b632df83a9f2760a6b45834f6aeaa51717dd531c44756045ae11  out/tbs-en/tbs-en.gba`
- rom: `992b5aed813fe9f64c4a52979c806669d324d8a4cd9782df5e9f1fb509266e80  /home/runner/work/_temp/b-heart-reference/out/tbs-en/tbs-en.gba`
- rom: `a087d2a8eb60e3d0424275d0e07703c434097a939c98c468fcad0d2236a828ec  /home/runner/work/_temp/b-aja/out/tbs-en/tbs-en.gba`

| test | kind | result | why |
|---|---|---|---|
| . | battle motion | **FAIL** | 15 of 30 checks passed; failed: aja capture complete, entry: party sprites intact, Attack: approaches, Terra Strike: back on her spot, idle, Terra Strike: party sprites intact, Cyclone Slash: back on her spot, idle, Barrage: back on her spot, idle, Barrage: party sprites intact, Brute Force: back on her spot, idle, Brute Force: party sprites intact, Onslaught: back on her spot, idle, Onslaught: party sprites intact, Swift Strike: back on her spot, idle, Swift Strike: party sprites intact, Stand Ready: stays in place |
| heart-reference | capture run | pass |  |
| aja | capture run | pass |  |
| aja-baseline-main | capture run | **FAIL** | aja-baseline-main build failed |
