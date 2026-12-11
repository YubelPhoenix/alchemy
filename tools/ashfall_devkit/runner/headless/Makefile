# Headless mGBA host for the Ashfall runner: libmgba 0.10.5 (the version the Qt AppImage runs), no frontends.
#   make -C tools/ashfall_devkit/runner/headless        -> out/mgba_host
# Needs cmake, a C compiler, zlib and libpng development files. out/ is build output (ignored).
# Offline (no network): pass the mGBA 0.10.5 source as a tarball, e.g. the one CI publishes in the
# campaignforge artifact:  make -C ... MGBA_TARBALL=/path/mgba-0.10.5.tar.gz  (checked against MGBA_SHA256 when set).
# Online, the source is cloned at tag MGBA_TAG.
MGBA_TAG ?= 0.10.5
OUT := out
SRC := $(OUT)/mgba-$(MGBA_TAG)
LIB := $(OUT)/build/libmgba.a
CMAKE_FLAGS := -DCMAKE_BUILD_TYPE=Release -DBUILD_QT=OFF -DBUILD_SDL=OFF -DBUILD_SHARED=OFF -DBUILD_STATIC=ON \
	-DUSE_FFMPEG=OFF -DUSE_EDITLINE=OFF -DUSE_ELF=OFF -DUSE_LUA=OFF -DUSE_SQLITE3=OFF -DUSE_LIBZIP=OFF \
	-DUSE_MINIZIP=OFF -DUSE_DISCORD_RPC=OFF -DUSE_EPOXY=OFF -DBUILD_GL=OFF -DBUILD_GLES2=OFF -DBUILD_GLES3=OFF \
	-DUSE_DEBUGGERS=OFF -DM_CORE_GB=OFF -DBUILD_LIBRETRO=OFF -DBUILD_PERF=OFF -DBUILD_TEST=OFF -DBUILD_SUITE=OFF \
	-DBUILD_CINEMA=OFF -DBUILD_EXAMPLE=OFF

$(OUT)/mgba_host: mgba_host.c $(LIB)
	$(CC) -O2 -std=gnu11 -Wall -I$(SRC)/include -I$(OUT)/build/include -DM_CORE_GBA $< $(LIB) -lz -lpng -lm -lpthread -o $@

$(LIB): | $(SRC)
	cmake -S $(SRC) -B $(OUT)/build $(CMAKE_FLAGS) >/dev/null
	cmake --build $(OUT)/build -j4 >/dev/null

MGBA_TARBALL ?=
MGBA_SHA256 ?=
$(SRC):
ifneq ($(MGBA_TARBALL),)
	@if [ -n "$(MGBA_SHA256)" ]; then echo "$(MGBA_SHA256)  $(MGBA_TARBALL)" | sha256sum -c -; fi
	mkdir -p $@ && tar -xzf $(MGBA_TARBALL) -C $@ --strip-components=1
else
	git clone -q --depth 1 --branch $(MGBA_TAG) https://github.com/mgba-emu/mgba $@
endif

clean:
	rm -rf $(OUT)
.PHONY: clean
