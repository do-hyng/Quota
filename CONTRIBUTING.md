# Contributing to Quota

Start a branch from the latest `main`. Use a short, lowercase branch name such as `fix/account-switch` or `docs/windows-setup`. Keep each pull request focused on one change.

## Commit and PR titles

Write a short English title with a lowercase type, a colon, a space, and an action verb. Use the same format for local commits and the PR title.

| Type | Use for | Example |
| --- | --- | --- |
| `feat` | New behavior | `feat: show the time until a quota resets` |
| `fix` | Bug fixes | `fix: refresh Antigravity quota after switching Google accounts` |
| `docs` | Documentation | `docs: explain how to sign in to Codex` |
| `refactor` | Internal changes that preserve behavior | `refactor: separate cache reads from rendering` |
| `test` | Tests | `test: cover expired Claude Code credentials` |
| `chore` | Repository maintenance | `chore: update Git exclusions` |
| `build` | Dependencies and packaging | `build: include time zone data in the ZIP` |
| `ci` | Automated checks | `ci: check pull request titles` |
| `perf` | Performance | `perf: avoid redundant cache reads` |
| `style` | Formatting | `style: normalize indentation` |
| `revert` | Reversals | `revert: restore the previous refresh interval` |

Leave the PR number out of the title when opening the PR. Use **Squash and merge** and check that the final subject ends with the actual PR number exactly once. For example, `fix: refresh Antigravity quota after switching Google accounts (#2)` links to [PR #2](https://github.com/do-hyng/Quota/pull/2).

## Enable the local check

Run this once per clone from the repository root. If you already use a custom hooks directory, integrate the check into your existing hook first.

```sh
git config --local core.hooksPath .githooks
```

The [commit hook](.githooks/commit-msg) checks the type, spacing, and printable ASCII subject beginning with a letter after the prefix. It skips Git-generated merge, revert, and autosquash subjects. [GitHub Actions](.github/workflows/pr-title.yml) checks PR titles with the same script and rejects a trailing PR number. Review the wording yourself.

## Before merging

1. Use a public Git identity. Review `git diff --cached` and run `git diff --cached --check`. Exclude credentials, personal paths, account data, local widget settings, caches, and build artifacts.
2. Update the [README](README.md), the translated guides in [docs](docs/), and the English user guide when behavior or setup changes. Use Codex, Claude Code, and Antigravity in documentation. Run `python make_assets.py` on Windows after a visual change to regenerate the ten previews with sample data. The build uses the translated guides for offline help.
3. For code changes, run the unit tests and Qt checks in the [source setup](README.md). For documentation changes, verify the links, examples, and affected instructions.
4. Open a PR to `main`. Explain the change and record actual checks, results, and limitations in English. Keep the work log in the PR. Create a separate issue only when explicitly requested.
5. Review the diff and checks. Squash the PR into one commit. Preserve genuine co-author trailers after a blank line, including `Co-authored-by: Codex <codex@openai.com>` when Codex contributed.
6. Check the final title on `main` and follow the number to the matching PR.
