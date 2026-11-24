# X Transcriber UI

An offline-first Linux desktop application for transcribing Spanish and English audio or video files into text.

## What to distribute

Do not distribute the `.venv` directory or ask end users to run Python source files.
The intended end-user format is a Linux **AppImage** (`x-transcriber-ui.AppImage`).
An AppImage is a standalone executable that bundles the application and Python dependencies.
An AppImage download does not require the user to create a virtual environment or install Python packages.

The project includes a script to build the standalone AppImage. The steps below cover development and release builds.

## End-user requirements

- 64-bit Debian-based Linux distribution, such as Debian or Pop!_OS
- FFmpeg, unless FFmpeg is bundled in the packaged application
- 4 GB RAM minimum; 8 GB or more recommended
- 1-5 GB free disk space for downloaded transcription models
- Internet access only when downloading a transcription model for the first time
- Optional NVIDIA GPU with compatible CUDA support for faster processing

The app uses CPU transcription unless an accelerated backend is added.
Source media stays local when local/offline transcription is used.

## Running an AppImage

After downloading `x-transcriber-ui.AppImage`:

```bash
chmod +x x-transcriber-ui.AppImage
./x-transcriber-ui.AppImage
```

If FFmpeg is not bundled:

```bash
sudo apt install ffmpeg
```

Then:

1. Select or drag an audio or video file into the app.
2. Choose Spanish, English, or automatic language detection.
3. Select a model; smaller models use less memory and run faster, but larger models are usually more accurate.
4. Start transcription and wait for the progress indicator to finish.
5. Find the generated `.txt` transcript and the `-timestamps.txt` transcript beside the source file unless an output directory is configured. The timestamped version prefixes each recognized speech segment with its approximate start time (`[HH:MM:SS]`).

### Model downloads

Faster-Whisper downloads the selected model the first time it is used and stores it in the Hugging Face cache. On Linux, the default location is:

```text
~/.cache/huggingface/hub/
```

Each model is cached for later use, so it does not need to be downloaded again unless the cache is removed. Set `HF_HOME` or `HF_HUB_CACHE` before launching the app to use a different cache location.

Timestamps come from the speech-recognition model and are approximate. A segment may contain more than one sentence, so the timestamped transcript is not guaranteed to have a separate timestamp for every sentence.

### Supported media

The app accepts these filename extensions:

- **Audio:** `.aac`, `.flac`, `.m4a`, `.mp3`, `.oga`, `.ogg`, `.opus`, `.wav`, `.wma`
- **Video:** `.mp4`, `.mkv`, `.mov`, `.webm` (the app transcribes the audio track only)

The file must contain an audio stream that FFmpeg can decode. An accepted extension does not guarantee every codec or damaged file will work; decoding depends on the FFmpeg build and the media contents. The AppImage bundles FFmpeg. When running from source, install FFmpeg separately. There is no fixed duration or file-size limit, but longer or larger files need more processing time, temporary disk space, and possibly memory.

## Development

See [CONTRIBUTING.md](CONTRIBUTING.md) for branch naming, commit, pull request, merge, and release steps.

```bash
sudo apt install python3-venv ffmpeg
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m x_transcriber_ui.app
```

Run the automated checks with:

```bash
.venv/bin/python -m pytest
.venv/bin/ruff check x_transcriber_ui tests scripts
```

The first transcription downloads the selected Faster-Whisper model into the local Hugging Face cache. CPU processing is always available; CUDA support can be added after the MVP is stable.

Supported extensions are defined by `AUDIO_EXTENSIONS` in `x_transcriber_ui/audio.py`. Keep that list, the file chooser filter in `x_transcriber_ui/app.py`, and `tests/test_audio.py` in sync when changing supported inputs. The extension check is only a filename filter; FFmpeg must still be able to decode the file's actual audio stream.

## Building the Linux AppImage

The release build must be produced on Linux. An AppImage built on an older Debian-compatible distribution is more likely to run on other Debian-based systems.
Debian 12 is the recommended minimum build environment.

Install build tools:

