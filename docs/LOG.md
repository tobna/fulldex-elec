# Work log

What was done, in order, with the result of each step. Times are local, on 31 December 2026.

## 1. Connecting to the Pi (11:27)

- The Pi's hostname sometimes reached another machine with a **different host key**. ssh refused, so nothing was sent to
  it.
- Fix: connect to the address instead of the name, and keep strict host key checking.
- Confirmed: Raspberry Pi 5 Model B, LibreELEC 12.2.1, `RPi5.aarch64`, Kodi running.

## 2. State before any change (11:30)

- The AppImage on the Pi matches the official 1.9.3 release (sha256 `bf16f71d…`).
- The TV runs at 3840x2160, 60 Hz. Kodi draws 1920x1080 and the display hardware scales it up.
- Kodi also outputs `RGB`, so the output format is not the reason for the black screen.
- Kodi plays sound through `hdmi:CARD=vc4hdmi0`.
- Checksums of Kodi's settings files were recorded, to prove later that nothing changed.
- Inside the AppImage, `AppRun` is a link to `usr/bin/pokemon-ds-wide`, and `libSDL2-2.0.so.0` lies beside it.

## 3. Test setup (11:31)

FullDex runs as a temporary systemd unit (`systemd-run`) that ends itself and always starts Kodi again, even if
the ssh connection drops. Tests use the unpacked program in `/storage/fulldex/app`, which keeps its own saves
and settings. The real saves in `/storage/.local/share/pokemon-ds-wide` are never used for tests.

## 4. Kodi crashes when it is stopped (11:33)

Found by looking at why Kodi was listed as `failed` after the first test:

- Kodi 21 segfaults at the very end of its shutdown (`CLibInputHandler::~CLibInputHandler`), after its settings
  are saved. Seven crash logs from 30 December exist too.
- LibreELEC counts these crashes in `/run/libreelec/crashes.dat`. **Five within 15 minutes activate safe mode, which
  renames `/storage/.kodi` to `.kodi.FAILED` and reboots.** Starting FullDex five times would be enough.
- Writing and analysing the core dump makes each stop take about 29 seconds.

Fix, in the script that stops Kodi: put the counter aside during this deliberate stop and restore it afterwards, and
turn the core dump off for that one process. Stopping now takes about 9 seconds and the counter stays unchanged.
Real crashes still count.

## 5. The black screen (11:31 to 11:37)

| Test | Result |
| --- | --- |
| Original start | Page flips succeed and the framebuffer changes, so "only the first frame is shown" is wrong |
| Newer SDL2, opaque framebuffer (`XR24`), 1080p | Still black, so "transparent picture" is wrong |
| Small SDL test program, `opengl` renderer | Background is drawn, **shapes are missing** |
| Same program, `opengles2` renderer | Everything is drawn, 59.5 fps |
| FullDex with `SDL_RENDER_DRIVER=opengles2` | **Picture on the TV** |

**Cause: SDL picks its `opengl` renderer, which draws no shapes on LibreELEC's graphics driver.**
**Fix: `SDL_RENDER_DRIVER=opengles2`.**

## 6. Own SDL2 build (11:32 to 11:34)

SDL's KMSDRM driver has no way to choose a screen mode, so FullDex would draw in 4K. `sdl2/kmsdrm-mode.patch` adds
`SDL_KMSDRM_MODE=1920x1080@60`. The previous mode is restored at the end. The library is cross-compiled in a
Debian 12 container, needs only glibc 2.34, and is used through `SDL_DYNAMIC_API`, so FullDex itself stays unmodified.

## 7. Playing (11:38 to 11:42)

- A virtual keyboard on the Pi (`tools/session.py`) operates FullDex, and `tools/fbgrab.c` saves the picture.
- Volt White 2 Redux starts, takes input and reaches the intro. One picture per screen refresh (17.0 ms on average),
  about 0.5 of 4 CPU cores, 67 °C. The HDMI sound device is running.
