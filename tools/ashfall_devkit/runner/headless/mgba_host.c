/* mgba_host: mGBA 0.10.5's own emulator core (libmgba) driven over stdin/stdout, one command per line.
 *
 * The same core the Qt AppImage runs, without a window, X server, GDB stub or wall clock: frames run as fast
 * as the host allows, input is applied per frame, memory is read directly, and save states and the cartridge
 * file are explicit. Every reply is one line starting "ok" or "err". Built against a static libmgba by
 * tools/ashfall_devkit/runner/headless/build.sh's command line (see README.md there).
 *
 *   load ROM SAVE          load a ROM and its cartridge file (created if missing), reset      -> ok
 *   keys MASK              hold keys from the next frame (GBA KEYINPUT bit order, 1 = pressed)  -> ok
 *   run N                  run N frames                                                         -> ok FRAME
 *   light                  the mean red, green, blue of every picture since the last "light"       -> ok N r,g,b ...
 *   frames                 frames run since load                                                -> ok FRAME
 *   read ADDR LEN          bus read, hex                                                        -> ok HEX
 *   write ADDR HEX         bus write (diagnostic setups only; the runner refuses it in steps)   -> ok
 *   frame PATH             the current picture as a binary PPM (240x160)                        -> ok
 *   state_save PATH        save state (mGBA format, savedata included)                          -> ok
 *   state_load PATH        load state                                                           -> ok
 *   save_dump PATH         the cartridge save as the game last wrote it                         -> ok BYTES
 *   reset                  power cycle the loaded ROM (the cartridge file is kept)              -> ok
 *   quit
 */
#include <mgba/core/core.h>
#include <mgba/internal/gba/gba.h>
#include <mgba/core/config.h>
#include <mgba/core/serialize.h>
#include <mgba/core/blip_buf.h>
#include <mgba/core/log.h>
#include <mgba-util/vfs.h>
#include <stdarg.h>
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static struct mCore *core;
static color_t *video;
static unsigned width, height;
static uint32_t frames;
static unsigned char light[60000][3];
static unsigned lights;

/* one picture's mean colour, from every fifth dot: a flash of one frame shows here and nowhere else */
static void note_light(void) {
	unsigned r = 0, g = 0, b = 0, n = 0;
	if (lights == 60000) return;
	for (unsigned i = 0; i < width * height; i += 5, ++n) { color_t c = video[i]; r += c & 0xff; g += (c >> 8) & 0xff; b += (c >> 16) & 0xff; }
	light[lights][0] = r / n; light[lights][1] = g / n; light[lights++][2] = b / n;
}

/* mGBA's messages go to stderr: stdout carries only replies. */
static void log_stderr(struct mLogger *l, int category, enum mLogLevel level, const char *format, va_list args) {
	(void) l;
	if (level & (mLOG_FATAL | mLOG_ERROR | mLOG_WARN)) {
		fprintf(stderr, "[%s] ", mLogCategoryName(category));
		vfprintf(stderr, format, args);
		fputc('\n', stderr);
	}
}
static struct mLogger logger = { .log = log_stderr };

static int reply_err(const char *what) { printf("err %s\n", what); return 0; }

static int load(const char *rom, const char *save) {
	if (core) { core->deinit(core); core = NULL; }
	core = mCoreFind(rom);
	if (!core) return reply_err("no core for rom");
	if (!core->init(core)) return reply_err("core init");
	mCoreInitConfig(core, NULL);
	mCoreConfigSetDefaultIntValue(&core->config, "volume", 0);
	if (getenv("MGBA_HOST_IDLE")) mCoreConfigSetDefaultValue(&core->config, "idleOptimization", "detect");
	core->desiredVideoDimensions(core, &width, &height);
	free(video);
	video = calloc((size_t) width * height, BYTES_PER_PIXEL);
	core->setVideoBuffer(core, video, width);
	core->setAudioBufferSize(core, 2048);
	if (!mCoreLoadFile(core, rom)) return reply_err("load rom");
	struct VFile *vf = VFileOpen(save, O_CREAT | O_RDWR);
	if (!vf || !core->loadSave(core, vf)) return reply_err("load save");
	core->reset(core);
	frames = 0;
	printf("ok %ux%u\n", width, height);
	return 1;
}

static void drain_audio(void) {
	/* Nothing listens; keep the resampler buffers from filling. */
	for (int ch = 0; ch < 2; ++ch) {
		struct blip_t *b = core->getAudioChannel(core, ch);
		if (b) {
			short tmp[1024];
			while (blip_samples_avail(b) > 0) blip_read_samples(b, tmp, 512, 0);
		}
	}
}

