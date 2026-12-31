# Checks

Checks whether the rules were kept, automatically, and tells how to fix a failure.

## When to use

Checks run at these times without anyone having to remember.

| When | Mechanism | On failure |
| --- | --- | --- |
| Right after the agent changes a document | hook | Runs only the document link and task management checks and tells the agent. Does not block. |
| When the agent tries to end its turn | Stop hook | Blocks the end and gives the failure summary back to the agent. |
| When you commit | git hook (`pre-commit`, `commit-msg`) | Refuses the commit. |
| When a PR is opened or changed | CI | A failing PR is not merged. |

## How to use

- Command: `<projinit> check` runs every checker and the project's tests at once. You may run it yourself before finishing work. It also shows how long each check and the whole run took.
- Say: "Fix the check failures"
- On failure, each checker shows its name, the end of its output and how to fix it. Find the same name under `## Checkers` below.

## Checkers

### check_docs

The document link checker. Checks that the target file and anchor of each link exist, and that there is no document nothing links to (orphan document).

How to fix: fix the target path or anchor of a broken link. Link an orphan document from the document index (`knowledge/index.md`) or a parent document.

### check_pointers

The pointer checker. Checks that the code symbols documents point at exist, that the documents and sections the `@doc:` pointers in code point at exist, and that the two point at each other.

How to fix: fix the document link or `@doc:` pointer as each line says. The document is the source of truth. To ask about a pointer, use `<projinit> trace <file>#<symbol>`.

### check_tasks

The task management checker. Checks the format and task IDs of the roadmap, issues, ongoing record, done record, event records and facts list.

How to fix: records written with the `<projinit> task`, `issue`, `event`, `fact` and `run` commands have the right format. Committed record lines are not changed or deleted.

### check_hooks

The enforcement checker. Checks that the agent hooks and git hooks exist with the right run command, and that the git setting `core.hooksPath` is `.githooks`.

How to fix: remake the hooks with `<projinit> init --refresh-common`. In a freshly cloned repository, run `git config core.hooksPath .githooks`.

### check_commits

The commit message checker. Checks that each commit title starts with a task ID.

How to fix: a commit title is `<task ID>: summary`. Do not change pushed commits; tell the user.

### check_template

The template match checker. Checks that the common files match the ProjInit version in the settings, and that no questions or conflict marks left by an upgrade remain.

How to fix: do not edit fixed common files by hand. Remake them with `<projinit> init --refresh-common`. If questions are left, answer them and delete them (`<projinit> help upgrade`).

### check_materials

The material folder checker. Checks that the files in `legacy/` are in the list document and unchanged since they went in, and that `private/` is not committed.

How to fix: do not change `legacy/` and do not commit `private/` (`<projinit> help materials`).

### check_rules

The rule change gate. Looks at commits that change rule documents.

How to fix: change rule documents in small steps and commit them apart from check settings. To delete a rule or change a protected section, write the rule candidate the user decided in the commit message as `Rule candidate: R<n>` (`<projinit> help rules`).

### Project commands

Commands written in `[check] commands` of `projinit.toml`, such as the project's tests. They run together after the checkers.

How to fix: read the output and fix the code or tests.

When the agent ends its turn and nothing changed since a command last passed, the command is not run again and that result is used. A command with paths, like `{ run = "npm --prefix web test", paths = ["web/**"] }`, is not run again at the end of a turn while the files in those paths are as they were when it last passed. Use it so that a turn that only changed documents does not run the web tests. The checkers always run anew, and `<projinit> check` run by hand, `<projinit> task done` and CI always run these commands anew too.

Changes in files git ignores (`.env`, installed packages), databases, outside services or the date cannot be seen. If your tests depend on these, turn this off with `reuse_passed = false` under `[check]` in `projinit.toml`. It is on when not written.

## More

- After the Stop hook blocks once, it allows the second end. The agent sometimes has to end its turn to ask the user something. Failures still left are shown to the user as a warning.
- The code folders the pointer check looks at are `[paths] code_roots`. The agent writes the test commands and code folders in the first task, only once they are decided.
- In CI, the PR title, the branch name and the order of PRs are checked too.

The rules are in the verification tools (`knowledge/procedural/VerificationTools.md`).
