# Verification tools

This document sets what the tools that check by machine whether documents and code keep the rules (the ProjInit checkers) check and how they run. The rules they check are the [documentation rules](DocumentationRule.md), the [pointer conventions](Traceability.md), the [task management rules](TaskRule.md), the [material folder rules](MaterialRule.md) and the [automatic run](#9-batch-and-automatic-runs) rules of this document. The checkers are not copied into the project; they run at a pinned version, and that version and the paths are in the [settings](#11-settings). The full list of documents is in the [document index](../index.md).

## 1. How to run

The checker is the `projinit` command. How the project calls this command is set by the run command in the [settings](#11-settings). Below, `<projinit>` means that command.

```sh
<projinit> check                         # Run every check and the project commands in the settings (tests and so on) at once
<projinit> check --staged                # Check a snapshot of what is staged (without the project commands)
<projinit> check --hook stop [--agent codex]   # Run by the Stop hook
<projinit> context                       # Run by the SessionStart hook
<projinit> trace <target>                # Pointer query (document section ↔ symbol)
<projinit> check --hook pre-commit       # Run by the git pre-commit hook
<projinit> commit-msg <message file>     # Run by the git commit-msg hook
<projinit> commits --subject <PR title> --branch <branch>   # Run by CI on a PR
<projinit> pr-order --pr <number> --open-prs <file>       # Run by CI on a PR
```

- With no problems, it ends with exit code 0 and prints a pass summary.
- With problems, it prints one line per problem in the format `<path from the repository root>:<line>: <message>` and ends with exit code 1.
- Every command can change the repository root with `--root <path>` (the default is the current folder).
- If the settings file has an error, it reports that as a problem and ends with exit code 1.

The checks `check` runs are, in order, the [3. Document link checker](#3-document-link-checker), the [4. Pointer checker](#4-pointer-checker), the [6. Task management checker](#6-task-management-checker), the [8. Enforcement checker](#8-enforcement-checker), the history check of the [10. Commit message checker](#10-commit-message-checker), the [14. Template match checker](#14-template-match-checker), the [15. Material folder checker](#15-material-folder-checker) and the size and split checks of the [20. Rule change gate](#20-rule-change-gate); after them it runs the project commands of [5. Tests](#5-tests). If one fails, the rest still run.

## 2. Common module

Every checker finds files and reads documents the same way.

- **Documents checked**: the entry document, `README.md` at the root (if any), and every `.md` file under the knowledge store. The entry document is left out of the orphan document check.
- **Code files checked**: files under the code roots in the settings with an extension in the language table of the [pointer conventions](Traceability.md#7-symbol-rules-by-language). Missing code roots are skipped.
- **Material folders**: under `paths.reference`, `paths.legacy` and `paths.private` in the settings. They are neither documents nor code files.
- **Links**: markdown links `[name](target)`. A link whose title is `"optional"` is an [optional link](DocumentationRule.md#3-link-rules). Image links, links in code blocks and inline code, and outside links starting with `http://`, `https://` or `mailto:` are not checked.
- **Anchors**: made from headings by the rule of the [documentation rules](DocumentationRule.md#3-link-rules).

## 3. Document link checker

Checks the link rules, the no-orphan rule and the entry document format of the [documentation rules](DocumentationRule.md).

- A link into the local material folder (the folder itself included) is reported as a problem, whether normal or optional, and whether the target exists or not.
- If the link target exists, the letter case of the path inside the repository must match the real name. Links to code files (code pointers) are checked here too.
- The target file or folder of a document's link must exist. An optional link with a missing target is skipped. If the target is a `.md` document and there is an anchor, the anchor must exist in that document. Links to code files are checked by the [pointer checker](#4-pointer-checker), but for links to code files inside material folders only whether the file exists is checked here.
- The entry document (`AGENTS.md`) must exist and link to the index. With Claude Code on, `CLAUDE.md` must have the `@AGENTS.md` line.
- Each entry document must keep the [entry document format](DocumentationRule.md#7-entry-document).
- Every document under the knowledge store and `README.md` at the root (if any) must be reachable from the index by following links.
- For markdown documents in the reference folder (`reference/`), only links pointing outside the material folders (project documents and code) are checked. Their targets must exist and anchors must match. Links between pieces of material may come from the outside material, so they are not checked.

## 4. Pointer checker

Checks the [pointer conventions](Traceability.md). What it checks is in [verification in the pointer conventions](Traceability.md#6-verification).

- Code files outside the code roots are also parsed if a document points at them. Code files inside material folders are the exception.
- The check has two stages, as the [priority when they disagree](Traceability.md#9-priority-when-they-disagree) says. Stage 1 is document → code pointers, syntax errors in code files and stub marks. If stage 1 has document → code pointer problems, it says to fix those first and does not run stage 2. Stage 2 is code → document pointers, coverage, cross-references and pointer checks.
- If the letter case of a `@doc:` path differs from the real name, it is reported as a problem.
- Cross-reference violations: a document → code pointer with no reverse pointer is reported with the `@doc:` line to add at the target symbol. A `@doc:` with no document pointer taking it is reported at that `@doc:`, with a note to judge it from the document.
- Pointer checks are skipped if it is not a git repository or there are no commits. Confirmation lines are looked for in the [Ongoing](../episodic/Ongoing.md) document.
- The pass summary gives the number of document → code and code → document pointers and the number of [stubs](Traceability.md#8-stub-marks) left. The number of stubs left is the number of "what the documents require but is not built yet".

## 5. Tests

The project's automatic tests are run by the project's own commands, not by a checker. Write those commands as project commands in the [settings](#11-settings), and `check` runs them in turn after the checkers. Use commands that fit the language (for example `cargo test`, `npm test`, `uv run python -m unittest`).

- A command runs in a shell at the root, and the command string becomes the name of that check.
- A non-zero exit code is a failure.

## 6. Task management checker

Checks the [task management rules](TaskRule.md) by task ID. The document formats it reads are in [document formats in the task management rules](TaskRule.md#6-document-formats).

- Format and numbering of the roadmap and issues, duplicate IDs.
- Matching of states with ongoing and done records, linked tasks, [light issues](TaskRule.md#46-light-task-path).
- Required fields and sections of records, date format, the order of done records, the `None` rule of the ongoing document.
- Name, place and duplicates of the [done archive](TaskRule.md#66-done-archive).
- [Record keeping](TaskRule.md#65-record-keeping-check): compared with the last git commit. Skipped if it is not a git repository.
- Format, numbering and place of [event records](TaskRule.md#610-event-records) and whether lines were only added, event IDs on user decision lines.
- Format, numbering, basis and replacement of the [facts list](TaskRule.md#611-facts-list), and whether only states changed since the last commit.
- If the [blackboard](TeamRule.md#3-blackboard) exists, its format and the task IDs and roles of its assignments.
- Whether every task ID in the bodies of the task management documents, archives, event records and facts list exists.

## 7. Code analysis module

The pointer checker parses code files with [tree-sitter](https://tree-sitter.github.io/). So the same pointer format is used whatever the language.

- The supported languages and what counts as a symbol in each are in the [symbol rules by language in the pointer conventions](Traceability.md#7-symbol-rules-by-language).
- The grammars of the languages come in the checker package, so nothing is downloaded at run time.
- For a file with a syntax error, `parse failed` is reported at the first error, and the file is taken to have no symbols.

## 8. Enforcement checker

Checks that the tools of [9. Batch and automatic runs](#9-batch-and-automatic-runs) are installed. If a tool is missing, the checkers stop running automatically and nobody notices; this prevents that.

- Only the hooks of the agents turned on in `agents` in the settings are checked.
- Claude Code: `.claude/settings.json` must have command hooks that run the Stop command, the SessionStart command and the after-edit check command (PostToolUse).
- Codex: `.codex/hooks.json` must have command hooks that run the Codex Stop, SessionStart and after-edit check commands.
- `.githooks/pre-commit` and `.githooks/commit-msg` must exist, be executable and hold their commands.
- The git setting `core.hooksPath` must be `.githooks`. This setting is not part of the repository and must be set once after each clone, so this check tells you if it was missed.

The command each tool must run is made from the run command `<projinit>` in the settings.

| Tool | Command |
| --- | --- |
| Stop hook | `cd "$CLAUDE_PROJECT_DIR" && <projinit> check --hook stop` |
| SessionStart hook | `cd "$CLAUDE_PROJECT_DIR" && <projinit> context` |
| After-edit check (PostToolUse) | `cd "$CLAUDE_PROJECT_DIR" && <projinit> check --hook post-edit` |
| The same three hooks for Codex | The commands above with `cd "$(git rev-parse --show-toplevel)"` in place of `cd "$CLAUDE_PROJECT_DIR"` and `--agent codex` added to `check`. The matcher of the after-edit check is `apply_patch` |
| pre-commit | `<projinit> check --hook pre-commit` |
| commit-msg | `<projinit> commit-msg "$1"` |

If the run command cannot be made from the settings (no run command and no source and version), it is reported as a problem of the settings file.

## 9. Batch and automatic runs

The checkers run automatically. Each tool closes a different hole (with Codex, the same hooks of Codex are added).

| Tool | When it runs | If it fails |
| --- | --- | --- |
| Claude Code Stop hook | When Claude tries to end a turn | On the first try it blocks the end of the turn and gives Claude the failure summary. An end after it was already blocked once (`stop_hook_active`) is allowed, and the remaining failures are shown to the user as a warning. |
| git pre-commit | When anyone, a person or Claude, tries to commit | Refuses the commit. |
| PostToolUse hook | Right after the agent edits a `.md` | Runs only the document link and task management checks and tells Claude about failures. It does not block. |
| Claude Code SessionStart hook | When a session starts (new session, resume, clear, after context compaction) | It is not a check; it puts the [session start notice](#16-session-start-notice) into the context. A failure does not block the session. |
| git commit-msg | When the commit message is settled | Refuses the commit if it breaks the [commit message format](CommitRule.md#3-message-format). |
| [CI](#12-ci) | When a PR is opened or updated, when `main` is pushed | A PR whose checks failed is not merged ([PR rules](PullRequestRule.md#4-merge)). |

- The Stop hook allows the second end because sometimes a turn must end to ask the user a question during work ([code rules](CodeRule.md#1-documents-first-steps)). Then Claude fixes the failure or reports why it is left.
- The Codex Stop hook works the same. When it blocks, the failure summary goes back to Codex as the next thing to do, and after it has already continued once (`stop_hook_active`) it allows the end with a warning. With `--agent codex` it prints `{}` on a pass (Codex expects JSON with exit code 0).
- Codex runs the project's `.codex/` hooks only after the user trusts them (the `Hooks need review` screen at startup, or `/hooks` and then `t`), and must trust them again when the hook commands change. When init or an upgrade prints this notice, the agent passes it on to the user and does not trust the hooks for them. Even without trust, the git hooks and CI check.
- When all checks pass, the Stop hook looks at the [autonomous run log](TaskRule.md#69-autonomous-run-log). If the current run is `Running` and unfinished tasks remain in the range, it names the remaining tasks and blocks up to the setting `workflow.stop_limit` (default 3) times without progress (commits or finished tasks). If all are done but the record was not moved, it names what to wrap up and blocks once ([autonomous runs](TaskRule.md#411-autonomous-runs)). If there is no autonomous run log or its format is wrong (the task management checker reports it), it does not block.
- With the setting `check.reuse_passed` true (the default), the Stop hook does not rerun a project command that passed if the repository content has not changed since. A command with `paths` looks only at those paths. The checkers, a `check` run by hand, `task done` and CI always run fresh.
- The failure summary gives, for each check, the name, the last 40 lines of output and how to fix it, and ends with words for asking the agent.
- pre-commit checks a snapshot of what is staged, not the working tree (the same as `check --staged`), whether or not a team worker is at work (`.git/projinit/team/running/`). It sees only what is committed, so unstaged files do not block it. When no snapshot can be made (before the first commit, during a merge), it checks the working tree.
- The snapshot check takes HEAD out into a temporary worktree, puts the staged content on it, runs the checkers, then removes it. It has no ignored files (virtual environments, dependencies), so the project commands (`check.commands`) are not run; the Stop check and CI run them.

## 10. Commit message checker

Checks the message format of the [commit rules](CommitRule.md) and the branch names and PR titles of the [PR rules](PullRequestRule.md). It is used in three ways.

| Check | Command | Target | Task state check |
| --- | --- | --- | --- |
| History check | Part of `<projinit> check` | Every non-merge commit after the base commit in the settings | Only that the ID exists |
| Commit-time check | `<projinit> commit-msg <file>` | The one commit message being written. Then it runs the keeping and protection checks of the [rule change gate](#20-rule-change-gate) | Also that the ID is `[~]` or `[x]` |
| PR check | `<projinit> commits --subject <PR title> --branch <branch>` | The PR title and the task branch name | For the title, also that it started; for the branch, only that the ID exists |

The history check does not check task states because the state in the documents now may differ from the state when the commit was made. Task IDs are never deleted, so whether one exists can be checked with the documents now.

What the message check looks at:

- Lines starting with `#` (git comments) are ignored. An empty message is a problem.
- Subjects starting with `Merge `, `Revert `, `fixup! ` or `squash! ` pass.
- It reports the subject format (`<task ID>[, <task ID>…][(in progress)]: <summary>`), subjects over 72 characters, summaries ending in a period, a non-empty line after the subject, duplicate IDs in the subject, and IDs not in the roadmap or issues.
- `(in progress)` in a PR title is a problem.
- A branch name must be `<task ID in lowercase>-<description>` (the description is lowercase English letters and digits joined by `-`), and that task ID must be in the roadmap or issues. Branches matching the `workflow.host_branches` patterns in the settings (branches the environment sets) are not checked for their names.
- If the [PR unit](PullRequestRule.md#6-pr-unit) (`workflow.pr_unit` in the settings) is `milestone`, a milestone branch `<milestone ID in lowercase>-<description>` is used instead of task branches, and that milestone must be in the roadmap. Issue branches are used in both units. With `task`, a milestone branch is a problem. With `milestone`, a task branch is allowed only when the same milestone has a done task before that task (a branch kept on after changing the unit in the middle of a milestone); otherwise it is a problem.
- The PR title of a milestone branch, and of a task branch kept on with `milestone`, must be `<milestone ID>: <summary>`, and the ID must be the branch's milestone. The length and period checks are the same as for other titles.
- The PR title of a branch matching `workflow.host_branches` is `<milestone ID>: <summary>` (a milestone in the roadmap) or a task ID title when the PR unit is `milestone`, and a task ID title when it is `task`.

## 11. Settings

The checker settings are `projinit.toml` at the repository root. If the file is missing or keys are left out, the defaults are used.

```toml
[projinit]
version = "0.1.0"        # The ProjInit version this project uses (git tag v0.1.0)
source = "git+https://github.com/qazcdesnu/ProjInit"   # Install source
command = ""             # Run command. If empty, made from version and source
agents = ["claude"]      # The coding agents in use: claude (Claude Code), codex (Codex)
language = "en"          # Language of documents, records and messages: ko, en. Set at init; do not change it

[paths]
knowledge = "knowledge"  # Knowledge store (document folder)
entry = "AGENTS.md"      # Entry document
code_roots = ["src", "tests"]   # Code roots
reference = "reference"  # Reference folder
legacy = "legacy"        # Legacy folder
private = "private"      # Local material folder (left out of git)

[check]
commands = []            # Project commands check runs after the checkers (tests and so on). An entry may be { run = "...", paths = ["web/**"] }
reuse_passed = true      # The Stop hook does not rerun a passed command when nothing changed
commit_baseline = ""     # Base commit of the commit history check. If empty, every commit is checked

[workflow]
pr_unit = "task"         # PR unit: task (per task) or milestone (per milestone). PR rules section 6
questions = "now"        # Question timing: now (ask right away) or batch (ask together when a PR unit ends). Task management rules 4.10
host_branches = ["claude/*"]   # Patterns of task branches the environment sets. Name checks are skipped. PR rules section 1
stop_limit = 3                # How many times an autonomous run is blocked when it tries to stop without progress. Section 9
upgrade_pr = true             # The workflow that opens an upgrade PR when a new ProjInit version comes out. Section 12

[team]
enabled = false          # Turns on the lead and worker team. Team rules
lead_paths = []          # Where the lead writes (glob). If empty, the task management documents and records
shared_read = []         # Where every worker reads (glob). If empty, the entry document, index, rules, blackboard, settings
evaluator_model = ""     # Evaluator model. If empty, the same as the lead
slots = 4                # Number of worker slots (worker-1 ~ worker-<slots>)

[team.roles.backend]     # One worker role. The name is lowercase English letters, digits and -
description = "The API server and its tests"
paths = ["src/api/**", "tests/api/**"]   # Where it writes (glob). Must not be empty
read = []                # Where else it reads outside its scope (glob)
model = ""               # If empty, the same as the lead. Passed by the lead when it starts the worker
slot = "worker-1"        # The worker slot for this role. If empty, it gets the next free slot

[rules]
check_paths = []         # More places the rule change gate treats as check settings (glob). Section 20

[template]
repository = "git@github.com:me/my-project.git"   # The value for the placeholder repository in the common documents
```

- `workflow.pr_unit` must be `task` or `milestone`, `workflow.questions` must be `now` or `batch`, and `workflow.upgrade_pr` must be true or false. Other values are settings errors. `workflow.host_branches` is a list of fnmatch patterns, `["claude/*"]` if missing.
- The `[workflow]` table is not edited by hand but changed with `<projinit> workflow` ([changing the workflow](TaskRule.md#412-changing-the-workflow)). Run with no values, it shows the current values; with `--pr-unit <value>` or `--questions <value>`, it changes only that line. Other lines and comments stay as they are. When changing the PR unit, it refuses if the current branch is a task branch that does not fit the [branch rule](PullRequestRule.md#6-pr-unit) of the new unit. A task branch in the middle of a milestone fits the branch rule of `milestone`, so it can be changed.
- The `[team]` table is the source of the team spec. The lead edits it directly or changes it with `<projinit> team`, and if it is edited with an edit tool, a hook remakes the role definitions ([team rules](TeamRule.md#2-settings-and-scope)). Run with no values, it shows the settings, the role given to each slot, and the number of tracked files that belong to no role. `team role add <name> --paths <glob>… [--description <description>] [--read <glob>…] [--model <model>] [--slot worker-<k>]` adds or changes a role (a new role given no slot gets a free slot), and `team role remove <name>` removes one. `team set [--lead-paths <glob>…] [--shared-read <glob>…] [--evaluator-model <model>] [--slots <number>]` changes the lead's write scope, the shared reads, the evaluator model and the number of slots; an empty list goes back to the default. `team on` and `team off` turn the team on and off and then remake the common files. At the first init, turn it on with `init --team`. A change rewrites the `[team]` table and the role tables under it and leaves other tables as they are.
- Team settings errors: `team.enabled` is not true or false, the team is on but `agents` has no `claude`, a role name has the wrong format, a role name is the name of the evaluator or a slot (`evaluator`, `worker-<number>`), a role's `paths` is empty, a role table has an unknown key, `slots` is not an integer of 1 or more, a role's `slot` is not a slot name, goes past the number of slots or overlaps another role, there are more roles than slots.
- The values of the `[template]` table fill the placeholders (`{{<name>}}`) of the common rule documents. Keys are free, but values must be strings.
- The run command `<projinit>` is `projinit.command`. If empty, it is `uvx --from <source>@v<version> projinit`.
- The index is `index.md` in the knowledge store, and the other documents are in the memory kind folders ([document location in the documentation rules](DocumentationRule.md#21-document-location)). The common rules set the document names and their folders, so they are not settings.
- The old key `paths.docs` is a settings error. `upgrade` moves the `docs/` structure into the knowledge store and changes the key.
- If the settings file cannot be read as TOML, has unknown tables or keys, or has values of the wrong type, it is a settings error. This keeps a typo from making a setting silently ignored. Settings errors are reported as `projinit.toml:<line>: settings error: <message>`.

## 12. CI

`.github/workflows/verify.yml` runs verification in GitHub Actions. The [PR rules](PullRequestRule.md#5-ci) use this CI.

- When it runs: when a PR is opened or updated, when `main` is pushed, and when called by hand or by the upgrade PR workflow (`workflow_dispatch`).
- It fetches the whole history (`fetch-depth: 0`) so the commit history check can see back to the base commit.
- After installing uv, it runs `git config core.hooksPath .githooks` and then `<projinit> check`. The CI copy does not have this setting.
- On a PR, before the full check, it checks the PR title and branch name with the PR check of the [commit message checker](#10-commit-message-checker), and whether earlier open PRs are included with the [PR order checker](#13-pr-order-checker). The base branch's own PR is left out.
- CI runs on Linux, where file names are case-sensitive. Links and `@doc:` paths that differ only in letter case are also caught by the local checks.

If `workflow.upgrade_pr` in the settings is true (the default), there is also `.github/workflows/projinit-upgrade.yml`. Once a week and when run by hand, it looks at the latest ProjInit release, and if it is newer than the version in the settings, it runs `upgrade`, registers an upgrade issue, opens a PR from an issue branch and then calls verification. Creating PRs from Actions must be turned on in the repository settings; if it is off, it only pushes the branch and explains in the run summary. Turn it on and off with `<projinit> workflow --upgrade-pr on|off`. Clean up the upgrade PR as [4.9](TaskRule.md#49-upgrading-projinit) says.

The PR body template is `.github/pull_request_template.md`.

## 13. PR order checker

To keep "merging in PR number order causes no conflicts" of the [PR rules](PullRequestRule.md#4-merge), this checks that the PR being checked holds all commits of the open PRs with lower numbers. It is used only in CI runs on PRs.

```sh
gh pr list --state open --limit 200 --json number,headRefName,headRefOid > open-prs.json
<projinit> pr-order --pr <PR number> --open-prs open-prs.json
```

- It reports open PRs whose number is lower than the PR being checked and whose last commit is not an ancestor of `HEAD`. If the commit is not in the repository, it counts as not included.
- A problem is printed as `PR #<number being checked>:1: does not include PR #<number> (<branch>)`.

## 14. Template match checker

The common rule documents and the enforcement files (common files) are made from the ProjInit template of `version` in the settings. Documents and checkers are a pair, so this checks that they do not disagree.

- **Template match**: each common file (files independent of agents, and the files of the agents turned on in `agents` in the settings) is compared with the running checker's template filled with the setting values (the new copy). [Fixed files](TaskRule.md#49-upgrading-projinit) must equal the new copy. A file that may be changed must equal the new copy, or it is accepted as a user change if the base copy (`.projinit/base/`) equals the new copy. If the base copy differs from the new copy (only the version in the settings was raised), remake it with `upgrade` or `<projinit> init --refresh-common`. A common file with conflict marks (`<<<<<<<`) left and questions in `.projinit/questions.md` are problems. A placeholder whose value is not in the settings is also a problem.
- **Skill format**: for each [procedure skill](TaskRule.md#416-procedure-skills), the frontmatter's `name` must equal the folder name and there must be a `description`. If both agents are used, a skill in both folders must have the same body after the frontmatter, and common skills must be in both.
- **Team role definitions**: with the team on, the role definitions of each agent in use (`evaluator` and `worker-<k>` in `.claude/agents/`, `.codex/agents/`, `.agents/agents/`) must equal the content made from the settings. A role definition projinit made (with the mark on the first body line) that is not in the current settings is a problem. When the team spec changes, `<projinit> team` or the lead's after-edit hook remakes them.
- **Version match**: the running checker's version must equal `version` in the settings. If the settings give a run command (`projinit.command`), the version is taken as not pinned and this is skipped.

## 15. Material folder checker

Checks the [material folder rules](MaterialRule.md). Skipped if there are no material folders.

- **List**: if `legacy/` has files, the list document `knowledge/semantic/Legacy.md` must exist. Every file in the folder must be covered by a link in the list document. `reference/` is not checked for a list ([list documents in the material folder rules](MaterialRule.md#2-list-documents)). Linking the file itself or a folder inside the material folder that holds it counts as covered. The material folder rules and the index point at the list documents with optional links. Whether a list document is reachable from the index is checked by the orphan check of the [document link checker](#3-document-link-checker).
- **Archive unchanged**: inside a `legacy/<name>/` folder committed in `HEAD`, changes in the working tree and the stage (edits, deletes, moves, new files) are reported as problems. Skipped if it is not a git repository or has no commits. Adding a new legacy project as a new subfolder is allowed.
- **Local material**: if `private/` has files, they must be left out of git (`.gitignore`; this catches a deleted line that init and upgrade put in) and must not be tracked or staged. Skipped if it is not a git repository.
- **No nested repositories**: a `.git` under `legacy/` is reported as a problem.

## 16. Session start notice

`<projinit> context` is not a check; it prints the notice the Claude Code SessionStart hook puts into the agent's context ([session start notice in the material folder rules](MaterialRule.md#6-session-start-notice)). Also, if the git setting `core.hooksPath` is empty and `.githooks/` exists, it sets it to `.githooks` and prints that it did. When a session starts from a fresh clone, as a cloud session does, this setting is missing and the git hooks do not run. If another value is already set, it is not changed.

- If `reference/` and `private/` have no files, it prints nothing.
- If `private/` has files, it prints the number and paths of the local material and the caution not to commit or link it and to move only decisions that may be public into documents.
- If `reference/` has files, it prints the number of pieces with a note to find and read related material when starting a task. Then, if the list document `Reference.md` exists, it prints its entries, and the paths of material the list does not cover. Entries and paths are printed up to 100 each, and the rest only as a count.
- Even with a settings error or a document it cannot read, it ends with exit code 0, so as not to block the session.


## 17. Memory search

`<projinit> memory search "<query>"` is not a check; it is the command the agent uses to find past decisions and events. The steps for searching are the [`recall` skill](TaskRule.md#416-procedure-skills).

```sh
<projinit> memory search "<query>" [--kind semantic|episodic] [--limit 10] [--all]
```

- Where it searches: semantic is the items of the [facts list](TaskRule.md#611-facts-list) and the `##` sections of documents in the semantic folder; episodic is the events of event records, the `###` sections of ongoing, done and archive records, and the `##` sections of other episodic documents. Rules (procedural) and plans (prospective) are read directly.
- The query is words split by spaces, and each word finds words that start with it (`index` also finds `indexes`). A unit is in the results if any word matches, and units with more matches come first. Other words with the same meaning are not found, so change the query and search several times.
- Replaced fact items show up only with `--all`.
- Each result is `<file>:<line> <ID> [<kind>] <date>` and one line of the matching part. When using a result as a basis, open that line and read the original text.
- No index file is saved; it is built anew from the documents on every search. Nothing extra needs installing.

## 18. Team hooks

When the lead and worker team is on, team hooks are added to the hook settings of each agent in use, and they call the commands below. Events and answers are named as in Claude Code. Antigravity checks the report when it is sent to the lead ([team rules](TeamRule.md)). These hooks are added to the template by the settings, so the template match check looks at them too. The input is the hook's JSON. If the team is off, or the input's `agent_type` is empty or not a role or the evaluator, they do nothing and end with exit code 0.

- `<projinit> team-board`: called from SubagentStart and PostToolUse. If the blackboard content differs from what that agent last received (always at the start), it puts the whole blackboard into that agent's context. The hash of what was received is kept inside the git folder (`.git/projinit/team/seen/<agent_id>`), so it is not committed. If there is no blackboard, nothing goes in. For a worker slot, it also puts in the role given to that slot and its scope at the start. If the lead edits `projinit.toml` with an edit tool, it remakes the common files and role definitions to fit the spec.
- `<projinit> team-guard`: called from PreToolUse. It enforces the [scopes of the team rules](TeamRule.md#2-settings-and-scope). The lead uses Edit, Write and NotebookEdit only inside the lead's write scope. A worker (slot `worker-<k>`, taken as the role the spec gives the slot) uses Read, Grep and Glob only in the shared reads and its own scope, and Edit, Write and NotebookEdit only in its own `paths`; the evaluator may read anything but cannot write. It blocks git write commands (`commit`, `push`, `add`, `restore`, `rm` and others) of workers and the evaluator. Slots with no role and subagents that are neither slots nor the evaluator cannot write. When it blocks, it gives exit code 2 and the reason. Grep and Glob with no path are taken as the whole project root.
- `<projinit> team-report`: called from SubagentStart and SubagentStop. At the start, it marks that worker or the evaluator as at work (inside the git folder, `.git/projinit/team/running/<agent_id>`). At the end, it checks the last answer and, if it is wrong, blocks with exit code 2 and gives the reason. For a worker it checks the six fields of the [report](TeamRule.md#4-report), the `Result` value, the task ID assigned to that role on the blackboard, whether the changed files are inside its `paths` and really changed, whether the checks are empty with `Done`, and (once) whether the shell wrote files outside its scope. For the evaluator it checks the six fields of the [evaluation](TeamRule.md#5-evaluation) (`Decisions to raise` may be left out), the `Verdict` value, whether the worker is a role, and for Reject the reject reason and what to fix. On a pass or with `stop_hook_active`, it removes the at-work mark.
- While a worker or the evaluator is at work (leaving out marks unchanged for over an hour), the lead's Stop check skips the checks and passes.

## 19. Record commands

These commands write task management records in the format of the [task management rules](TaskRule.md#6-document-formats). Records written by hand are checked for the same format by the [task management checker](#6-task-management-checker). A command does not write if the check before writing fails, and undoes the write if the check after writing fails.

```sh
<projinit> task start|log|decide|files|done|cancel|show|fold <task ID> …
<projinit> issue add|done …
<projinit> event add <kind> <summary> --task <task ID> …
<projinit> fact add|replace …
<projinit> run start|stop|resume|end …
<projinit> tasks [--ready] [--json]   # Tasks and their fields, tasks that can start now
<projinit> handoff                    # The state a new session carries on from (also in the session start notice)
```

See the options with `<projinit> <command> --help`.

- `task start <task ID> [--basis] [--refs] [--issue] [--plan]…` changes the roadmap or issue line to `[~]` and makes the ongoing record (fields, `Plan`, the start line of `Progress`). It does not start light issues.
- `task log`, `decide` and `files` add lines to that section of the ongoing record and delete the placeholder line of that section. `--from-git` puts in the files changed since that record was first committed (task management documents left out).
- `task done <task ID> --result <text> --facts <text> --canon <text> [--verify <text>]` must pass the batch check if there is no `--verify`. It fills in the facts list step line, `- None` in empty sections, the changed files (if empty, the files above, or only the staged ones if anything is staged), the result, the verification and `Finished`, moves it to the top of Done, changes the issues linked to that task to `[x]`, and [archives](TaskRule.md#47-archiving-done-records) if the milestone closes. `task cancel` adds `(Cancelled)` at the end of the line, changes it to `[x]`, writes the reason in the result and moves it. `task show` shows the ongoing list or one record.

- In a linked worktree of a project with the Orca link on, `task` commands write only the per-task record fragment (`knowledge/episodic/tasks/<task ID>.md`), and after the merge, `task fold` in the main working tree folds the fragment into the records and the roadmap or issues.
- `issue add` adds an issue with the next number (`H` with `--hotfix`) (`--light` for light, `--link` for a linked task). `issue done` closes a light issue.
- `event add` writes in the event record of the [milestone in progress](TaskRule.md#414-event-records) with the next number, and if the document does not exist, makes it and links it from the index. Unless it is `User request` or `User decision`, it needs `--by` and `--to`; for `Rejected`, it needs `--criterion` and `--fix`.
- `fact add` writes the item with the next number, and `fact replace` writes a new item and `Replaced` on the old item. `run` starts, stops and resumes the current run of the [autonomous run log](TaskRule.md#69-autonomous-run-log), and `end` moves it to one line of past runs.
- Every command takes `--root`, `--date YYYY-MM-DD` and `--json`. With `--json`, it gives `{"ok": true, "result": {"id", "changed"}}` or `{"ok": false, "problems": [{"path", "line", "message"}]}`. The exit code is 0 (wrote), 1 (did not write) or 2 (usage error).

## 20. Rule change gate

Checks commits that change rule documents (`knowledge/procedural/**`, the entry document, skills and commands). It keeps rules from only growing, from being deleted without a person's approval, and from loosening together with the checks that judge them. Commits that do not change rule documents are not looked at.

| Gate | What it blocks | When it looks |
| --- | --- | --- |
| Size | Growing the rule documents further while they are over 1.5 times the base copy (`.projinit/base/`) in total, one commit growing them by more than 4,000 bytes | `check`, pre-commit |
| Split | One commit changing rule documents together with check settings (`.githooks/**`, `.github/workflows/**`, `.claude/settings.json`, `.codex/hooks.json`, the setting `rules.check_paths`) | `check`, pre-commit |
| Keeping | Commands (`projinit …`), file paths, document links or section numbers in the old text disappearing | commit-msg |
| Protection | The text of a section whose first line is `<!-- projinit: protected -->` changing | commit-msg |

- Keeping and protection pass if the commit message has `Rule candidate: R<n>`, that [review queue item](TaskRule.md#68-review-queue) is `[x]`, and the review result is `Changed` or `Decision`. A candidate can be used in one finished commit only; if `Changed`, the commit subject must have its task ID.
- Files exactly as written by commands that rewrite common files, such as `upgrade` and `init --refresh-common`, and merge commits skip the gate.
- If blocked, split the commit, shorten the text, or raise it as a rule candidate and get the user's decision.