int main(void) {
	char line[8192];
	setvbuf(stdout, NULL, _IOLBF, 0);
	mLogSetDefaultLogger(&logger);
	while (fgets(line, sizeof line, stdin)) {
		char cmd[32] = "", a[4096] = "", b[4096] = "";
		int n = sscanf(line, "%31s %4095s %4095s", cmd, a, b);
		if (n < 1) continue;
		if (!strcmp(cmd, "quit")) break;
		if (!strcmp(cmd, "load")) { if (n < 3) reply_err("usage"); else load(a, b); continue; }
		if (!core) { reply_err("nothing loaded"); continue; }
		if (!strcmp(cmd, "keys")) {
			core->setKeys(core, (uint32_t) strtoul(a, NULL, 0));
			puts("ok");
		} else if (!strcmp(cmd, "run")) {
			long count = strtol(a, NULL, 0);
			for (long i = 0; i < count; ++i) { core->runFrame(core); drain_audio(); ++frames; note_light(); }
			printf("ok %u\n", frames);
		} else if (!strcmp(cmd, "blind")) {
			/* blind N: draw one picture in N+1; 0 draws every one. The game runs the same either way. */
			((struct GBA *) core->board)->video.frameskip = atoi(a);
			puts("ok");
		} else if (!strcmp(cmd, "light")) {
			fputs("ok", stdout);
			for (unsigned i = 0; i < lights; ++i) printf(" %02x%02x%02x", light[i][0], light[i][1], light[i][2]);
			putchar('\n'); lights = 0;
		} else if (!strcmp(cmd, "frames")) {
			printf("ok %u\n", frames);
		} else if (!strcmp(cmd, "read")) {
			uint32_t addr = (uint32_t) strtoul(a, NULL, 0);
			long len = strtol(b, NULL, 0);
			if (len < 0 || len > 65536) { reply_err("length"); continue; }
			fputs("ok ", stdout);
			for (long i = 0; i < len; ++i) printf("%02x", core->rawRead8(core, addr + (uint32_t) i, -1) & 0xff);
			putchar('\n');
		} else if (!strcmp(cmd, "write")) {
			uint32_t addr = (uint32_t) strtoul(a, NULL, 0);
			size_t len = strlen(b) / 2;
			for (size_t i = 0; i < len; ++i) {
				unsigned v; sscanf(b + 2 * i, "%2x", &v);
				core->rawWrite8(core, addr + (uint32_t) i, -1, (uint8_t) v);
			}
			puts("ok");
		} else if (!strcmp(cmd, "frame")) {
			FILE *f = fopen(a, "wb");
			if (!f) { reply_err("open"); continue; }
			fprintf(f, "P6\n%u %u\n255\n", width, height);
			for (unsigned y = 0; y < height; ++y)
				for (unsigned x = 0; x < width; ++x) {
					color_t c = video[y * width + x];
#if BYTES_PER_PIXEL == 4
					unsigned char px[3] = { c & 0xff, (c >> 8) & 0xff, (c >> 16) & 0xff };
#else
					unsigned char px[3] = { M_R8(c), M_G8(c), M_B8(c) };
#endif
					fwrite(px, 1, 3, f);
				}
			fclose(f);
			puts("ok");
		} else if (!strcmp(cmd, "state_save") || !strcmp(cmd, "state_load")) {
			int saving = cmd[6] == 's';
			struct VFile *vf = VFileOpen(a, saving ? (O_CREAT | O_TRUNC | O_RDWR) : O_RDONLY);
			if (!vf) { reply_err("open"); continue; }
			bool ok = saving ? mCoreSaveStateNamed(core, vf, SAVESTATE_SAVEDATA | SAVESTATE_RTC | SAVESTATE_METADATA)
			                 : mCoreLoadStateNamed(core, vf, SAVESTATE_SAVEDATA | SAVESTATE_RTC);
			vf->close(vf);
			puts(ok ? "ok" : "err state");
		} else if (!strcmp(cmd, "save_dump")) {
			void *sram = NULL;
			size_t size = core->savedataClone(core, &sram);
			FILE *f = fopen(a, "wb");
			if (!f) { free(sram); reply_err("open"); continue; }
			fwrite(sram, 1, size, f);
			fclose(f);
			free(sram);
			printf("ok %zu\n", size);
		} else if (!strcmp(cmd, "reset")) {
			core->reset(core);
			frames = 0;
			puts("ok");
		} else {
			reply_err("unknown command");
		}
	}
	if (core) core->deinit(core);
	free(video);
	return 0;
}
