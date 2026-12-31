#!/bin/sh
# Runs inside the container from sdl2/Containerfile. /sdl2 = this folder, /out = result.
set -e
commit=978a6f7125d5e405b10380542095a5ded5827256    # SDL2 branch, 25 December 2026
git init -q /tmp/SDL2 && cd /tmp/SDL2
git fetch -q --depth 1 https://github.com/libsdl-org/SDL.git "$commit"
git checkout -q FETCH_HEAD
git apply /sdl2/kmsdrm-mode.patch

export PKG_CONFIG_LIBDIR=/usr/lib/aarch64-linux-gnu/pkgconfig:/usr/share/pkgconfig
cmake -S . -B /tmp/build -G Ninja -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_SYSTEM_NAME=Linux -DCMAKE_SYSTEM_PROCESSOR=aarch64 \
  -DCMAKE_C_COMPILER=aarch64-linux-gnu-gcc -DCMAKE_CXX_COMPILER=aarch64-linux-gnu-g++ \
  -DCMAKE_LIBRARY_ARCHITECTURE=aarch64-linux-gnu -DCMAKE_FIND_ROOT_PATH=/usr/aarch64-linux-gnu \
  -DSDL_SHARED=ON -DSDL_STATIC=OFF -DSDL_TEST=OFF \
  -DSDL_KMSDRM=ON -DSDL_X11=OFF -DSDL_WAYLAND=OFF -DSDL_VULKAN=OFF -DSDL_OPENGL=ON -DSDL_OPENGLES=ON \
  -DSDL_ALSA=ON -DSDL_PULSEAUDIO=ON -DSDL_PIPEWIRE=OFF -DSDL_JACK=OFF -DSDL_SNDIO=OFF > /tmp/cmake.log
ninja -C /tmp/build > /tmp/ninja.log || { tail -40 /tmp/ninja.log; exit 1; }
aarch64-linux-gnu-strip -o /out/libSDL2-2.0.so.0 "$(readlink -f /tmp/build/libSDL2-2.0.so.0)"
cp LICENSE.txt /out/LICENSE-SDL2.txt
