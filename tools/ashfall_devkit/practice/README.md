# A practice build without the pinned assembler
For a machine that cannot fetch GAS 2.10 and GCC 2.95.2 (ftp.gnu.org blocked). It is NOT the release: the bytes differ. It finds link, overlay and
capacity errors in minutes, and a changed scene is rebuilt in seconds, so scenes can be seen before the official build. Work in a copy of the repo; never commit its ROM.
1. `make tools`; `make -C alchemy-gcc -k`; copy `xgcc cpp0 tradcpp0 cc1` and `agbcc/gcc/old_agbcc` into `tools/out/compilers/` (and `agbcc/`).
2. `tools/out/compilers/as`: a script that turns `-marm7tdmi` into `-mcpu=arm7tdmi` and runs `arm-none-eabi-as`.
3. `tools/out/compilers/gcc2952_arm`: a script that runs `arm-none-eabi-gcc -x cpp-output -S -marm -mcpu=arm7tdmi -mthumb-interwork -O2 -std=gnu89 -fomit-frame-pointer
   -fno-builtin -ffreestanding -fno-toplevel-reorder -fcommon -fcall-used-r4 -w -o OUT IN` (Ubuntu's gcc-arm-none-eabi).
4. `make tools/out/compiler-runtime/libgcc.a CARGO=false`; `python3 tools/dark_story/build_gotterkanone_asset.py`; `make -j2 tbs-en CARGO=false`.
