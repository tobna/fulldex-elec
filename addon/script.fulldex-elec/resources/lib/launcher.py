"""Everything the add-on does that needs no Kodi modules, so that it can be tested on any computer."""

import hashlib
import re
import tarfile
from datetime import datetime
from pathlib import Path

UNIT_NAME = "fulldex"
APPIMAGE_NAME = "pokemon-ds-wide-pc-linux-aarch64.AppImage"
SAVE_BACKUPS_KEPT = 20


def find_display(drm_folder: Path = Path("/sys/class/drm")) -> tuple[int, int]:
    """Find the graphics card and HDMI port the TV is connected to.

    Args:
        drm_folder: Folder with one entry per connector, such as ``card1-HDMI-A-1``.

    Returns:
        The card number and the HDMI port number, counted from 1. Without a connected TV, the first port.
    """
    ports = []
    for connector in sorted(drm_folder.glob("card*-HDMI-A-*")):
        card, port = re.findall(r"\d+", connector.name)
        is_connected = (connector / "status").read_text().strip() == "connected"
        ports.append((not is_connected, int(card), int(port)))
    if not ports:
        return 1, 1
    _, card, port = min(ports)
    return card, port


def audio_environment(kodi_audio_device: str, hdmi_port: int) -> dict[str, str]:
    """Translate Kodi's audio output into SDL's settings, so that FullDex plays through the same one.

    Args:
        kodi_audio_device: Kodi's setting, such as ``ALSA:hdmi:CARD=vc4hdmi0,DEV=0|vc4-hdmi-0 (vc4hdmi0)``.
        hdmi_port: HDMI port of the TV, counted from 1. Used if Kodi's setting names no sound card.

    Returns:
        Environment variables for SDL.
    """
    if kodi_audio_device.startswith(("PULSE:", "PIPEWIRE:")):
        return {"SDL_AUDIODRIVER": "pulseaudio"}
    card = re.search(r"CARD=([^,|]+)", kodi_audio_device)
    card_name = card.group(1) if card else f"vc4hdmi{hdmi_port - 1}"
    return {"SDL_AUDIODRIVER": "alsa", "AUDIODEV": f"default:CARD={card_name}"}


def find_folder(data_folder: Path, name: str) -> Path:
    """Find one of FullDex's folders, which the player can move in FullDex's settings.

    Args:
        data_folder: FullDex's data folder, which contains ``settings.cfg``.
        name: ``saves`` or ``roms``.

    Returns:
        The folder. It may not exist yet.
    """
    settings_file = data_folder / "settings.cfg"
    if settings_file.exists():
        chosen = re.search(rf"^{name}_folder=(.+)$", settings_file.read_text(errors="replace"), re.MULTILINE)
        if chosen and Path(chosen.group(1).strip()).is_dir():
            return Path(chosen.group(1).strip())
    return data_folder / name


def first_tab_environment(data_folder: Path) -> dict[str, str]:
    """Open FullDex on its All tab until it has remembered a tab itself.

    FullDex 1.9.3 starts on the Home tab, which is empty until a game was played. Quit does nothing there.

    Args:
        data_folder: FullDex's data folder, which contains ``settings.cfg``.

    Returns:
        Environment variables for FullDex.
    """
    settings_file = data_folder / "settings.cfg"
    if settings_file.exists() and "launcher_tab2=" in settings_file.read_text(errors="replace"):
        return {}
    return {"SSR_LIST_TAB": "1"}


def back_up_saves(saves_folder: Path, backup_folder: Path, now: datetime) -> Path | None:
    """Pack all save files into a new archive, unless nothing changed since the newest one.

    Args:
        saves_folder: Folder with the ``.sav`` files.
        backup_folder: Folder for the archives. Only the newest ``SAVE_BACKUPS_KEPT`` stay.
        now: Time for the archive's name.

    Returns:
        The new archive, or None if there was nothing new to back up.
    """
    save_files = sorted(saves_folder.glob("*.sav"))
    if not save_files:
        return None
    digest = hashlib.sha256()
    for save_file in save_files:
        digest.update(save_file.name.encode() + b"\0" + hashlib.sha256(save_file.read_bytes()).digest())
    fingerprint = digest.hexdigest()[:12]

    backup_folder.mkdir(parents=True, exist_ok=True)
    archives = sorted(backup_folder.glob("saves-*.tar.gz"))
    if archives and archives[-1].name.endswith(f"-{fingerprint}.tar.gz"):
        return None

    archive = backup_folder / f"saves-{now:%Y%m%d-%H%M%S}-{fingerprint}.tar.gz"
    unfinished = archive.with_suffix(".tmp")
    with tarfile.open(unfinished, "w:gz") as packed:
        for save_file in save_files:
            packed.add(save_file, arcname=save_file.name)
    unfinished.rename(archive)
    for old_archive in [*archives, archive][:-SAVE_BACKUPS_KEPT]:
        old_archive.unlink()
    return archive


def service_command(addon_folder: Path, data_home: Path, screen_mode: str, kodi_audio_device: str) -> list[str]:
    """Build the command that starts FullDex as a temporary systemd service and brings Kodi back afterwards.

    Args:
        addon_folder: Installed add-on folder.
        data_home: Folder that contains FullDex's data folder ``pokemon-ds-wide``.
        screen_mode: Screen mode such as ``1920x1080@60``, or ``tv`` to keep the current one.
        kodi_audio_device: Kodi's audio output setting.

    Returns:
        The command and its arguments.
    """
    programs = addon_folder / "resources" / "bin"
    card, hdmi_port = find_display()
    properties = [
        "Description=Pokemon FullDex",
        # At shutdown, services stop in reverse order: the network stays up until the last save is uploaded.
        "After=network-online.target",
        "RuntimeDirectory=fulldex",
        "WorkingDirectory=/run/fulldex",
        f'ExecStartPre=/bin/sh "{programs}/stop_kodi.sh"',
        f'ExecStop=/bin/sh "{programs}/stop_fulldex.sh"',
        "ExecStopPost=/bin/sync",
        "ExecStopPost=/usr/bin/systemctl --no-block start kodi",
        "TimeoutStartSec=60",
        "TimeoutStopSec=45",
    ]
    environment = {
        "HOME": str(Path.home()),
        "XDG_DATA_HOME": str(data_home),
        "TMPDIR": "/run/fulldex",
        "SDL_VIDEODRIVER": "kmsdrm",
        "SDL_KMSDRM_DEVICE_INDEX": str(card),
        # SDL's default renderer, opengl, draws no shapes on LibreELEC's graphics driver: a black screen.
        "SDL_RENDER_DRIVER": "opengles2",
        # Our SDL build understands SDL_KMSDRM_MODE.
        "SDL_DYNAMIC_API": str(programs / "libSDL2-2.0.so.0"),
        **audio_environment(kodi_audio_device, hdmi_port),
        **first_tab_environment(data_home / "pokemon-ds-wide"),
    }
    if screen_mode != "tv":
        environment["SDL_KMSDRM_MODE"] = screen_mode
    return [
        "systemd-run",
        "--no-block",
        "--collect",
        f"--unit={UNIT_NAME}",
        *(f"--property={entry}" for entry in properties),
        *(f"--setenv={name}={value}" for name, value in environment.items()),
        "/bin/sh",
        str(programs / "run_fulldex.sh"),
        str(programs / APPIMAGE_NAME),
    ]
