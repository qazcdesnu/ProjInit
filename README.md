# ProjInit

[한국어](README.ko.md)

ProjInit sets up a repository so that Claude Code, Codex and Antigravity work by written rules, and checks that they keep them. You start a project with one command or one sentence. The agent then writes the plan with you and works task by task, and hooks, git hooks and CI catch every broken rule.

> Status: the latest release is `v1.2.1`. Progress is in the [roadmap](knowledge/prospective/Roadmap.md).

## Why use it

Coding agents forget rules, lose past decisions between sessions, and let documents and code drift apart. ProjInit fixes this inside the repository, with no outside service.

- **Rules are documents, and machines enforce them.** The entry document `AGENTS.md` leads to every rule. Checks run when the agent edits a document, when it ends its turn, when you commit, and when a PR opens. A failure says how to fix it. Nobody has to remember to run anything.
- **Documents come first.** The agent writes the design first, then the code. Documents link to code symbols and code points back with `@doc:` comments, in Python, JavaScript, TypeScript, Rust, C, C++, Go and Java.
- **Work has IDs and records.** Every task has an ID from the roadmap or the issues. Commands write the task records, events and decisions in the right format, so a new session picks up where the last one stopped.
- **The same rules in Claude Code, Codex and Antigravity.** All of them read `AGENTS.md` and get the same checks. You can start with one and add another later.
- **It keeps up.** `projinit upgrade` brings a project to a new version and keeps your own edits to the rules.

## Quick start

