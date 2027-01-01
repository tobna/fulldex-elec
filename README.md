# FullDex for LibreELEC

A Kodi add-on that starts [Pokémon FullDex](https://github.com/mamesj/fulldex) on a Raspberry Pi 5 with LibreELEC.
Kodi closes while you play and comes back when you quit.

You need LibreELEC 12 on a Raspberry Pi 5, a keyboard or controller, and your own `.nds` and `.gba` files.
The add-on contains no games.

## Install

1. Download `script.fulldex-elec-VERSION.zip` from the [latest release](https://github.com/tobna/fulldex-elec/releases/latest) and copy it to a USB stick or
   to the Pi's `downloads` folder.
2. In Kodi, open **Add-ons > Install from zip file** and pick the zip.
3. Copy your games to `/storage/.local/share/pokemon-ds-wide/roms` on the Pi.
4. Start **FullDex** from **Add-ons > Program add-ons**.

[docs/INSTALL.md](docs/INSTALL.md) explains each step and what to do if something goes wrong. To update, install the zip
of a newer release over the old one. Your games and saves stay.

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

The add-on is licensed under GPL-3.0-or-later, like FullDex. SDL2 has its own licence, included in the zip.
