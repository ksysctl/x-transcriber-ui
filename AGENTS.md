# Project guidance

- This is a Python 3.11+ PySide6 desktop app. Keep changes focused and preserve local/offline transcription behavior.
- Run `python -m pytest` after code changes. Run `ruff check x_transcriber_ui tests scripts` when Ruff is installed.
- Supported media extensions are coupled across `x_transcriber_ui/audio.py`, the file chooser in `x_transcriber_ui/app.py`, and `tests/test_audio.py`; update all three together.
- Keep runtime dependencies consistent between `pyproject.toml` and `requirements.txt`. Keep generated environments and build outputs out of commits.
- Build the Linux distributable with `./scripts/build-appimage.sh`. Test release AppImages on a clean Debian-based system; a successful CI build does not prove compatibility on other distributions.
- Release versions use `vX.Y.Z` tags matching `pyproject.toml`. Review user-facing release notes and verify both the AppImage and its checksum before publishing.
