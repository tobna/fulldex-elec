# Installing FullDex on LibreELEC

You need a Raspberry Pi 5 with LibreELEC 12 (64-bit) and SSH or a USB stick to copy files. A Raspberry Pi 4 with an
older 32-bit LibreELEC does not work.

In the commands below, replace `PI` with the Pi's address, for example `192.168.1.50`. Kodi shows it under
**Settings > System information > Network**. SSH is switched on in the LibreELEC settings under **Services**.

## 1. Get the zip

Download `repository.fulldex-elec-VERSION.zip` from the [latest release](https://github.com/tobna/fulldex-elec/releases/latest). Do not unpack it. "Source code"
on the same page is not the add-on. With this Kodi repository, Kodi installs new versions of FullDex by itself.

To install without the repository, download `script.fulldex-elec-VERSION.zip` instead. You then install each new
version yourself.

You can also build it yourself, on a Linux PC with `podman`, `curl` and `zip`. Run `./build.sh`, and the zip is in
`dist/`. The first build takes a few minutes, because it prepares a compiler and builds SDL2.

## 2. Copy it to the Pi

```sh
scp script.fulldex-elec-VERSION.zip root@PI:/storage/downloads/
```

A USB stick works too.

## 3. Install it in Kodi

1. Open **Add-ons**, select the box icon at the top left, then **Install from zip file**.
2. If Kodi says that unknown sources are disabled, open **Settings** in that message and turn on **Unknown sources**.
3. Go to **Home folder > downloads** and pick the zip. For a USB stick, pick the stick.

Kodi reports when it is installed. If you picked the repository zip, now install FullDex from it:

4. Open **Add-ons**, the box icon, **Install from repository > FullDex for LibreELEC > Program add-ons > FullDex**, and
   choose **Install**.

Kodi looks for new versions when it starts and then once a day, and installs them by itself. Without the repository,
install a newer `script.fulldex-elec` zip the same way as the first, over the old one.

If FullDex was installed from a zip before, Kodi does not update it from the repository on its own. Install the
repository and then FullDex from it, as above. Kodi warns that the manually installed FullDex will be uninstalled and
replaced: choose **Yes**. If it asks whether to remove the add-on's data, choose **No** to keep its settings. Games and
saves stay either way. From then on Kodi updates it by itself.

## 4. Copy your games

```sh
ssh root@PI mkdir -p /storage/.local/share/pokemon-ds-wide/roms
scp *.nds *.gba root@PI:/storage/.local/share/pokemon-ds-wide/roms/
```

If you sync saves with other devices, use the same file names there. See [SAVES.md](SAVES.md).

## 5. Start it

Open **Add-ons > Program add-ons > FullDex**. For quick access, open the context menu on it (**C** on a keyboard) and
choose **Add to favourites**.

The add-on's settings offer other screen modes. 1080p is the default. 720p and 4K work too.

## If something goes wrong

| Problem | What to do |
| --- | --- |
| Kodi does not come back | `ssh root@PI systemctl stop fulldex`. It saves the game and starts Kodi again. |
| FullDex closes at once | `ssh root@PI journalctl -u fulldex` shows why it ended. |
| Something is wrong in a game | FullDex's log is `/storage/.local/share/pokemon-ds-wide/game.log`. |
| "Failed to install add-on from zip file" | Kodi remembers zips by name. If you replaced a zip with another one of the same name, restart Kodi or rename the file. |
| **Quit** only closes the question | FullDex 1.9.3 cannot quit from an empty Home tab. Switch to the **All** tab (**E**, or **RB** on a controller) and quit there. |
| It is too loud | Kodi's volume does not apply to FullDex. Lower **Volume** in FullDex's settings. |
| A game says "Not Playable" | FullDex only plays the main Pokémon games and ROM hacks of them, so not Mystery Dungeon, for example. |
| A GBA game stays white | Update the add-on to 1.0.5 or newer and start FullDex again. |
| No sound | FullDex uses the output chosen in Kodi under **Settings > System > Audio**. Check that Kodi itself has sound. |
| The controller does nothing | Connect it by USB cable to rule out Bluetooth. |
| It is too slow | See [If a game is slow](#if-a-game-is-slow). |

## If a game is slow

DS games such as Volt White 2 are heaviest in battles. In FullDex's graphics settings:

1. Set **3D Resolution** to **540P**.
2. Turn on **Lower Res When Busy**.
3. If that is not enough, choose **384P**. Sprites and text stay as sharp as before.

Without a heatsink or fan, the Pi gets too hot in these games and slows itself down. The official Active Cooler for the
Raspberry Pi 5 is made for this.

## Removing it

Uninstall the add-on in Kodi. Games, saves and save backups stay on the Pi. To delete those too, **including all your
saves**, remove `/storage/.local/share/pokemon-ds-wide` and `/storage/.local/share/fulldex-elec`.
