# Ashfall workspace bootstrap
Linux/macOS: follow INSTALL.md, then `python3 tools/qa/bootstrap_verify.py` (add `--build` for compile + capacity + decode).
Windows: install WSL (`wsl --install`), open Ubuntu, run the INSTALL.md apt line plus `python3`, clone the repo inside WSL's home (not /mnt/c: slow, line-ending problems), `git checkout dev/pass-214`, `git submodule update --init --recursive -- alchemy-gcc`, then run the verifier.
No base ROM is needed: The Broken Seal builds from source (rom.sha1 is only the comparison hash). Never commit ROMs, saves, or out/.
A SKIP is not a PASS: a check that could not run proves nothing. Dev builds are reproducible; official CI builds carry a UTC stamp and are not.
Recovery after losing a workspace: clone, checkout the dev branch commit recorded in the last checkpoint, run the verifier; compare the ROM sha256 with the one recorded for that commit.
