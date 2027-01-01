"""Tests for the parts of the add-on that run without Kodi: uvx pytest tests"""

import sys
import tarfile
from datetime import datetime, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "addon" / "script.fulldex-elec"))

from resources.lib import launcher

START = datetime(2026, 12, 31, 12, 0, 0)


@pytest.mark.parametrize(
    ("kodi_device", "expected"),
    [
        (
            "ALSA:hdmi:CARD=vc4hdmi0,DEV=0|vc4-hdmi-0 (vc4hdmi0)",
            {"SDL_AUDIODRIVER": "alsa", "AUDIODEV": "default:CARD=vc4hdmi0"},
        ),
        ("ALSA:sysdefault:CARD=DAC|USB DAC", {"SDL_AUDIODRIVER": "alsa", "AUDIODEV": "default:CARD=DAC"}),
        ("ALSA:default|Default", {"SDL_AUDIODRIVER": "alsa", "AUDIODEV": "default:CARD=vc4hdmi1"}),
        ("PULSE:Default|Default", {"SDL_AUDIODRIVER": "pulseaudio"}),
    ],
)
def test_audio_follows_kodi(kodi_device: str, expected: dict[str, str]) -> None:
    assert launcher.audio_environment(kodi_device, hdmi_port=2) == expected


@pytest.mark.parametrize(
    ("states", "expected"),
    [
        ({"card1-HDMI-A-1": "connected", "card1-HDMI-A-2": "disconnected"}, (1, 1)),
        ({"card0-HDMI-A-1": "disconnected", "card0-HDMI-A-2": "connected"}, (0, 2)),
        ({"card1-HDMI-A-1": "disconnected", "card1-HDMI-A-2": "disconnected"}, (1, 1)),
        ({}, (1, 1)),
    ],
)
def test_display_with_the_tv_is_found(tmp_path: Path, states: dict[str, str], expected: tuple[int, int]) -> None:
    for connector, state in states.items():
        (tmp_path / connector).mkdir()
        (tmp_path / connector / "status").write_text(f"{state}\n")
    assert launcher.find_display(tmp_path) == expected


def test_backup_is_made_only_after_a_change(tmp_path: Path) -> None:
    saves, backups = tmp_path / "saves", tmp_path / "backups"
    saves.mkdir()
    assert launcher.back_up_saves(saves, backups, START) is None

    (saves / "emerald.sav").write_bytes(b"one badge")
    first = launcher.back_up_saves(saves, backups, START)
    assert first is not None
    assert launcher.back_up_saves(saves, backups, START + timedelta(hours=1)) is None

    (saves / "emerald.sav").write_bytes(b"two badges")
    second = launcher.back_up_saves(saves, backups, START + timedelta(hours=2))
    assert second is not None
    with tarfile.open(first) as packed:
        restored = packed.extractfile("emerald.sav")
        assert restored is not None
        assert restored.read() == b"one badge"


def test_only_the_newest_backups_are_kept(tmp_path: Path) -> None:
    saves, backups = tmp_path / "saves", tmp_path / "backups"
    saves.mkdir()
    for hour in range(launcher.SAVE_BACKUPS_KEPT + 3):
        (saves / "emerald.sav").write_bytes(f"hour {hour}".encode())
        newest = launcher.back_up_saves(saves, backups, START + timedelta(hours=hour))
    archives = sorted(backups.iterdir())
    assert len(archives) == launcher.SAVE_BACKUPS_KEPT
    assert archives[-1] == newest


def test_moved_saves_folder_is_followed(tmp_path: Path) -> None:
    assert launcher.find_folder(tmp_path, "saves") == tmp_path / "saves"
    moved = tmp_path / "elsewhere"
    (tmp_path / "settings.cfg").write_text(f"view=merged\nsaves_folder={moved}\n")
    assert launcher.find_folder(tmp_path, "saves") == tmp_path / "saves"
    moved.mkdir()
    assert launcher.find_folder(tmp_path, "saves") == moved


def test_first_start_avoids_the_empty_home_tab(tmp_path: Path) -> None:
    assert launcher.first_tab_environment(tmp_path) == {"SSR_LIST_TAB": "1"}
    settings_file = tmp_path / "settings.cfg"
    settings_file.write_text("folders_layout=tidy\n")
    assert launcher.first_tab_environment(tmp_path) == {"SSR_LIST_TAB": "1"}
    settings_file.write_text("folders_layout=tidy\nlauncher_tab2=0\n")
    assert launcher.first_tab_environment(tmp_path) == {}


def test_service_brings_kodi_back_and_gives_saves_time() -> None:
    command = launcher.service_command(Path("/addon"), Path("/data"), "1920x1080@60", "")
    assert "--property=ExecStopPost=/usr/bin/systemctl --no-block start kodi" in command
    assert "--property=TimeoutStopSec=45" in command
    assert "--setenv=SDL_RENDER_DRIVER=opengles2" in command
    assert "--setenv=SDL_KMSDRM_MODE=1920x1080@60" in command
    assert not any("SDL_KMSDRM_MODE" in part for part in launcher.service_command(Path("/a"), Path("/d"), "tv", ""))
