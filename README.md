<div align="center">

<img src="addon/script.fulldex-elec/resources/icon.png" alt="" width="112">

# FullDex for LibreELEC

**Play [Pokémon FullDex](https://github.com/mamesj/fulldex) on your TV, straight from Kodi.**<br>
Kodi closes while you play and comes back when you quit.

[![Latest release](https://img.shields.io/github/v/release/tobna/fulldex-elec?style=flat-square&label=release&color=c8201f)](https://github.com/tobna/fulldex-elec/releases/latest)
[![Build](https://img.shields.io/github/actions/workflow/status/tobna/fulldex-elec/build.yml?branch=main&style=flat-square&label=build)](https://github.com/tobna/fulldex-elec/actions/workflows/build.yml)
[![LibreELEC 12](https://img.shields.io/badge/LibreELEC-12-2b6cb0?style=flat-square&logo=kodi&logoColor=white)](https://libreelec.tv)
[![Raspberry Pi 5](https://img.shields.io/badge/Raspberry%20Pi-5-a22846?style=flat-square&logo=raspberrypi&logoColor=white)](https://www.raspberrypi.com/products/raspberry-pi-5/)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPL--3.0--or--later-555?style=flat-square)](LICENSE)

[Install](#install) · [Playing](#playing) · [Your saves](#your-saves) · [If a game is slow](docs/INSTALL.md#if-a-game-is-slow)

</div>

You need LibreELEC 12 on a Raspberry Pi 5, a keyboard or controller, and your own `.nds` and `.gba` files.
The add-on contains no games.

## Install

1. Download `repository.fulldex-elec-VERSION.zip` from the
   [latest release](https://github.com/tobna/fulldex-elec/releases/latest) and copy it to a USB stick or to the Pi's
   `downloads` folder.
2. In Kodi, open **Add-ons > Install from zip file** and pick the zip.
3. Open **Install from repository > FullDex for LibreELEC > Program add-ons > FullDex** and choose **Install**.
4. Copy your games to `/storage/.local/share/pokemon-ds-wide/roms` on the Pi.
5. Start **FullDex** from **Add-ons > Program add-ons**.

Kodi installs new versions by itself. Your games and saves stay. [docs/INSTALL.md](docs/INSTALL.md) explains each step,
how to install without the repository, and what to do if something goes wrong.

## Playing

Starting takes about 10 seconds. To get back to Kodi, press **Esc** (or **B** on a controller) in the game list and
choose **Quit**. If nothing happens, switch to the **All** tab first. The TV remote does not work inside FullDex.

FullDex ignores Kodi's volume and starts at 100%. You can lower it in FullDex under **Settings > Volume**.

|              | Keyboard     | Xbox controller |
| ------------ | ------------ | --------------- |
| Move         | arrow keys   | D-pad           |
| A / B        | X / Z        | A / B           |
| Pause menu   | Esc          | Start           |
| Fast forward | Left Shift   | right trigger   |

## Your saves

Saves are in `/storage/.local/share/pokemon-ds-wide/saves`. Updating or removing the add-on does not touch them, and
the add-on makes a backup before each start if a save has changed.

If you sync saves between devices, **name the game files the same everywhere** and quit FullDex before you play on
another device. [docs/SAVES.md](docs/SAVES.md) has the details.

## More

- [CHANGELOG.md](CHANGELOG.md): what is new in each version
- [docs/LOG.md](docs/LOG.md): how this was made to work, step by step
- [CLAUDE.md](CLAUDE.md): notes for working on the code

The add-on is licensed under the [GPL](LICENSE), version 3 or later, like FullDex, which its icon comes from. SDL2 has its
own licence, included in the zip.
