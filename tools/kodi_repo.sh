#!/bin/sh
# Lay out a Kodi add-on repository from add-on zips: OUT/addons.xml, OUT/addons.xml.md5 and OUT/ID/ID-VERSION.zip.
# Usage: tools/kodi_repo.sh OUT ZIP...
set -e
out=$1
shift
mkdir -p "$out"
for zip in "$@"; do
  id=$(basename "$zip" | sed 's/-[^-]*\.zip$//')
  mkdir -p "$out/$id"
  cp "$zip" "$out/$id/"
  # addons.xml is made from the zip's own addon.xml. Kodi shows the icon from next to the zip.
  unzip -qo "$zip" "$id/addon.xml" '*.png' -d "$out"
done
{
  echo '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
  echo '<addons>'
  for xml in "$out"/*/addon.xml; do sed '/^<?xml/d' "$xml"; done
  echo '</addons>'
} > "$out/addons.xml"
md5sum "$out/addons.xml" | cut -d ' ' -f 1 > "$out/addons.xml.md5"
