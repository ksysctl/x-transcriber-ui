"""Tests for release tag and project version consistency checks."""

import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "check_release_version.py"
VERSION = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["version"]


def run_version_check(tag):
    """Run the release checker as a subprocess with the given tag."""
    return subprocess.run(
        [sys.executable, str(SCRIPT), tag],
        capture_output=True,
        text=True,
        check=False,
    )


def test_release_tag_matches_project_version():
    """Accept a release tag that matches every project version source."""
    result = run_version_check(f"v{VERSION}")

    assert result.returncode == 0
    assert result.stderr == ""


def test_release_tag_must_match_project_version():
    """Reject a tag that differs from the project version."""
    parts = [int(part) for part in VERSION.split(".")]
    parts[-1] += 1
    result = run_version_check(f"v{'.'.join(map(str, parts))}")

    assert result.returncode == 1
    assert "does not match pyproject.toml version" in result.stderr


def test_release_tag_must_use_semver_shape():
    """Reject release tags that do not use the vX.Y.Z format."""
    result = run_version_check("release-0.1.0")

    assert result.returncode == 1
    assert "expected vX.Y.Z" in result.stderr