- `WORLD ON GPU` is not possible on the Pi 5 (needs OpenGL 3.3 or newer). FullDex notices this by itself.
- When asked to stop, FullDex writes the save, runs its cloud step and ends cleanly.

## 8. Save files and cloud sync (11:39)

Read in FullDex's source, because the launcher must not cause sync problems. The rules that follow from it are in
[SAVES.md](SAVES.md).

## 9. The add-on (11:46 to 11:57)

`default.py` backs up the saves and starts the systemd unit `fulldex`, which stops Kodi, runs FullDex and starts Kodi
again. Everything was installed through Kodi's own **Install from zip file**. Problems on the way:

| Problem | Cause | Fix |
| --- | --- | --- |
| Under **Games**, Enter opened a save-state dialog | Kodi treats a `game` add-on like a ROM | List it as a program only |
| A corrected zip failed to install | Same file name as the zip installed before. Kodi probably still had the old one in memory | New version number for each zip |
| **Quit** did nothing | On an empty Home tab, FullDex 1.9.3 closes the question and ignores the answer (`dialogAct` in `pc_launcher.cpp`) | `SSR_LIST_TAB=1` opens the All tab until FullDex has remembered a tab |

## 10. Tests of the add-on (11:51 to 12:02)

Started from **Program add-ons**: FullDex runs after about 9 seconds, and Kodi is back about 3 seconds after **Quit**.

These ran with a separate test profile, started with the add-on's own code (version 1.0.2):

| Test | Result |
| --- | --- |
| Save backup | Archive written, contains the save |
| GBA game (Ultra Violet) | 60 pictures a second, sound device running, about one CPU core, 74 °C |
| Stopped from outside during the GBA game | Resume state written, Kodi back after 4 seconds |
| DS game (Volt White 2 Redux, intro) in 720p | 17.0 ms per picture, 5 of 300 shown late |
| Same in 4K | 17.0 ms per picture, 10 of 300 shown late |

The trip from Kodi to FullDex and back was repeated with version 1.0.3.

Afterwards LibreELEC's crash counter was unchanged and no failed units were left. Kodi's settings differed only in
the uptime counter and the volume, which was changed by hand. The real saves and games were unchanged.
A build from only the files in git gives the same zip contents.

## 11. White screen in GBA hacks (12:28 to 13:15)

Found on a laptop with FullDex 1.9.3 while importing saves from Kodi. 9 of 12 GBA games showed only a white screen, with
and without a save.

- **Cause:** FullDex looks for a widescreen patch that fits each game. Its patch for the Game Boy game Pokémon Gold
  has no list of conditions (`embed_patches.py`: "no safety list"), so it "fits" every hack that no earlier patch
  fits.
- **Fix (1.0.4):** `gba_list.py` clears that choice in FullDex's lists before each start. For new games it first lets
  FullDex list them invisibly. Those games then run without widescreen.
- **Laptop:** with the lists repaired, all 9 games start, and so do Unbound and Saiph 2.
- **Pi:** the repair worked on a test profile, in 1.7 seconds with new games and 0.06 seconds without.

Kodi's save states were compared with its ordinary saves. The save inside each mGBA state was identical to the ordinary
one, and most states were only seconds ahead. How to convert a state is in [SAVES.md](SAVES.md).

## 12. Volt White 2 is slow (31 December, and 1 January 10:15 to 10:33)

The Pi has no heatsink or fan. While playing in 720p it was at 84 to 85 °C and lowered its clock from 2.4 GHz to as
little as 1.5 GHz. The processor draws the 3D world, because the graphics chip cannot (see section 7).

Walking around is fine. Battles are the problem: FullDex draws their scene 60 times a second, and when a picture is
late, the game itself slows down. Measured with a copy of the save, always from the same moment in a double battle,
16.7 ms being the limit:

| 3D resolution | Lower res when busy | Time per picture | Late pictures |
| --- | --- | --- | --- |
| 720p | off | 22.7 ms | 300 of 300 |
| 540p | off | 17.4 to 17.8 ms | 167 of 600 |
| 540p | on (went down to 432 lines) | 16.7 to 16.9 ms | 19 of 600 |
| 384p | off | 16.7 ms | 6 of 600 |

In a round of attacks at 540p, 100 of 1498 pictures were late with the setting off and 33 with it on.

**Result: 540p with Lower res when busy.** Not worth it: hiding the party display (no difference), and limiting the
processor to 1.8 GHz (battles in 720p about 17% slower, and only about 1 °C cooler). The add-on therefore leaves the
clock alone.

## 13. The add-on 1.0.4 and 1.0.5 on the Pi (1 January, 10:24 to 10:33)

Installed through Kodi and started from Kodi, with the test profile as the home folder and the wrong patch put back on 9
games.

- All 9 were repaired, in both versions. Gaia (1.0.4) ran at 60 pictures a second and loaded the save that came from
  Kodi. Sovereign of the Skies (1.0.5) started too.
- **Found in 1.0.4:** after a start with new games, FullDex said it had closed unexpectedly. The hidden run that lists
  new games had crashed while closing, after writing the list. This happened once and not in 26 repeats, so the cause
  is not known. Possibly the update check is still running at that point. 1.0.5 removes the crash note of that run and
  keeps an older, real one.
- Kodi was back 3 seconds after **Quit**, and 5 seconds after a stop from outside. The crash counter, Kodi's settings,
  the real saves and the games were unchanged.

Right after a start, `guisettings.xml` has `default` as the screensaver for a few seconds. Kodi does that itself.

## 14. Pipeline and first release on GitHub (1 January, 10:34 to 10:55)

- An empty 16 MB file with a GBA header also gets FullDex's wrong patch. So the repair can be tested with the real FullDex
  and without a game.
- That test first failed on GitHub's arm64 machine, because FullDex needs `libEGL.so.1`. LibreELEC has it. The pipeline
  now installs it.
- Release 1.0.5: the zip built by GitHub has the same contents as the one tested on the Pi, including the SDL2 library.
- Kodi's add-on check failed once, on a commit that did not touch the add-on. It downloads the add-on list of every Kodi
  version from `mirrors.kodi.tv`, which answers 429 to quick repeated downloads. The step now tries three times.
- Kodi's official repository would most likely refuse the add-on: it bundles programs, stops Kodi, and carries
  Nintendo's name. So the add-on has its own Kodi repository, `repository.fulldex-elec`. Each release puts its zips and
  an `addons.xml` on the branch `repo`, and Kodi reads them from `raw.githubusercontent.com`. GitHub Pages would need a
  setting in the repository, and release download links do not fit the paths Kodi expects.
- Kodi 21 gives an add-on installed from a zip an empty origin and then only looks for its updates in the official
  repositories (`CAddonRepos::DoAddonUpdateCheck`). So an existing zip install must be installed once from the
  repository. After that its origin is the repository, and updates come by themselves.
- On the Pi (1 January, 16:37 to 16:41), through Kodi's own dialogs: **Install from zip file** installed the repository.
  Kodi read its list only when it was opened under **Install from repository**. Before that, FullDex's info dialog
  offered no other version. There, **Install** warned that the manually installed 1.0.5 would be uninstalled and
  replaced. After **Yes**, 1.0.6 was installed with the repository as its origin. Kodi asks whether to remove the
  add-on's data only if it has any. The uninstall also removed `script.module.xbmcswift2`, a module no installed add-on
  needed. Kodi does that on every uninstall.

## Not tested

- Cloud sync between two devices. Uploading a save from the Pi to Google Drive worked
- FullDex updating itself. It would replace the AppImage inside the add-on
- Whether the sound is good. Only the running sound device was checked
- Speed with a heatsink or fan