You need [uv](https://docs.astral.sh/uv/) and git for the terminal path. The other two paths need only a GitHub account and Claude Code. See [Requirements](#requirements).

### 1. Use the template repository

Open [projinit-template-en](https://github.com/qazcdesnu/projinit-template-en) and press **Use this template**. You get an initialized repository in your account. Open it in Claude Code and type `/start`.

### 2. Paste one sentence into Claude Code on the web

Make an empty repository on GitHub, open it in [Claude Code on the web](https://claude.ai/code), and paste this sentence.

```text
Initialize this repository with ProjInit. Run `uvx --from git+https://github.com/qazcdesnu/ProjInit@v1.2.1 projinit init --language en`, then read AGENTS.md and start the first task (/start).
```

### 3. Run it in a terminal

```sh
uvx --from git+https://github.com/qazcdesnu/ProjInit@v1.2.1 projinit init --language en --root ~/my-project
cd ~/my-project
claude
```

Then type `/start` (`$start` in Codex). Codex runs only the hooks you have trusted. After you trust the folder, the 'Hooks need review' screen appears: choose 'Trust all and continue' (ProjInit has 3 hooks, or 8 with the team on; if someone else made the repository or the number differs, look at the commands under 'Review hooks' first). If you skipped the screen, type `/hooks` and press `t`. In Antigravity, open the folder, trust it (hooks run only in a trusted folder), then type `/start`. The first run downloads ProjInit and its grammar packages, so it takes a while. Later runs use the cache.

Useful options: `--agent claude --agent codex` to use Codex too (`--agent antigravity` for Antigravity; give every agent you use), and `--repository <address>` if you already have a remote repository. Without it, set `template.repository` in `projinit.toml` later and run `projinit init --refresh-common`.

### What happens after `/start`

The agent asks one thing: what you want to make. A sentence or two is enough, and you need not decide what you do not know yet. It then writes the product vision and the first roadmap with you.

Before the first milestone, it shows these settings and asks about them. Say "keep all defaults" to move on, or pick the ones to change. To see them again later, say "show the setup guide again" or type `/guide`.

<!-- projinit:help setup -->
| Setting | Plain description | Default |
| --- | --- | --- |
| Reference material `reference/` | Where material you keep consulting during development (specs, papers, saved web pages) goes | Empty |
| Legacy project `legacy/` | Put in a project done without ProjInit and the agent starts from it | Empty |
| Local material `private/` | Where material that must not go into the repository (contracts, internal documents) goes. Never committed | Empty |
| Workflow (PR unit, question timing) | Choose whether to check each task or leave a whole milestone to the agent. | Per task, ask now |
| Team | Several agents split the work and an evaluator reviews it. It costs about twice as much. | Off |
| Feedback | Writes up problems of ProjInit itself and sends them to the ProjInit repository. Sent only when you approve. | Off |
| Supported agents | Choose which of Claude Code, Codex and Antigravity to use. You can add or remove one later. | Claude Code only |
| Upgrade | When a new ProjInit version comes out, bring the project's rules and checks up to it. | - |
| Language | The language of the documents, records and command messages. Set at init and cannot be changed later (`language` in `projinit.toml`) | The value chosen at init |
<!-- /projinit:help -->

The agent commits the first task and opens a PR.

## What init makes

| Kind | Files |
| --- | --- |
| Entry document | `AGENTS.md`, and `CLAUDE.md`, which brings it into Claude Code with `@AGENTS.md` |
| Rule documents | `knowledge/procedural/`: documentation, code, pointer, task, commit, PR and material folder rules, and the verification tools |
| Task documents | `knowledge/index.md`, `knowledge/prospective/Roadmap.md`, `knowledge/prospective/Issue.md`, `knowledge/episodic/Ongoing.md`, `knowledge/episodic/Done.md` |
| Settings | `projinit.toml` |
| Automatic checks | hooks in `.claude/settings.json` (`.codex/hooks.json` for Codex, `.agents/hooks.json` for Antigravity), `.githooks/pre-commit`, `.githooks/commit-msg`, `.github/workflows/verify.yml`, `.github/pull_request_template.md` |
| Skills | `start`, `guide`, `workflow`, `review`, `facts`, `events`, `recall`, `feedback` in `.claude/skills/` (`.agents/skills/` for Codex and Antigravity, one shared set), and `team-setup` |
| Team (when on) | the evaluator and worker slots in `.claude/agents/`, the team hooks, the `team-assign` and `team-review` skills |

The knowledge store `knowledge/` has four folders: `procedural/` (rules), `semantic/` (facts and designs), `episodic/` (task records and events) and `prospective/` (roadmap, issues, review queue).

Init does not write documents about your project, such as the product vision or the design. You write those with the agent, starting with `/start`. The full layout is in the [template layout design](knowledge/semantic/design/Templates.md).

## Day-to-day use

1. **Give a task.** Say "Do M1-T2" or "Take the next task". The agent starts it with `projinit task start`, which refuses while a dependency is unfinished.
2. **Design, then code.** The agent reads only the rules it needs, writes or updates the design document, then writes the code.
3. **Checks run on their own.** Right after a document edit, at the end of each turn, on commit (pre-commit, commit-msg) and on the PR (GitHub Actions).
4. **Finish.** `projinit task done` moves the record to the done list and runs the task's done-when command. It also lists document sections whose linked code changed but the text did not (or the other way round).
5. **Review and merge.** Each task gets its own branch, commits titled with the task ID, and one PR. You review and merge.

A new session picks up the work from the records. When a task starts, the agent searches past decisions and events by itself (`recall`).

### Help and status

All guidance comes from one set of help. Ask the agent (`/guide`) or use the terminal; the text is the same.

```sh
projinit help            # topic list
projinit help team       # one topic: what it is, when to use it, default, how to change
projinit status          # current settings and what to do, on one screen
```

<!-- projinit:help topics -->
| Topic | Title | Description |
| --- | --- | --- |
| `start` | Start | Initialize a folder and start the first task. |
| `setup` | Setup guide | Before the first milestone starts, the agent shows the settings and asks about them. |
| `workflow` | Workflow | Choose whether to check each task or leave a whole milestone to the agent. |
| `materials` | Material folders | The three folders where you put material for the agent: `reference/`, `legacy/`, `private/`. |
| `team` | Team | Several agents split the work and an evaluator reviews it. It costs about twice as much. |
| `agents` | Supported agents | Choose which of Claude Code, Codex and Antigravity to use. You can add or remove one later. |
| `upgrade` | Upgrade | When a new ProjInit version comes out, bring the project's rules and checks up to it. |
| `feedback` | Feedback | Writes up problems of ProjInit itself and sends them to the ProjInit repository. Sent only when you approve. |
| `rules` | Changing rules | Pick rule candidates from repeated problems, and put into the rules only what the user decides. |
| `memory` | Memory | Past decisions, events and task records all stay in the repository's documents and are found by search. |
| `checks` | Checks | Checks whether the rules were kept, automatically, and tells how to fix a failure. |
| `terms` | Terms | Explains, one line each, the words in the ProjInit documents and help. |
<!-- /projinit:help -->

In a project folder, `projinit` stands for the project's run command: `uvx --from git+https://github.com/qazcdesnu/ProjInit@v<version> projinit`, with the version in `projinit.toml`. The commands the help shows already use it.

## Material folders

Put material for the agent in these folders. The agent reads it first in the first task, and a hook lists it at every session start.

| Folder | What goes in | Committed |
| --- | --- | --- |
| `reference/` | Material you keep consulting: research notes, specs, papers, API docs, saved web pages | Yes |
| `legacy/<name>/` | An earlier project done without ProjInit. The agent starts from it and never changes it | Yes |
| `private/` | Local material that must not be committed: contracts, internal documents, customer data samples | No |
| `localdata/` | Data your program makes or uses: local database, cache, run results | No |
| Outside the repository | Secrets: API keys, passwords, certificates, tokens. Keep them in a user settings folder or a secret store | - |

For example, to start with a spec and an old project:

```sh
mkdir -p ~/my-project/reference ~/my-project/legacy
cp ~/Downloads/payment-api.pdf ~/my-project/reference/
rsync -a --exclude .git --exclude node_modules ~/old-project/ ~/my-project/legacy/old-project/
uvx --from git+https://github.com/qazcdesnu/ProjInit@v1.2.1 projinit init --language en --root ~/my-project
```

- The agent reads text, markdown, CSV, JSON, PDF and images. Convert Word, Excel, PowerPoint and HWP files to PDF, markdown or CSV first.
- The agent keeps what each reference is for in `knowledge/semantic/Reference.md`. When its own web research backs a decision, it saves a note in `reference/research/`.
- Add material any time. The easiest way is to tell the agent: "I put the payment API spec in reference. Use it for the payment feature design".
- `.gitignore` already has `/private/` and `/localdata/`, and a check blocks committing files there. Documents do not link into `private/`.
- Files in `private/` still go to the model when the agent reads them. Do not put secrets there; the checks and upgrade warn about names that look like secrets (`.env`, `*.pem`, `*.key` and so on). Other computers and cloud sessions do not have this folder.
- Folder names are in `[paths]` of `projinit.toml`. To keep app data elsewhere, set `data = "var/app-data"`; to use no data folder, set `data = ""`.

The rules are in the [material folder rules](knowledge/procedural/MaterialRule.md).

## Handing over long work

By default the agent does one task, opens a PR and comes back. To hand over a whole milestone, change two settings with `/workflow` (`$workflow` in Codex) or the command below.

| Setting | Value | Meaning |
| --- | --- | --- |
| PR unit `pr_unit` | `task` (default) | One branch and one PR per task. |
| | `milestone` | One branch and one PR per milestone. The agent does the milestone's tasks in order. |
| Question timing `questions` | `now` (default) | Stop and ask as soon as something needs deciding. |
| | `batch` | Decide easy-to-change things by the recommendation, go on, and ask them all at the end of the PR unit. |

```sh
projinit workflow                                      # show the current values
projinit workflow --pr-unit milestone --questions batch
```

- Say "Take M2 to the end". While tasks are left in the scope, the Stop hook keeps the agent working. The run is logged in `knowledge/episodic/AutonomousRunLog.md`.
- Deferred decisions (names, wording, defaults) go to `knowledge/prospective/ReviewQueue.md`. Decisions about outside services, cost, deleting, security and public interfaces are never deferred; they stop that task.
- At the end, the agent asks about deferred decisions one at a time. Review them yourself with `/review`.
- The agent stops and says why when everything left is blocked by a decision, when it cannot fix the same check failure, or when it needs to ask and the timing is `now`. Say "go on" to continue or "stop here" to quit.
- The PR unit changes only on a branch that fits the new unit; the command explains if not. The question timing can change at any time.

Optional fields under a roadmap task let the machine judge order and completion:

```markdown
- [ ] M2-T3 Payment API error handling
  - Depends on: M2-T1
  - Write scope: `src/api/**`, `tests/api/**`
  - Done when: `uv run pytest tests/api`
```

`projinit tasks --ready` shows the tasks that can start now. The rules are in sections 4.10 to 4.13 of the [task management rules](knowledge/procedural/TaskRule.md) and section 6 of the [PR rules](knowledge/procedural/PullRequestRule.md).

## Upgrading

Run the new version's upgrade in the project folder.

```sh
uvx --from git+https://github.com/qazcdesnu/ProjInit@v<new version> projinit upgrade --dry-run   # only show what would change
uvx --from git+https://github.com/qazcdesnu/ProjInit@v<new version> projinit upgrade
```

Then tell the agent: "Register the ProjInit upgrade as a task and commit it". Or just say "Upgrade to the new ProjInit version" and let the agent do all of it.

- It refuses if there are uncommitted changes. Commit them, or put them aside with `git stash -u` and bring them back with `git stash pop` after committing the upgrade.
- You may edit the entry document, rule documents, skills, the PR template and `.claude/settings.json`. An upgrade merges your edits onto the new version (3-way merge, with the base copy in `.projinit/base/`). The git hooks, CI (`verify.yml`) and team role definitions enforce the checks, so do not edit them.
- If your edit and the new version clash, the upgrade leaves the file alone and writes a question in `.projinit/questions.md`. Checks block until it is answered; the agent asks you each question and fixes the file.
- An upgrade never changes your document index (`knowledge/index.md`). If the new version adds a document, it tells you the line to add.
- Old projects are moved forward too: from 0.4 or earlier, `docs/` moves into `knowledge/`; from 0.8 or earlier, the entry document becomes `AGENTS.md`.

**Upgrade PR.** When a new version comes out, GitHub Actions opens an upgrade PR (`.github/workflows/projinit-upgrade.yml`, on by default). Turn on "Allow GitHub Actions to create and approve pull requests" in Settings → Actions → General. On that PR's branch, say "Tidy up this upgrade PR". To turn it off: `projinit workflow --upgrade-pr off`.

### What 1.x keeps

From 1.0, these do not break within 1.x:

- the settings keys in `projinit.toml` and their meaning, including `[feedback]` and `[team]`;
- the four folders of `knowledge/` and the paths of the common documents (including `Board.md`, excluding `TeamRule.md`);
- the record formats: task IDs, ongoing and done records, task record pieces (`knowledge/episodic/tasks/<ID>.md`) and `task fold`, event records, the facts list, and the basic assignment format of the blackboard (`Board.md`);
- the pointer syntax: document-to-symbol links, `@doc:` and `@stub:`;
- the names, options, exit codes and `--json` output of the commands people use (including `team` and `init --team`), the record commands (`task`, `issue`, `event`, `fact`, `run`) and the commands hooks call (`check`, `commits`, `commit-msg`, `pr-order`, `context`);
- upgrades do not change your documents and do not lose your edits to managed files;
- feedback is `off` by default, never sent automatically, and always shown in full before sending.

Not promised: team internals (role bodies, evaluation method, report wording, internal team hooks `team-board`/`team-guard`/`team-report`, `TeamRule.md`), the Orca integration, the wording of messages and help, the Python functions and modules, and the wording of rule documents (their paths and section numbers are kept).

If a promised name has to change, the new name is added and the old one keeps working through 1.x. `upgrade` moves settings to the new name. Removal happens only in 2.0. A test compares the public surface with a saved list, so nothing on it disappears by accident. Details: `projinit help upgrade` and the [compatibility design](knowledge/semantic/design/Compatibility.md).

## Using it in the cloud

Claude Code on the web and cloud sessions of the mobile app work as they are, because the rules and memory live in the repository. A few things differ.

- Cloud sessions work on `claude/…` branches. Those skip the branch name check, and the task ID is checked in the PR title instead. For other branch names, add a pattern to `[workflow] host_branches`.
- The session start hook sets the git hooks path, which a fresh clone lacks.
- The cloud's GitHub proxy blocks `gh pr create`, so the agent makes PRs with `gh api`, or you press Create PR in the session.
- Tags cannot be pushed from the cloud. Make tags and releases on your own computer.
- `private/` is not in the cloud.
- The team works only in a session opened with one repository.

## Working as a team

> Off by default. When on, it works in every agent you use: Claude Code, Codex and Antigravity. It costs about twice as much as working alone. Small or sequential tasks are better done alone.

One session (the lead) splits the work and hands it to subagents (workers). An evaluator subagent reviews each worker's report before the lead accepts and commits it.

**Use it only for big milestones.** On tasks one agent finishes in a few minutes, three comparisons showed the same quality at 1.9 to 2.6 times the cost ([team design](knowledge/semantic/design/Team.md), section 11).

Say "Let's work as a team" (`/team-setup`). The lead sets roles and scopes, turns the team on, and tells you what it decided. **Only the first time, open the session again**, because worker slots and team hooks load at session start. In Codex, approve the team hooks once in `/hooks`. Then say "Work on M2".

- The lead writes assigned work in `knowledge/episodic/Board.md` and starts workers whose write scopes do not overlap at the same time. So turning the team on sets the PR unit to `milestone`.
- Hooks keep each worker inside its role's scope and block git writes. Only the lead commits.
- The lead changes roles and scopes itself and tells you why. To steer it, just say so: "Split the frontend into two: screens and styles".

To change it yourself, use the commands or edit `[team]` in `projinit.toml`.

```sh
projinit team role add core --paths "src/core/**" "tests/core/**" --description "Calculation functions"
projinit team set --slots 6   # number of worker slots (default 4)
projinit team on              # team off to turn it off; init --team to start with it on
projinit team                 # the current spec and the role of each slot
```

The rules are in the [team rules](knowledge/procedural/TeamRule.md).

## Using it with Orca

[Orca](https://github.com/stablyai/orca) is a desktop app that makes one git worktree per task and runs Claude Code and Codex side by side. ProjInit checks each worktree when Orca makes or removes it, and keeps the records of several worktrees from clashing when they merge. The Orca integration is not part of the 1.x compatibility promise.

**1. Install Orca and turn off what you don't want.** Install it with `brew install --cask stablyai/orca/orca` (the Homebrew package named just `orca` is a different tool). On first start, Orca does the following without asking.

| What Orca does | How to turn it off |
| --- | --- |
| Writes its own hooks and status line to `~/.claude/settings.json` and `~/.codex`, and marks those hooks as trusted in the Codex config | The hooks report agent state inside Orca and do nothing outside it. They run alongside ProjInit's hooks. To remove them: `orca agent hooks off`, or Settings → Agents → Agent status hooks. Orca then reads agent state from the screen |
| Launches agents with no permission checks (Claude Code in Bypass Permissions mode). ProjInit's hooks still run, but risky commands run without asking | In Settings, make agent permissions follow the agent's own settings (`agentPermissionDefault` set to `own`). Agents then follow project permission files such as `.claude/settings.local.json`; list that file in `.worktreeinclude` to copy it into new worktrees |
| Sends usage statistics | Settings → Privacy → Share anonymous usage data, or `ORCA_TELEMETRY_DISABLED=1` |
| Updates the installed Claude Code and agent CLIs | Settings → Check for agent CLI updates |
| Allows publishing results as public links | Settings → Allow publishing public artifact links |

Its mobile and cloud features send code outside. ProjInit does not rely on them.

**2. Turn on the integration.** Add this to `projinit.toml`, run `projinit init --refresh-common`, and commit.

```toml
[integrations.orca]
enabled = true
```

- `orca.yaml` appears. When Orca makes a worktree, `projinit worktree setup` checks the hooks and the run command. When Orca removes one, `projinit worktree archive` reports unfinished work. Orca asks once to approve these commands.
- `.worktreeinclude` appears. List the git-ignored files to copy into new worktrees, one per line (for example `private/`).
- Keep the PR unit at `task`, since each worktree gets its own branch and PR.

**3. Make a worktree per task,** in the Orca app or with the CLI. The CLI needs the Orca app (or `orca open`) running. The worktree name becomes the branch name, so use `<lowercase task ID>-<description>`.

```bash
orca repo add --path "$PWD"
orca worktree create --repo path:"$PWD" --name m1-t1-login --setup run
```

Run tasks side by side only when they don't change the same files. First finish and merge the task that sets up the structure documents and the test command (such as the first code task). Otherwise two agents each decide the structure and clash on merge.

**4. Give each worktree's agent its task,** for example "Finish M1-T1 from the roadmap by the rules and commit."

- In a worktree, record commands write only a per-task record piece (`knowledge/episodic/tasks/<task ID>.md`). The roadmap and done records change after merging.
- pre-commit and commit-msg check exactly as in the main checkout.
- Codex in its sandbox (`workspace-write`) cannot commit, because a linked worktree's git folder is outside its work folder. A person or Claude Code then commits what Codex left. For the same reason, record commands through `uv run` fail; call the installed `projinit` directly.

**5. Merge the PRs and join the records.** Merge the PRs one at a time. Then, in the main checkout, run `projinit task fold` to join the pieces into the roadmap and done records, and commit. If the merged result fails a check (for example, two agents chose different import styles), pre-commit blocks the merge commit; fix it in the merge.

**6. Remove finished worktrees** in the Orca app, or with `orca worktree rm --worktree path:<folder> --run-hooks`. The archive check runs only with `--run-hooks`.

## More features

**Plugin: use it in words.** The ProjInit repository is also a plugin marketplace. Install the `projinit` plugin to initialize, upgrade and ask about settings without a terminal. The checks themselves live in each project, so people without the plugin get the same checks.

```text
/plugin install projinit --marketplace qazcdesnu/ProjInit
```

In Codex: `codex plugin marketplace add qazcdesnu/ProjInit`, then `codex plugin add projinit@projinit`. The skills are `projinit-init`, `projinit-upgrade` and `projinit-help`.

**Finding past decisions.** Everything stays in the repository's documents. Search them with:

```sh
projinit memory search "search index embedding" --kind semantic
```

It matches words by prefix (`index` finds `indexes`), not by meaning. There is no index or embedding model to install.

**Keeping documents and code in step.** `projinit trace` follows the links between document sections and `@doc:` comments.

```sh
projinit trace src/app.py#login                              # the document section behind this function
projinit trace knowledge/semantic/design/Auth.md#2-login     # the symbols that build this section
projinit trace --all --json                                  # every pointer
```

**Rules that learn from the project.** Blocked work, stop-limit hits, files changed again after an upgrade and rejected workers are kept as signals in `.git/projinit/signals.jsonl`, on this computer only.

```sh
projinit rules usage             # per rule section: work it helped, work it blocked, bypasses
projinit rules candidates --add  # turn repeated problems into rule candidates in the review queue
```

You decide candidates with `/review`. A gate limits how fast rule documents grow and blocks deleting rule content without a decided candidate.

**Feedback to ProjInit.** When a problem of ProjInit itself repeats, the agent can write it up for the ProjInit repository. It is off by default.

```sh
projinit feedback --mode batch   # off (default), batch (together when the PR unit ends), now
```

The agent filters the draft (emails, key-like text, absolute paths, the project name), shows you the whole text, and sends it only after you approve.

## Commands

`projinit --help` lists the commands people use, the commands agents use, and the commands hooks and CI call. The commands people use:

<!-- projinit:help commands -->
| Command | What it does |
| --- | --- |
| `projinit init` | initialize a folder or make the common files again |
| `projinit upgrade` | move an initialized project to a new ProjInit version |
| `projinit help` | show help by topic |
| `projinit status` | show the settings and the work now on one screen |
| `projinit workflow` | show or change the workflow (PR unit, question timing, upgrade PR) |
| `projinit team` | turn the team on and off, show or change roles and worker slots |
| `projinit check` | run all checks and the project tests at once |
| `projinit memory` | find past decisions, events and task records |
| `projinit rules` | count how rules are used and pick rule candidates |
| `projinit feedback` | change the feedback mode, and handle and send drafts |
| `projinit tasks` | show the state of tasks and the tasks you can start now |
| `projinit trace` | ask for the pointers between document sections and code |
<!-- /projinit:help -->

See each command's options with `projinit <command> --help`. Agents write records with `task`, `issue`, `event`, `fact` and `run`; these keep the format and roll back if a check fails. The checks and the settings file format are in the [verification tools](knowledge/procedural/VerificationTools.md).

## Requirements

- [uv](https://docs.astral.sh/uv/): runs ProjInit and the checks
- git
- [Claude Code](https://code.claude.com/), Codex, or [Antigravity](https://antigravity.google/)
- GitHub CLI `gh`: for making PRs (optional)

It runs on macOS, Ubuntu and Windows; CI checks the path from init to the first commit on all three. On Windows:

- You need [Git for Windows](https://gitforwindows.org/). The git hooks, done-when commands and check commands run with its `sh`.
- If the first commit says the hooks are not executable, run `git update-index --chmod=+x .githooks/pre-commit .githooks/commit-msg` once.
- Whether Claude Code, Codex and Antigravity on Windows call the hooks has not been checked yet.

## Developing ProjInit

ProjInit is developed by the same rule system it makes. Start from the [entry document](AGENTS.md), the [document index](knowledge/index.md) and the [product vision](knowledge/semantic/ProductVision.md).

```sh
git clone git@github.com:qazcdesnu/ProjInit.git
cd ProjInit
git config core.hooksPath .githooks
uv sync
uv run projinit check
```

`projinit check` runs the unit tests (`tests/unit/`) and the scenario tests (`tests/scenario/`), which make real projects and break rules on purpose. The common rule documents come from `src/projinit/templates/<language>/` (`ko` and `en`). To change a common rule, edit the template, then run `uv run projinit init --refresh-common`. The structure is in the [system structure](knowledge/semantic/Architecture.md).