```bash
sudo apt install -y python3-venv ffmpeg patchelf curl
python3 -m venv .venv
.venv/bin/pip install --upgrade pip
.venv/bin/pip install -r requirements.txt
.venv/bin/pip install pyinstaller
```

The build script uses `appimagetool` from `PATH` when available. Otherwise it downloads the x86_64 AppImage to `.build-tools/` and verifies it against a pinned SHA-256 checksum in the script. If upstream changes the binary, review and update that checksum deliberately before building.
You can also install it manually:

```bash
mkdir -p "$HOME/.local/bin"
curl -fL \
  "https://github.com/AppImage/AppImageKit/releases/download/continuous/appimagetool-x86_64.AppImage" \
  -o "$HOME/.local/bin/appimagetool"
chmod +x "$HOME/.local/bin/appimagetool"
echo "b90f4a8b18967545fda78a445b27680a1642f1ef9488ced28b65398f2be7add2  $HOME/.local/bin/appimagetool" \
  | sha256sum --check
```

Make `~/.local/bin` available to the current shell:

```bash
echo 'export PATH="$HOME/.local/bin:$PATH"' >> "$HOME/.bashrc"
source "$HOME/.bashrc"
```

Verify the installation:

```bash
command -v appimagetool
appimagetool --version
```

If your shell configuration is not Bash, add `export PATH="$HOME/.local/bin:$PATH"` to the appropriate file, such as `~/.zshrc`.
The automatic download requires internet access, and the build script uses `APPIMAGE_EXTRACT_AND_RUN=1`, so FUSE is not required.

Build the AppImage:

```bash
./scripts/build-appimage.sh
```

For Copilot-assisted packaging, the repository includes a [Linux AppImage build skill](.github/skills/build-linux-appimage/SKILL.md). It prepares the build environment, verifies or installs `appimagetool` and configures `PATH`, runs the README's pytest and Ruff checks, then builds the AppImage and verifies its checksum. A successful build does not replace testing on a clean Debian-based system.

The build script creates:

- `dist/x-transcriber-ui/x-transcriber-ui` — standalone PyInstaller output
- `dist/x-transcriber-ui.AppImage` — the file distributed to users

Do not distribute the raw `dist/x-transcriber-ui` directory, the `.venv`, or the source files as the release.

### What the AppImage includes

The AppImage bundles:

- Python and the PySide6 application
- Faster-Whisper and CTranslate2
- FFmpeg
- Desktop and application icon metadata

The Whisper model is not currently bundled.
The first transcription downloads the selected model unless the application is also configured with a bundled model.
Consequently, end users need an internet connection for the initial model download, with 1-5 GB of available disk space.

### Testing the release

Test the generated AppImage on a clean Debian-based machine or VM:

```bash
chmod +x dist/x-transcriber-ui.AppImage
./dist/x-transcriber-ui.AppImage
```

Verify:

1. The AppImage opens without Python installed in a user virtual environment.
2. FFmpeg decoding works.
3. A small model downloads successfully.
4. Spanish and English audio produces text.
5. The `.txt` file is created in the expected location.
6. The AppImage runs on both Debian 12 and Pop!_OS if those are release targets.

Do not test only on the build machine.
Library mismatches and missing shared objects are common in Linux packaged applications.

### Publishing

Release Please monitors Conventional Commits merged to `main`. When merged changes require a release, it opens or updates a release PR containing the version changes in `pyproject.toml` and `x_transcriber_ui/__init__.py`, the `CHANGELOG.md`, and the release manifest. Review the proposed version and notes; merging that PR creates a draft GitHub Release and matching `vX.Y.Z` tag. The release workflow then tests and builds the AppImage on Ubuntu 22.04, verifies the checksum, attaches the AppImage and checksum, and publishes the release.

Before merging a release PR, test the AppImage on a clean Debian-based system as described above. GitHub-hosted CI does not replace compatibility testing on the supported Linux distributions. Normal feature PRs do not upload binaries or require manual version edits. See [CONTRIBUTING.md](CONTRIBUTING.md) for branch, commit, and release details.

## Optional Debian package

A `.deb` is an alternative distribution format for Debian-based systems.
It is not required for the standalone AppImage release.
