"""Start the real FullDex, without a screen, the way systemd does on the Pi.

Needs a Linux machine with the Pi's processor type, arm64, and the unpacked zip:
FULLDEX_ADDON=/path/to/script.fulldex-elec uvx pytest tests/test_with_fulldex.py
"""

import os
import subprocess
from pathlib import Path

import pytest

ADDON = os.environ.get("FULLDEX_ADDON")
PATCH_FIELD = 7


def write_empty_gba_game(path: Path) -> None:
    """Write a file with a GBA header and nothing else. FullDex 1.9.3 puts its Game Boy patch on it.

    Args:
        path: File to create.
    """
    game = bytearray(16 * 2**20)
    game[0xA0:0xB3] = b"POKEMON FIREBPRE01\x96"
    path.write_bytes(game)


@pytest.mark.skipif(ADDON is None, reason="FULLDEX_ADDON is not set")
def test_fulldex_starts_and_its_gba_list_is_repaired(tmp_path: Path) -> None:
    programs = Path(str(ADDON)) / "resources" / "bin"
    data_folder = tmp_path / "data" / "pokemon-ds-wide"
    working_folder = tmp_path / "run"
    for folder in (data_folder / "roms", data_folder / "saves", working_folder):
        folder.mkdir(parents=True)
    write_empty_gba_game(data_folder / "roms" / "empty.gba")
    environment = os.environ | {
        "HOME": str(tmp_path),
        "XDG_DATA_HOME": str(tmp_path / "data"),
        "TMPDIR": str(working_folder),
        "SDL_DYNAMIC_API": str(programs / "libSDL2-2.0.so.0"),
        "SDL_VIDEODRIVER": "dummy",
        "SDL_AUDIODRIVER": "dummy",
        "SDL_RENDER_DRIVER": "software",
        # FullDex closes itself after saving a picture of its game list.
        "SSR_LIST_SHOT": str(tmp_path / "list.bmp"),
    }

    command = ["/bin/sh", programs / "run_fulldex.sh", programs / "pokemon-ds-wide-pc-linux-aarch64.AppImage"]
    finished = subprocess.run(
        command, cwd=working_folder, env=environment, capture_output=True, text=True, timeout=120, check=False
    )

    output = finished.stdout + finished.stderr
    assert (tmp_path / "list.bmp").exists(), output
    assert "GBA lists repaired: 2" in output
    log = (data_folder / "game.log").read_text(errors="replace")
    assert "SDL Dynamic API Failure" not in output + log
    lists = sorted((data_folder / "saves").glob("gba-rom-list*.txt"))
    assert "gba-rom-list.txt" in [path.name for path in lists]
    assert {path.read_text().split("\t")[PATCH_FIELD] for path in lists} == {""}
