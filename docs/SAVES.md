# Save files and syncing

This is based on the source code of FullDex 1.9.3 (`cloud_saves.cpp`, `cloud_autosync.cpp` and `main.cpp`).

## Rules for playing on several devices

1. **Give each game file the same name on every device.** For ROM hacks and many GBA games, FullDex names the save
   after the game file. `Pokemon Gaia.gba` and `Pokemon_Gaia_v3.2.gba` therefore get two separate saves.
2. **Quit the game before you continue elsewhere.** The save is uploaded shortly after you save in the game, and once
   more when you quit.
3. **Use FullDex 1.9.3 or newer on every device.** It checks whether a save has changed before it resumes where you
   left off. The older source code we compared did not have this check.
4. **Save inside the game.** Automatic save states stay on the device where they were made. Only in-game saves are synced.
5. **Let only one thing sync the save folder.** Do not combine FullDex's cloud saves with Syncthing or Nextcloud on
   the same `saves` folder.

Set up syncing in FullDex under **Hub**. It supports Google Drive and WebDAV, which includes Nextcloud. Google sign-in
shows a code that you enter on your phone.

## How FullDex decides

FullDex compares the contents of the saves, so a wrong clock cannot make it pick the wrong one. Before a game starts:

| Changed since the last sync | What happens |
| --- | --- |
| Only the save in the cloud | It is downloaded. The local one is first copied to `saves/backups`. |
| Only the save on this device | It is uploaded. |
| Both | Nothing is overwritten. You choose which one to keep in the Hub. |
| Cloud not reachable | You play with the local save, and it is synced next time. |

The last case can lead to the third one: if you play offline on two devices, you have to choose.

## What the add-on does to protect saves

- It asks FullDex to quit and waits up to 45 seconds. FullDex can need 12 seconds or more to upload the last save.
- Kodi starts only after FullDex has really ended.
- When the Pi shuts down, the network stays up until FullDex has finished.
- Before each start, it packs all saves into `/storage/.local/share/fulldex-elec/save-backups` if any of them changed.
  The newest 20 archives are kept.
- It never changes, moves or deletes a save.

Pulling the plug while a game is running can still lose what you did since the last in-game save.

## Restoring a backup

Quit FullDex first. This lists the backups, then restores one save from the newest:

```sh
cd /storage/.local/share/fulldex-elec/save-backups
ls
tar xzf "$(ls | tail -1)" -C /storage/.local/share/pokemon-ds-wide/saves NAME.sav
```

If you use cloud saves, FullDex sees the restored save as a change on this device and uploads it at the next start.

## Bringing saves over from Kodi

Kodi keeps two kinds of saves for its own GBA emulator:

- **Ordinary saves** end in `.gba.sav`. Copy them into FullDex's `saves` folder under the name FullDex uses: the game's
  file name in lower case, with a `-` for everything that is not a letter or digit. `Pokemon_Gaia_v3.2.gba.sav` becomes
  `pokemon-gaia-v3-2.sav`. Quit FullDex first, and do not replace a save you still need.
- **Save states** are in a folder per game and are named after a date. You only need them if you did not save in the
  game before you quit.

A save state made with the mGBA emulator can be turned into an ordinary save. This worked with Pokémon Gaia:

1. Take the mGBA state out of Kodi's file. It starts 16 bytes before the game's title (`POKEMON FIRE`, for example), and
   the 4 bytes before it hold its length.
2. Store it as `NAME.ss` in FullDex's `states` folder, with the same name as the save.
3. Start the game, press **F8** to load the state, and save in the game.

States from VBA-M, the other emulator found in our files, do not work this way.
