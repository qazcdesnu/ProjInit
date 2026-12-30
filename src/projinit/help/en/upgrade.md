# Upgrade

When a new ProjInit version comes out, bring the project's rules and checks up to it.

## When to use

- Use it when a new ProjInit version comes out.
- An upgrade changes the version in the settings and remakes the common files (rule documents and automatic checks) for the new version.
- It refuses if there are uncommitted changes. Commit them first or put them aside with `git stash -u`.

## Default

- The upgrade PR is on. When a new version comes out, CI (`.github/workflows/projinit-upgrade.yml`) opens an upgrade PR.
- The upgrade command does not commit. When it ends, leave the commit to the agent.

## How to change

- Command: `uvx --from git+https://github.com/qazcdesnu/ProjInit@v<new version> projinit upgrade`
- Command: to see only what would change, add `--dry-run` at the end.
- Command: to turn the upgrade PR off, `<projinit> workflow --upgrade-pr off`
- Say: "Upgrade to the new ProjInit version"
- Say: if an upgrade PR is open, on its branch, "Tidy up this upgrade PR"
- Say: if you upgraded yourself, "Register the ProjInit upgrade as a task and commit it"

## More

### Keeping your changes

- You may change the entry document, rule documents, skills, the PR template and `.claude/settings.json` to fit the project. An upgrade puts those changes back on top of the new version.
- Do not change the git hooks, CI (`verify.yml`) or the team role definitions. They enforce the checks.
- If an upgrade would have to change or delete your changes again, it leaves that file as it is and writes a question in `.projinit/questions.md`. While a question is left, a check blocks. If you leave the tidying to the agent, it asks each question and fixes as you answer.
- `.projinit/base/` is the base copy the upgrade uses. Do not edit it by hand; commit it along with the rest.

### Upgrade PR

- Turn on "Allow GitHub Actions to create and approve pull requests" in the repository's Settings → Actions → General, or the PR cannot be opened.
- The upgrade workflow (`.github/workflows/projinit-upgrade.yml`) runs only when it is on the default branch.
- With the upgrade PR on, `<projinit> status`, `<projinit> upgrade` and `<projinit> workflow` ask GitHub about these two through `gh` and tell you how to fix whatever is missing. They only tell; they change no repository setting. Without `gh` or a login they skip it.
- An upgrade does not change the document index (`knowledge/index.md`). If the new version has new documents, it tells you the lines to add.

### What 1.x keeps

- From 1.0, within 1.x these do not break: the settings keys, the folders and common document paths of the knowledge store, the record formats, the pointer syntax (`@doc:`, `@stub:`), and the names, options, exit codes and `--json` output of the commands. If a name has to change, the new name is added and the old one keeps working; an upgrade moves settings to the new name.
- The team's role bodies, evaluation method, report wording, internal team hooks and `TeamRule.md` prose, the Orca integration, the wording of messages and help, the Python functions, and the wording of the rule documents are not part of this promise.

The rules are in section 4.9 of the task management rules (`knowledge/procedural/TaskRule.md`).
