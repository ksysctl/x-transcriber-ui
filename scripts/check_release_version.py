#!/usr/bin/env python3
import re
import sys
import tomllib
from pathlib import Path

TAG_PATTERN = re.compile(r"v\d+\.\d+\.\d+\Z")
PROJECT_FILE = Path(__file__).resolve().parents[1] / "pyproject.toml"


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: check_release_version.py vX.Y.Z", file=sys.stderr)
        return 2

    tag = sys.argv[1]
    if TAG_PATTERN.fullmatch(tag) is None:
        print(f"Invalid release tag {tag!r}; expected vX.Y.Z.", file=sys.stderr)
        return 1

    with PROJECT_FILE.open("rb") as project_file:
        version = tomllib.load(project_file)["project"]["version"]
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
