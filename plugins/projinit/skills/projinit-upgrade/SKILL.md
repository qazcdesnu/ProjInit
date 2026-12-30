---
name: projinit-upgrade
description: Upgrades a project initialized with ProjInit to the latest ProjInit version. Shows what will change first, keeps the user's edits, and asks the user the remaining questions. Use when the user says things like "upgrade to the new ProjInit version", or calls /projinit-upgrade (in Codex, $projinit-upgrade).
---

# ProjInit upgrade

Answer in the language the user writes in.

1. Check that `projinit.toml` exists. If not, point to `projinit-init` and stop. The setting `projinit.version` is the current version.
2. Find the latest release tag.
   ```sh
   git ls-remote --tags --refs https://github.com/qazcdesnu/ProjInit 'v*' | sed 's|.*refs/tags/||' | sort -V | tail -1
   ```
   If it is the same as the current version, say it is already the latest and stop.
3. If there are uncommitted changes, ask the user to commit them first or set them aside with `git stash -u`.
4. Run the preview and show the user a summary of what will change.
   ```sh
   uvx --from git+https://github.com/qazcdesnu/ProjInit@<tag> projinit upgrade --dry-run
   ```
5. When the user agrees, run it without `--dry-run`.
6. If the output says the Codex hooks must be trusted again, pass that on to the user with the steps it gives. Do not trust the hooks for them.
7. After that, follow section 4.9 of the project's task management rules: register the upgrade issue, summarize the changed rules, ask the user each question in `.projinit/questions.md` one at a time and settle it as answered, pass the checks, commit.
