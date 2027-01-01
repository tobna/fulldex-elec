"""Tests for tools/kodi_repo.sh, which lays out the Kodi repository on the branch repo."""

import hashlib
import subprocess
import xml.etree.ElementTree as ElementTree
import zipfile
from pathlib import Path

ROOT = Path(__file__).parents[1]
ADDON_IDS = ("script.fulldex-elec", "repository.fulldex-elec")


def zip_addon(addon_folder: Path, destination: Path) -> Path:
    """Zip an add-on's addon.xml and images like build.sh does, but without the large programs.

    Args:
        addon_folder: Folder of the add-on, named after its id.
        destination: Folder for the zip.

    Returns:
        Path of the zip, destination/ID-VERSION.zip.
    """
    version = ElementTree.parse(addon_folder / "addon.xml").getroot().get("version")
    archive = destination / f"{addon_folder.name}-{version}.zip"
    with zipfile.ZipFile(archive, "w") as zipped:
        for path in [addon_folder / "addon.xml", *addon_folder.rglob("*.png")]:
            zipped.write(path, path.relative_to(addon_folder.parent))
    return archive


def test_repository_has_every_zip_where_kodi_looks(tmp_path: Path) -> None:
    zips = [zip_addon(ROOT / "addon" / addon_id, tmp_path) for addon_id in ADDON_IDS]
    repository = tmp_path / "repo"
    subprocess.run(["sh", ROOT / "tools" / "kodi_repo.sh", repository, *zips], check=True)

    addons = ElementTree.parse(repository / "addons.xml").getroot().findall("addon")
    assert sorted(addon.get("id") or "" for addon in addons) == sorted(ADDON_IDS)
    for addon in addons:
        addon_id, version = addon.get("id"), addon.get("version")
        assert (repository / f"{addon_id}/{addon_id}-{version}.zip").is_file()
        icon = addon.findtext("./extension/assets/icon")
        assert icon is not None
        assert (repository / f"{addon_id}/{icon}").is_file()
    checksum = hashlib.md5((repository / "addons.xml").read_bytes()).hexdigest()
    assert (repository / "addons.xml.md5").read_text().strip() == checksum
