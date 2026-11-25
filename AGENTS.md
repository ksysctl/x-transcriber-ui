# Project guidance

- This is a Python 3.11+ PySide6 desktop app. Keep changes focused and preserve local/offline transcription behavior.
- Document every generated Python source file in code:
  - Put a module docstring at the top of every `.py` file.
  - Put docstrings on every public class and public function or method.
  - Use Google-style sections for `Args`, `Returns`, and `Raises` when the API has those details.
  - Keep comments for non-obvious implementation details only.
  - Preserve and update existing docstrings when changing their code.
- Run `python -m pytest` after code changes. Run `ruff check x_transcriber_ui tests scripts` when Ruff is installed.
- Supported media extensions are coupled across `x_transcriber_ui/audio.py`, the file chooser in `x_transcriber_ui/app.py`, and `tests/test_audio.py`; update all three together.
- Keep runtime dependencies consistent between `pyproject.toml` and `requirements.txt`. Keep generated environments and build outputs out of commits.
- Build the Linux distributable with `./scripts/build-appimage.sh`. Test release AppImages on a clean Debian-based system; a successful CI build does not prove compatibility on other distributions.
- Use Conventional Commit PR titles (`feat:`, `fix:`, `docs:`, `ci:`); Release Please uses merged commits to prepare version/changelog PRs.
- Release Please updates version files and opens a release PR. Review the generated version and notes, test the AppImage on a clean Debian-based system, then merge that PR to trigger the tagged AppImage build and publication.
