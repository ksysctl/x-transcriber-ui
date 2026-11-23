# Contributing

This project uses short-lived topic branches and pull requests into `main`. There is no `master` or long-lived release branch. A normal merge updates the source code only; releases are created separately from version tags.

## Change-to-release flow

```mermaid
flowchart TD
    A[Update local main from origin] --> B[Create feat/fix/docs/ci branch]
    B --> C[Implement change and run tests]
    C --> D[Commit using a Conventional Commit subject]
    D --> E[Push branch and open PR to main]
    E --> F{Review and CI pass?}
    F -- No --> C
    F -- Yes --> G[Squash-merge PR into main]
    G --> H{Ready for a user-facing release?}
    H -- No --> I[Continue development; no binary upload]
    H -- Yes --> J[Release Please opens release PR]
    J --> K[Review version and changelog]
    K --> L[Clean-machine AppImage smoke test]
    L --> M[Merge release PR]
    M --> N[Actions creates tag and draft release]
    N --> O[Actions builds AppImage and checksum]
    O --> P[Actions publishes GitHub Release]
```

## 1. Start a change

Start from an up-to-date `main` branch and create a short-lived branch. Use lowercase kebab-case names with a type prefix:

| Change type | Branch examples |
| --- | --- |
| User-visible feature | `feat/timestamp-export` |
| Bug fix | `fix/audio-device-error` |
| Documentation | `docs/release-process` |
| CI/build tooling | `ci/tagged-appimage-release` |
| Maintenance | `chore/update-dependencies` |

```bash
git switch main
git pull --ff-only origin main
git switch -c feat/short-description
```

Do not create a version bump or changelog entry just because a feature branch was created. A branch may be abandoned or contain changes that do not merit a release.

## 2. Implement and verify

Install the development dependencies if needed, then run the checks before pushing:

```bash
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest
.venv/bin/ruff check x_transcriber_ui tests scripts
```

For packaging changes or release candidates, build and test the AppImage using the instructions in the [README](README.md#building-the-linux-appimage). Never commit `.venv/`, `build/`, `dist/`, or a locally built AppImage; CI rebuilds release artifacts from the tagged source.

## 3. Commit and open a pull request

Use a Conventional Commit subject. The type should describe the change, not the branch:

```text
feat(audio): add timestamp export
fix(transcribe): handle empty media input
docs: clarify AppImage installation
ci: validate tagged release versions
```

Make the first commit contain the actual change; avoid empty or metadata-only starter commits. Push the branch and open a PR against `main`:

```bash
git add <changed-files>
git commit -m "feat(audio): add timestamp export"
git push -u origin HEAD
gh pr create --base main --title "feat(audio): add timestamp export"
```

In the PR, explain the user-visible change, how it was tested, and any compatibility or breaking-change implications. Update the README when user instructions or supported behavior change—not for every release number. Keep supported media extensions, the chooser filter, and their tests synchronized.

Review the diff and wait for CI before merging. Squash merge is the recommended default for this small project; use a clear Conventional Commit PR title because it becomes the resulting commit subject. After merge, the push to `main` runs CI. A normal merge does not publish or upload an AppImage.

## 4. Prepare and publish a release

Release Please runs on pushes to `main` and interprets merged Conventional Commit subjects:

- `feat:` normally requests a minor version bump.
- `fix:` normally requests a patch version bump.
- `!` in a Conventional Commit subject or a `BREAKING CHANGE:` footer signals a breaking change. Before `1.0.0`, breaking changes bump the minor version; after `1.0.0`, they bump the major version.
- `ci:`, `docs:`, and `chore:` do not normally request a release by themselves.

When a release is warranted:

1. Release Please opens or updates a release PR. It updates `pyproject.toml`, `x_transcriber_ui/__init__.py`, `.release-please-manifest.json`, and `CHANGELOG.md`; it does not change the README unless a documentation change is part of the release.
2. Review the proposed version and changelog entries. The release PR is the approval point before publication.
3. Before merging it, test the AppImage on a clean Debian-based system using the README smoke-test steps. The automated release is built from the release PR's merged tag.
4. Merge the release PR to `main`. Release Please creates a draft `vX.Y.Z` GitHub Release and tag. In that same workflow run, CI tests and builds the AppImage, verifies its SHA-256 checksum, attaches both artifacts, and publishes the release.

You do not manually edit the version, create tags, or upload binaries for ordinary releases. The workflow uses `GITHUB_TOKEN`; enable **Settings → Actions → General → Allow GitHub Actions to create and approve pull requests** so Release Please can open its release PR. If CI checks must also run on Release Please-created PRs, configure a repository secret named `RELEASE_PLEASE_TOKEN` with a fine-grained token; GitHub suppresses follow-on workflow runs for PRs created using `GITHUB_TOKEN`.

The current Release Please manifest starts at `0.1.0`. Future releases are derived from conventional commits after the previous release. Branch names and labels do not determine the version; use conventional PR/commit titles.

## Commit and branch conventions

Branch and commit prefixes are conventions, not currently enforced repository rules. Branch names help humans organize work; use commit/PR titles to describe changes and to support future release automation. Do not infer a version bump from a branch name alone.

The repository's default branch is `main`. Use PRs even if GitHub currently permits direct pushes. Branch-protection enforcement is not confirmed for this private repository; required checks and PR-only merges may need repository ruleset support.
