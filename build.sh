#!/bin/sh
# Build the installable add-on, dist/script.fulldex-elec-VERSION.zip, and the Kodi repository that installs it,
# dist/repository.fulldex-elec-VERSION.zip.
# Needs podman, curl, zip and internet access. Parts that are already in build/ are used again.
set -e
cd "$(dirname "$0")"
release=v1.9.3
appimage=pokemon-ds-wide-pc-linux-aarch64.AppImage
checksum=bf16f71d7e51a56c0df19c06f69fbb49448fcd230d644f82c3468e51a3e653d9
version_of() { sed -n 's/.*<addon id="[^"]*" name="[^"]*" version="\([^"]*\)".*/\1/p' "addon/$1/addon.xml"; }
id=script.fulldex-elec
version=$(version_of $id)
repository=repository.fulldex-elec
repository_zip=$repository-$(version_of $repository).zip
mkdir -p build dist
rm -f "dist/$repository_zip"
(cd addon && zip -qr "../dist/$repository_zip" "$repository")

if [ ! -f build/libSDL2-2.0.so.0 ]; then
  podman build -q -t localhost/fulldex-elec-builder sdl2
  podman run --rm --security-opt label=disable --memory 4g -v "$PWD/sdl2:/sdl2:ro" -v "$PWD/build:/out" \
    localhost/fulldex-elec-builder sh /sdl2/build_in_container.sh
fi
[ -f "build/$appimage" ] || curl -sSfL -o "build/$appimage" "https://github.com/mamesj/fulldex/releases/download/$release/$appimage"
echo "$checksum  build/$appimage" | sha256sum -c -
[ -f build/LICENSE-FullDex.txt ] || curl -sSfL -o build/LICENSE-FullDex.txt "https://raw.githubusercontent.com/mamesj/fulldex/$release/LICENSE"

rm -rf "build/$id"
cp -R "addon/$id" build/
find "build/$id" -name __pycache__ -prune -exec rm -r {} +
cp build/libSDL2-2.0.so.0 build/LICENSE-SDL2.txt build/LICENSE-FullDex.txt "build/$appimage" sdl2/kmsdrm-mode.patch "build/$id/resources/bin/"
rm -f "dist/$id-$version.zip"
(cd build && zip -qr "../dist/$id-$version.zip" "$id")
ls -l "dist/$id-$version.zip"
