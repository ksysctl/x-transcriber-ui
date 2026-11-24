---
name: build-linux-appimage
description: Prepare the x-transcriber-ui Linux build environment and produce its AppImage. Use when asked to set up the build environment, package the app, or build the Linux binary.
---

# Build the Linux AppImage

Prepare the Linux build environment and create the distributable AppImage. Follow the [README build instructions](../../../README.md#building-the-linux-appimage) as the source of truth.

## Prepare the environment

1. Confirm the build is running on Linux. Debian 12 is the recommended minimum build environment for compatibility with Debian-based distributions.
2. Ensure these system tools are installed: Python 3 virtual environment support, FFmpeg, `patchelf`, `curl`, and `sha256sum`. On Debian-based systems, install missing tools with:

   ```bash
   sudo apt install -y python3-venv ffmpeg patchelf curl
   ```

3. If `.venv` does not exist, create it. Install the project and build dependencies using the README instructions:

   ```bash
   python3 -m venv .venv
   .venv/bin/pip install --upgrade pip
   .venv/bin/pip install -r requirements.txt
   .venv/bin/pip install pyinstaller
   ```

4. Before running tests, check `command -v appimagetool`. If it is unavailable, install the README's pinned copy:

   ```bash
   mkdir -p "$HOME/.local/bin"
   curl -fL \
     "https://github.com/AppImage/AppImageKit/releases/download/continuous/appimagetool-x86_64.AppImage" \
     -o "$HOME/.local/bin/appimagetool"
   chmod +x "$HOME/.local/bin/appimagetool"
   echo "b90f4a8b18967545fda78a445b27680a1642f1ef9488ced28b65398f2be7add2  $HOME/.local/bin/appimagetool" \
     | sha256sum --check
   ```

   Add `export PATH="$HOME/.local/bin:$PATH"` to the user's shell startup file only if it is not already present, as described in the README. Export it in the current shell too, then verify both `command -v appimagetool` and `appimagetool --version`. Do not bypass the checksum verification.

## Build and verify

Before packaging, run both automated checks listed in the README and require them to pass:

```bash
.venv/bin/python -m pytest
.venv/bin/ruff check x_transcriber_ui tests scripts
```

Only after both checks pass, run the build as the final validation step:

```bash
./scripts/build-appimage.sh
test -x dist/x-transcriber-ui.AppImage
sha256sum --check dist/x-transcriber-ui.AppImage.sha256
```

Report the resulting artifact path and whether the checksum passed. Do not commit generated files under `build/`, `dist/`, or `.build-tools/`. A successful build does not replace testing the AppImage on a clean Debian-based system.
