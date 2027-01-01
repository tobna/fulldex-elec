# fulldex-elec

Kodi add-on that runs Pokémon FullDex on a Raspberry Pi 5 with LibreELEC 12.

## Layout

- `addon/script.fulldex-elec/`: the add-on. `default.py` talks to Kodi, `resources/lib/` has no Kodi imports.
- `addon/repository.fulldex-elec/`: the Kodi repository that installs and updates the add-on. It has its own version,
  raise it when its `addon.xml` changes.
- `addon/.../resources/bin/`: shell scripts that systemd runs. `build.sh` adds the AppImage and the SDL2 library.
- `sdl2/`: patch and container for our SDL2 build.
- `tools/`: test tools for the Pi (framebuffer screenshot, SDL drawing test, virtual keyboard and pad).
- `docs/LOG.md`: what was tried and found. Add to it while working.
- `dist/`: the finished zips, not in git.
- `handoff.md`: the state before this work, not in git. Its guesses about the black screen were wrong. See the log.

Build: `./build.sh`. Test: `uvx pytest tests`. Lint: `uvx ruff check addon tests tools`.

## GitHub

- `.github/workflows/build.yml` runs on every push to `main`: lint, tests with Kodi's Python 3.11, the build, and
  `tests/test_with_fulldex.py`, which starts the real FullDex from the zip on an arm64 machine. That test uses an empty
  file as a GBA game. Never add real games.
- Screen, sound, controllers and Kodi itself can only be tested on the Pi. Do that before a release.
- To release: raise the version in `addon.xml`, add the same version to `CHANGELOG.md`, push, then
  `git tag v1.0.6 && git push origin v1.0.6`. The workflow builds the zip and publishes it. It stops if tag, version and
  changelog do not match.
- A release also force-pushes the branch `repo`, which Kodi reads through `raw.githubusercontent.com`. It holds only the
  latest release's zips and `addons.xml`, made by `tools/kodi_repo.sh`. Never commit to it by hand. Kodi installs every
  release by itself, so test on the Pi before tagging.
- The repository is public. Keep personal data out of it, such as addresses, machine names and host keys.

## The Pi

- Its address, and which machine must never be touched, are in `CLAUDE.local.md`. That file is not in git. Without it, ask
  before connecting to anything. Always use strict host key checking.
- The Kodi setup must not be changed. Tests must not use the real saves in `/storage/.local/share/pokemon-ds-wide`.
- `timeout` and `rsync` are missing there. The system partition is read-only.
- Kodi's JSON-RPC answers on `127.0.0.1:9090` without a password, and `kodi-send -a BUILTIN` runs built-in commands.
  `GUI.GetProperties` with `currentwindow` and `currentcontrol`, and `XBMC.GetInfoLabels` with `Control.GetLabel(9)` for
  a dialog's text, are enough to operate Kodi's dialogs without screenshots. `sqlite3` is there to read
  `Addons33.db`, for example an add-on's origin.

## What must stay as it is, and why

- `SDL_RENDER_DRIVER=opengles2`: with SDL's default `opengl` the screen stays black on LibreELEC.
- Our SDL2 through `SDL_DYNAMIC_API`: only it knows `SDL_KMSDRM_MODE`. Without it FullDex always draws in the
  TV's mode, usually 4K.
- `stop_kodi.sh` puts `/run/libreelec/crashes.dat` aside: Kodi crashes at the end of every shutdown, and five crashes
  in 15 minutes make LibreELEC rename `/storage/.kodi` and reboot. **Never stop Kodi repeatedly without this script.**
- `run_fulldex.sh` unpacks the AppImage and uses `exec`: systemd must watch FullDex itself, or Kodi starts too early.
- `SSR_LIST_TAB=1` until `settings.cfg` has `launcher_tab2`: FullDex 1.9.3 cannot quit from its empty Home tab.
- `TimeoutStopSec=45`: FullDex may still be uploading a save.
- `<provides>` is `executable` only. As a game, Kodi opens its save-state dialog instead of starting the add-on.
- Raise the version for every zip you install: Kodi fails on a changed zip with the same name.
- Kodi drops the executable bit when it installs a zip. Scripts are started with `/bin/sh`.
- `resources/lib/gba_list.py`, run before each start: FullDex 1.9.3 puts its Game Boy patch `gold` on most GBA hacks,
  which then show a white screen. The choice is field 8 in `saves/gba-rom-list*.txt`. Games start with what
  `gba-rom-list.txt` says, so that file must be right too. Its hidden FullDex run sometimes crashes while closing, so
  it removes the crash note.
- No limit on the processor clock: it made battles slower and the Pi hardly cooler. What helps is in
  `docs/INSTALL.md`.
- To measure speed, start FullDex with `SSR_PERF=1` from a saved moment in a battle. Walking around is much lighter.
- FullDex 1.9.3's source is the tag `v1.9.3`. The `main` branch differed in important places.
