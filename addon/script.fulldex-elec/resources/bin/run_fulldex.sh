#!/bin/sh
# usage: run_fulldex.sh APPIMAGE   (working directory: an empty folder that systemd removes afterwards)
#
# The AppImage is unpacked and the program started directly, so that systemd watches FullDex itself
# and not a wrapper. Otherwise Kodi could start while FullDex is still uploading a save.
appimage=$1
chmod +x "$appimage"    # Kodi does not keep the executable bit when it installs an add-on
"$appimage" --appimage-extract > /dev/null || exit 1

# FullDex takes these from the AppImage's own start: where to update itself, and its data folder.
export APPIMAGE="$appimage" APPIMAGE_EXTRACT_AND_RUN=1

# Without this, many GBA hacks show a white screen. FullDex starts even if it fails.
addon=$(cd "$(dirname "$0")/../.." && pwd)
PYTHONPATH=$addon python3 -m resources.lib.gba_list ./squashfs-root/usr/bin/pokemon-ds-wide

exec ./squashfs-root/usr/bin/pokemon-ds-wide
