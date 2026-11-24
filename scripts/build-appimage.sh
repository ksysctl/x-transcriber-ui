#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

if [[ ! -x .venv/bin/pyinstaller ]]; then
  echo "Missing .venv build environment." >&2
  echo "Create it and install requirements-dev.txt first." >&2
  exit 1
fi

APPIMAGETOOL="$(command -v appimagetool 2>/dev/null || true)"
if [[ -z "$APPIMAGETOOL" ]]; then
  mkdir -p "$ROOT/.build-tools"
  APPIMAGETOOL="$ROOT/.build-tools/appimagetool-x86_64.AppImage"
  APPIMAGETOOL_SHA256="b90f4a8b18967545fda78a445b27680a1642f1ef9488ced28b65398f2be7add2"
  if [[ ! -x "$APPIMAGETOOL" ]]; then
    echo "Downloading appimagetool..."
    if ! curl -fL \
      "https://github.com/AppImage/AppImageKit/releases/download/continuous/appimagetool-x86_64.AppImage" \
      -o "$APPIMAGETOOL"; then
      echo "Could not download appimagetool." >&2
      echo "Install appimagetool in PATH or download it manually." >&2
      rm -f "$APPIMAGETOOL"
      exit 1
    fi
    chmod +x "$APPIMAGETOOL"
  fi
  if ! printf '%s  %s\n' "$APPIMAGETOOL_SHA256" "$APPIMAGETOOL" | sha256sum --check --status; then
    echo "The appimagetool download does not match the pinned SHA-256 checksum." >&2
    echo "Remove .build-tools/appimagetool-x86_64.AppImage and review the pinned checksum before rebuilding." >&2
    exit 1
  fi
fi

FFMPEG="$(command -v ffmpeg)"
if [[ -z "$FFMPEG" ]]; then
  echo "Missing ffmpeg in PATH." >&2
  exit 1
fi

rm -rf build dist/x-transcriber-ui dist/AppDir
.venv/bin/pyinstaller \
  --name x-transcriber-ui \
  --windowed \
  --noconfirm \
  --paths . \
  --collect-all faster_whisper \
  --collect-all PySide6 \
  x_transcriber_ui/__main__.py

APPDIR="$ROOT/dist/AppDir"
mkdir -p "$APPDIR/usr/bin" "$APPDIR/usr/lib/ffmpeg" "$APPDIR/usr/share/applications"

cp -a "dist/x-transcriber-ui" "$APPDIR/usr/lib/x-transcriber-ui"
cp "$ROOT/x-transcriber-ui.desktop" "$APPDIR/usr/share/applications/"
ln -sfn usr/share/applications/x-transcriber-ui.desktop "$APPDIR/x-transcriber-ui.desktop"

cat > "$APPDIR/AppRun" <<'WRAPPER'
#!/usr/bin/env bash
HERE="$(dirname "$(readlink -f "$0")")"
export APPDIR="$HERE"
exec "$HERE/usr/lib/x-transcriber-ui/x-transcriber-ui" "$@"
WRAPPER

cp "$APPDIR/AppRun" "$APPDIR/usr/bin/x-transcriber-ui"

mkdir -p "$APPDIR/usr/share/icons/hicolor/scalable/apps"
cat > "$APPDIR/usr/share/icons/hicolor/scalable/apps/x-transcriber-ui.svg" <<'SVG'
<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="0 0 128 128">
  <rect width="128" height="128" rx="24" fill="#3451b2"/>
  <rect x="24" y="32" width="80" height="64" rx="32" fill="#fff"/>
  <rect x="42" y="48" width="44" height="32" rx="16" fill="#3451b2"/>
  <circle cx="64" cy="64" r="8" fill="#fff"/>
</svg>
SVG
ln -sfn usr/share/icons/hicolor/scalable/apps/x-transcriber-ui.svg "$APPDIR/x-transcriber-ui.svg"

FFMPEG_DEPS="$(ldd "$FFMPEG")"
if grep -q "not found" <<< "$FFMPEG_DEPS"; then
  echo "FFmpeg has unresolved shared-library dependencies:" >&2
  grep "not found" <<< "$FFMPEG_DEPS" >&2
  exit 1
fi

cp "$FFMPEG" "$APPDIR/usr/lib/ffmpeg/ffmpeg.bin"
while IFS= read -r dependency; do
  [[ -n "$dependency" ]] || continue
  library="$(basename "$dependency")"
  case "$library" in
    libc.so.*|libm.so.*|libdl.so.*|libpthread.so.*|librt.so.*|libresolv.so.*|libutil.so.*|libanl.so.*|libBrokenLocale.so.*|libthread_db.so.*|libnss_*.so.*|ld-linux*.so.*)
      continue
      ;;
  esac
  cp -L -- "$dependency" "$APPDIR/usr/lib/ffmpeg/$library"
done < <(awk '/=> \// {print $3} /^\// {print $1}' <<< "$FFMPEG_DEPS")

cat > "$APPDIR/usr/bin/ffmpeg" <<'WRAPPER'
#!/usr/bin/env bash
HERE="$(dirname "$(readlink -f "$0")")"
APPDIR="$(cd "$HERE/../.." && pwd)"
export LD_LIBRARY_PATH="$APPDIR/usr/lib/ffmpeg${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
exec "$APPDIR/usr/lib/ffmpeg/ffmpeg.bin" "$@"
WRAPPER

chmod +x "$APPDIR/AppRun" "$APPDIR/usr/bin/x-transcriber-ui" "$APPDIR/usr/bin/ffmpeg" "$APPDIR/usr/lib/ffmpeg/ffmpeg.bin"
"$APPDIR/usr/bin/ffmpeg" -version >/dev/null

ARCH="$(uname -m)" APPIMAGE_EXTRACT_AND_RUN=1 \
  "$APPIMAGETOOL" --appimage-extract-and-run "$APPDIR" "dist/x-transcriber-ui.AppImage"
chmod +x "dist/x-transcriber-ui.AppImage"

sha256sum "dist/x-transcriber-ui.AppImage" > "dist/x-transcriber-ui.AppImage.sha256"
echo "Built dist/x-transcriber-ui.AppImage"
