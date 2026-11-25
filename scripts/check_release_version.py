#!/usr/bin/env python3
"""Validate release tags and version values across project manifests."""

import json
import re
import sys
import tomllib
from pathlib import Path


TAG_PATTERN = re.compile(r"v\d+\.\d+\.\d+\Z")
ROOT = Path(__file__).resolve().parents[1]
PROJECT_FILE = ROOT / "pyproject.toml"
MANIFEST_FILE = ROOT / ".release-please-manifest.json"
INIT_FILE = ROOT / "x_transcriber_ui" / "__init__.py"


def main() -> int:
    """Check a release tag against the project version metadata."""
    if len(sys.argv) != 2:
        print("Usage: check_release_version.py vX.Y.Z", file=sys.stderr)
        return 2

    tag = sys.argv[1]
    if TAG_PATTERN.fullmatch(tag) is None:
        print(f"Invalid release tag {tag!r}; expected vX.Y.Z.", file=sys.stderr)
        return 1

    with PROJECT_FILE.open("rb") as project_file:
        version = tomllib.load(project_file)["project"]["version"]

    manifest = json.loads(MANIFEST_FILE.read_text(encoding="utf-8"))
    if manifest.get(".") != version:
        print(
            f".release-please-manifest.json version {manifest.get('.')!r} "
            f"does not match pyproject.toml version {version!r}.",
            file=sys.stderr,
        )
        return 1

    init_version = re.search(
        r'^__version__ = ["\']([^"\']+)["\']$',
        INIT_FILE.read_text(encoding="utf-8"),
        re.MULTILINE,
    )
    if init_version is None or init_version.group(1) != version:
        print(
            f"x_transcriber_ui/__init__.py version does not match "
            f"pyproject.toml version {version!r}.",
            file=sys.stderr,
        )
        return 1

    expected_tag = f"v{version}"
    if tag != expected_tag:
        print(
            f"Release tag {tag!r} does not match pyproject.toml version "
            f"{version!r} (expected {expected_tag!r}).",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
