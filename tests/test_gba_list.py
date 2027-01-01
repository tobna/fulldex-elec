"""Tests for the repair of FullDex's GBA list."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "addon" / "script.fulldex-elec"))

from resources.lib import gba_list


def list_line(game: Path, patch: str) -> str:
    """Build a line as FullDex writes it.

    Args:
        game: The game file.
        patch: Name of the widescreen patch FullDex chose.

    Returns:
        13 fields separated by tabs.
    """
    stamp = f"{game}|{game.stat().st_size}|{int(game.stat().st_mtime)}"
    return "\t".join([stamp, str(game), "", game.name, "key", "NAME", "sha1", patch, "", "FF8A3A30", "0", "0", "6-0"])


def test_only_the_wrong_patch_is_cleared(tmp_path: Path) -> None:
    games = {"gaia.gba": "gold", "unbound.gba": "unbound", "gold.gbc": "gold"}
    for name in games:
        (tmp_path / name).write_bytes(b"game")
    lines = [list_line(tmp_path / name, patch) for name, patch in games.items()]
    (tmp_path / "gba-rom-list-1.txt").write_text("\n".join(lines[:2]) + "\n")
    (tmp_path / "gba-rom-list-2.txt").write_text(lines[2] + "\n")

    assert gba_list.repair_lists(tmp_path) == 2
    playing = (tmp_path / "gba-rom-list.txt").read_text().splitlines()
    assert {line.split("\t")[3]: line.split("\t")[7] for line in playing} == {
        "gaia.gba": "",
        "unbound.gba": "unbound",
        "gold.gbc": "gold",
    }
    assert gba_list.repair_lists(tmp_path) == 0


def test_nothing_is_written_without_a_list(tmp_path: Path) -> None:
    assert gba_list.repair_lists(tmp_path) == 0
    assert list(tmp_path.iterdir()) == []


def test_new_and_changed_games_are_noticed(tmp_path: Path) -> None:
    game = tmp_path / "gaia.GBA"
    assert not gba_list.has_unlisted_games(tmp_path, tmp_path)
    game.write_bytes(b"game")
    assert gba_list.has_unlisted_games(tmp_path, tmp_path)
    (tmp_path / "gba-rom-list-1.txt").write_text(list_line(game, "gold") + "\n")
    assert not gba_list.has_unlisted_games(tmp_path, tmp_path)
    game.write_bytes(b"newer version")
    assert gba_list.has_unlisted_games(tmp_path, tmp_path)


@pytest.mark.parametrize("earlier_note", [None, "a real crash"])
def test_hidden_run_leaves_no_crash_note(tmp_path: Path, earlier_note: str | None) -> None:
    crash_note = tmp_path / "crash.txt"
    if earlier_note is not None:
        crash_note.write_text(earlier_note)
    program = tmp_path / "fulldex"
    program.write_text(
        f'#!/bin/sh\necho "$SDL_VIDEODRIVER" > "{tmp_path}/ran"\necho crashed > "{crash_note}"\nexit 139\n'
    )
    program.chmod(0o755)

    gba_list.list_games(program, crash_note)

    assert (tmp_path / "ran").read_text() == "dummy\n"
    assert (crash_note.read_text() if crash_note.exists() else None) == earlier_note
