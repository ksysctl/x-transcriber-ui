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
    H -- Yes --> J[Prepare and merge version update]
    J --> K[Clean-machine AppImage smoke test]
    K --> L[Push matching vX.Y.Z tag]
    L --> M[Actions builds AppImage and checksum]
    M --> N[Actions publishes GitHub Release]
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

The current release workflow is tag-driven:

1. Decide whether the merged changes warrant a release. Suggested version mapping:
   - `feat:`: minor version bump.
   - `fix:`: patch version bump.
   - A breaking change (`!` in the subject or a `BREAKING CHANGE:` footer): major version bump.
   - `ci:`, `docs:`, and `chore:` do not normally require a release unless they include user-visible changes.
2. Update the version in `pyproject.toml` in a PR, merge it to `main`, and ensure the README reflects any actual user-facing changes. There is not currently a tracked `CHANGELOG.md`; GitHub generates release notes from merged changes.
3. Before tagging, build the AppImage and perform the clean Debian-based system smoke test described in the README. The tag workflow publishes automatically, so do not use a tag as a test run.
4. From the merged version commit on `main`, create and push an annotated tag matching the package version:

   ```bash
   git switch main
   git pull --ff-only origin main
   git tag -a vX.Y.Z -m "vX.Y.Z"
   git push origin vX.Y.Z
   ```

5. GitHub Actions verifies the tag against `pyproject.toml`, runs tests and lint, builds the AppImage, checks its SHA-256 file, and publishes both files with generated notes. Review the release page and artifacts after publishing.

In a future step, Release Please can automate the version/changelog PR based on merged Conventional Commits. If adopted, configure it to create the release/tag and change the AppImage workflow to upload artifacts to that existing GitHub Release rather than creating a duplicate. Until then, version selection and tag creation are manual.

## Commit and branch conventions

Branch and commit prefixes are conventions, not currently enforced repository rules. Branch names help humans organize work; use commit/PR titles to describe changes and to support future release automation. Do not infer a version bump from a branch name alone.

The repository's default branch is `main`. Use PRs even if GitHub currently permits direct pushes. Branch-protection enforcement is not confirmed for this private repository; required checks and PR-only merges may need repository ruleset support.
