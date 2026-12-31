#!/usr/bin/env bash
# Run in a clean UCRT64 shell. The destination must be new.
set -euo pipefail
cd "$(dirname "$0")/../.."
out=${1:-dist/Minotaurus-Windows-x64}
prefix=${MINGW_PREFIX:-/ucrt64}
mkdir -p "$(dirname "$out")"
mkdir "$out"
cp minotaurus.py localization.py LICENSE run.bat "$out/"
cp Minotaurus.lnk "$out/Minotaurus (console).lnk"
cp -r books "$out/"
mkdir "$out/assets"
cp assets/logo.svg assets/minotaurus.ico "$out/assets/"
cp -r assets/plans "$out/assets/"
mkdir "$out/preview"
cp preview/*.py "$out/preview/"
"${WINDRES:-windres}" utils/windows/launcher.rc -O coff -o "$out/launcher.o"
"${CC:-gcc}" -Wall -Os -s -municode -mwindows utils/windows/launcher.c "$out/launcher.o" -o "$out/Minotaurus.exe"
rm "$out/launcher.o"

# Keep the prefix layout so Python, GI and GTK resolve their own data after a move.
runtime=$(cd "$out" && pwd)/runtime
mkdir -p "$runtime"/{bin,lib,share/locale,share/fonts,etc/fonts}
cp utils/windows/wine-fonts.conf "$runtime/etc/fonts/"
cd "$prefix"
cp share/fonts/TTF/DejaVuSans{,-Bold}.ttf "$runtime/share/fonts/"
cp bin/*.dll bin/python{,w}.exe "$runtime/bin/"
cp -r lib/{girepository-1.0,gdk-pixbuf-2.0,gtk-3.0,python3.*/} "$runtime/lib/"
cp -r etc/{fonts,gtk-3.0} "$runtime/etc/"
cp -r share/{glib-2.0,icons,licenses,gtk-3.0,libthai} "$runtime/share/"
cp -r share/locale/ru "$runtime/share/locale/"
cd "$runtime"
find lib -type d \( -name __pycache__ -o -name test -o -name tests \) -prune -exec rm -rf {} +
find lib -name '*.a' -delete
# The Windows loader cache uses paths relative to the runtime prefix.
runner=()
if [[ $OSTYPE == linux* ]]; then runner=(wine); fi
"${runner[@]}" "$prefix/bin/glib-compile-schemas.exe" share/glib-2.0/schemas
"${runner[@]}" "$prefix/bin/gdk-pixbuf-query-loaders.exe" | sed '/^# LoaderDir/d' > lib/gdk-pixbuf-2.0/2.10.0/loaders.cache
grep -q pixbufloader_svg lib/gdk-pixbuf-2.0/2.10.0/loaders.cache
