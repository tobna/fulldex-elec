#!/bin/sh
# Print the release notes for the version in addon.xml, or only that version with --version.
set -e
cd "$(dirname "$0")/.."
version=$(sed -n 's/.*<addon id="[^"]*" name="[^"]*" version="\([^"]*\)".*/\1/p' addon/script.fulldex-elec/addon.xml)
if [ "$1" = --version ]; then
  echo "$version"
  exit
fi

changes=$(awk -v heading="## $version" '/^## /{inside = ($0 == heading); next} inside' CHANGELOG.md)
[ -n "$changes" ] || { echo "CHANGELOG.md has no entry for $version" >&2; exit 1; }
here=https://github.com/tobna/fulldex-elec
fulldex=$(sed -n 's/^release=//p' build.sh)
sdl=$(sed -n 's/^commit=\([0-9a-f]*\).*/\1/p' sdl2/build_in_container.sh)
# One line per paragraph: GitHub shows every line break in release notes.
cat <<END
$changes

**Install:** download \`script.fulldex-elec-$version.zip\` below and follow the [installation guide]($here/blob/v$version/docs/INSTALL.md). If you install \`repository.fulldex-elec\` instead, Kodi keeps FullDex up to date by itself.

The zip contains [FullDex $fulldex](https://github.com/mamesj/fulldex/tree/$fulldex), unmodified, and [SDL2](https://github.com/libsdl-org/SDL/tree/$sdl) with a [patch]($here/tree/v$version/sdl2). It contains no games.
END
