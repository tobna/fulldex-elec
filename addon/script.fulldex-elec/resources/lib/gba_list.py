"""Keep FullDex 1.9.3 from breaking GBA ROM hacks with a patch meant for the Game Boy game Pokemon Gold.

That patch has no list of what a game must contain, so FullDex takes it as fitting every hack no other patch fits.
The game then shows a white screen. FullDex remembers its choice in ``gba-rom-list*.txt``, where it can be cleared.

Usage, in the add-on's folder and with FullDex's environment: python3 -m resources.lib.gba_list FULLDEX_PROGRAM
"""

import os
import subprocess
import sys
import tempfile
from pathlib import Path

from resources.lib.launcher import find_folder

WRONG_PATCH = "gold"
FIELD_COUNT = 13
STAMP, FILE_NAME, PATCH = 0, 3, 7
# FullDex shows its game list from one file per games folder, but starts a game with what this file says.
LIST_FOR_PLAYING = "gba-rom-list.txt"


def clear_wrong_patch(line: str) -> str:
    """Remove the wrong patch from one line of FullDex's list.

    Args:
        line: One game, as 13 fields separated by tabs.

    Returns:
        The line, without the patch if the game is a GBA game that was given the Game Boy one.
    """
    fields = line.split("\t")
    is_gba_game = len(fields) == FIELD_COUNT and not fields[FILE_NAME].lower().endswith((".gb", ".gbc"))
    if is_gba_game and fields[PATCH] == WRONG_PATCH:
        fields[PATCH] = ""
    return "\t".join(fields)


def repair_lists(saves_folder: Path) -> int:
    """Clear the wrong patch in all lists, and put every game into the list FullDex uses for playing.

    Args:
        saves_folder: FullDex's save folder, which contains the lists.

    Returns:
        Number of lists that were changed.
    """
    contents = {path: path.read_text() for path in sorted(saves_folder.glob("gba-rom-list*.txt"))}
    repaired = {path: [clear_wrong_patch(line) for line in text.splitlines()] for path, text in contents.items()}
    games = {line.split("\t")[STAMP]: line for lines in repaired.values() for line in lines}
    if games:
        repaired[saves_folder / LIST_FOR_PLAYING] = list(games.values())

    changed = 0
    for path, lines in repaired.items():
        text = "".join(f"{line}\n" for line in lines)
        if text != contents.get(path):
            unfinished = path.with_suffix(".tmp")
            unfinished.write_text(text)
            unfinished.replace(path)
            changed += 1
    return changed


def has_unlisted_games(games_folder: Path, saves_folder: Path) -> bool:
    """Check for GBA games that FullDex has not looked at yet.

    Args:
        games_folder: Folder with the ``.gba`` files.
        saves_folder: FullDex's save folder, which contains the lists.

    Returns:
        Whether a file is new or has changed since FullDex listed it.
    """
    listed = {
        line.split("\t")[STAMP]
        for path in saves_folder.glob("gba-rom-list*.txt")
        for line in path.read_text().splitlines()
    }
    games = (path for path in games_folder.glob("*") if path.suffix.lower() == ".gba")
    return any(f"{game}|{game.stat().st_size}|{int(game.stat().st_mtime)}" not in listed for game in games)


def list_games(program: Path, crash_note: Path) -> None:
    """Let FullDex list new games without showing anything, as it would do at its next start.

    Args:
        program: FullDex's program file.
        crash_note: File FullDex writes when it crashes, and reports at the next start.
    """
    earlier_note = crash_note.read_bytes() if crash_note.exists() else None
    with tempfile.TemporaryDirectory() as folder:
        invisible = {
            "SDL_VIDEODRIVER": "dummy",
            "SDL_AUDIODRIVER": "dummy",
            "SDL_RENDER_DRIVER": "software",
            # FullDex closes itself after saving a picture of its list.
            "SSR_LIST_SHOT": f"{folder}/list.bmp",
        }
        subprocess.run([program], env=os.environ | invisible, capture_output=True, timeout=40, check=False)
    # It sometimes crashes while closing, after the list is written. The player should not be told about that.
    if earlier_note is None:
        crash_note.unlink(missing_ok=True)
    else:
        crash_note.write_bytes(earlier_note)


def main() -> None:
    """List new games, then clear the wrong patch."""
    data_folder = Path(os.environ["XDG_DATA_HOME"]) / "pokemon-ds-wide"
    saves_folder = find_folder(data_folder, "saves")
    if has_unlisted_games(find_folder(data_folder, "roms"), saves_folder):
        list_games(Path(sys.argv[1]), data_folder / "crash.txt")
    print(f"GBA lists repaired: {repair_lists(saves_folder)}")


if __name__ == "__main__":
    main()
