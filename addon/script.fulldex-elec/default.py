"""Kodi entry point: back up the saves, then hand the TV over to FullDex."""

import json
import platform
import subprocess
import tarfile
from datetime import datetime
from pathlib import Path

import xbmc
import xbmcaddon
import xbmcgui

from resources.lib import launcher

ADDON = xbmcaddon.Addon()
DATA_HOME = Path.home() / ".local" / "share"


def kodi_audio_device() -> str:
    """Ask Kodi for its audio output.

    Returns:
        Kodi's setting, such as ``ALSA:hdmi:CARD=vc4hdmi0,DEV=0|vc4-hdmi-0``, or an empty string.
    """
    request = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "Settings.GetSettingValue",
        "params": {"setting": "audiooutput.audiodevice"},
    }
    reply = json.loads(xbmc.executeJSONRPC(json.dumps(request)))
    return reply.get("result", {}).get("value", "")


def show_error(message_id: int, **details: str) -> None:
    """Log an error and show it in a dialog.

    Args:
        message_id: Number of the text in ``strings.po``.
        **details: Values for the placeholders in the text.
    """
    message = ADDON.getLocalizedString(message_id).format(**details)
    xbmc.log(f"[script.fulldex-elec] {message}", xbmc.LOGERROR)
    xbmcgui.Dialog().ok("FullDex", message)


def main() -> None:
    """Start FullDex. Kodi is stopped a moment later and started again when FullDex ends."""
    if platform.machine() != "aarch64":
        show_error(32011, machine=platform.machine())
        return

    try:
        saves_folder = launcher.find_folder(DATA_HOME / "pokemon-ds-wide", "saves")
        archive = launcher.back_up_saves(saves_folder, DATA_HOME / "fulldex-elec" / "save-backups", datetime.now())
    except (OSError, tarfile.TarError) as error:
        show_error(32013, error=str(error))
        return
    xbmc.log(f"[script.fulldex-elec] save backup: {archive or 'nothing new'}", xbmc.LOGINFO)

    addon_folder = Path(ADDON.getAddonInfo("path"))
    command = launcher.service_command(addon_folder, DATA_HOME, ADDON.getSetting("screen_mode"), kodi_audio_device())
    xbmcgui.Dialog().notification("FullDex", ADDON.getLocalizedString(32010), ADDON.getAddonInfo("icon"), 8000)
    started = subprocess.run(command, capture_output=True, text=True, check=False)
    if started.returncode != 0:
        show_error(32012, error=started.stderr.strip())


if __name__ == "__main__":
    main()
