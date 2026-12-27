# ProjInit

[한국어](README.ko.md)

ProjInit is **a tool that initializes Claude Code and Codex projects**. It lays a system of rules on two axes, documents and code, into an empty repository. Open Claude Code there and type `/start`, and Claude asks what project you want to make and starts the first task. The goal is to work the same way in any project. It also works on Claude Code on the web, without a terminal.

> Status: the latest release is `v0.16.0`. Progress is in the [roadmap](knowledge/prospective/Roadmap.md).

## What it does

An initialized project has these from the start.

- **Documents first**: write the documents first, then write code as they say. The entry document `AGENTS.md` leads to every rule document. Claude Code reads the same document through the `@AGENTS.md` line in `CLAUDE.md`.
- **Document ↔ code pointers**: documents point at symbols in code, and code points at the documents behind it. This works whatever the language (Python, JavaScript, TypeScript, Rust, C, C++, Go, Java).
- **Task IDs and records**: every task starts and ends with an ID from the roadmap or the issues, and leaves ongoing and done records.
- **Commit and PR rules**: commit titles start with the task ID, and each task gets its own branch that is merged through a PR. When you hand over long work, use `/workflow` (`$workflow` in Codex) to set the PR unit to `milestone` and the question timing to `batch`. The agent then works alone to the end of the milestone and asks its questions together at the end.
- **Material folders**: material you consult during development goes in `reference/`, an earlier project done without ProjInit goes in `legacy/`, and material that must not go into the repository goes in `private/`. Every session start tells Claude about the reference material, and checks keep legacy projects unchanged after they go in and keep local material out of commits.
- **Automatic checks**: the rules are checked right after Claude changes a document (quick check), when it ends its turn (Stop hook), when you commit (pre-commit, commit-msg) and when a PR is opened (GitHub Actions). A failure comes with how to fix it. Nobody has to remember to run the checks.
- **Record commands**: the agent writes task records, issues, events, and facts and decisions with the `projinit task`, `issue`, `event` and `fact` commands. You need not remember numbers or formats, and a wrong write is rolled back by the command.

## Getting started

### Start on the web (no terminal)

Make an empty repository on GitHub, open it in [Claude Code on the web](https://claude.ai/code), and paste this sentence.

```text
Initialize this repository with ProjInit. Run `uvx --from git+https://github.com/qazcdesnu/ProjInit@v0.16.0 projinit init --language en`, then read AGENTS.md and start the first task (/start).
```

Claude initializes the repository and asks what you want to make. A sentence or two, or whatever comes to mind, is enough, and you need not decide what you do not know. Talking with you, it writes the product vision and the first roadmap, walks you through the settings, and opens a PR.

To skip making the repository, press the **Use this template** button of the [template repository](https://github.com/qazcdesnu/projinit-template-en). An initialized repository is made in your account. Open it in Claude Code and say `/start`.

### Start in a terminal

```sh
uvx --from git+https://github.com/qazcdesnu/ProjInit@v0.16.0 projinit init --language en --root ~/my-project
cd ~/my-project
claude
```

The first run takes a while to download ProjInit and the grammar packages for each language. After that, the cache is used.

When Claude Code opens, type `/start` (`$start` in Codex). From there it is the same as starting on the web.

If you already have a remote repository, give it with `--repository <address>`. If not, later change `template.repository` in `projinit.toml` and run `projinit init --refresh-common`.

### Settings asked at the start

In the first task, after writing the roadmap and before starting the first milestone, Claude shows the settings below and asks about them. Say "keep all defaults" to move on at once, or it asks only the ones you pick, one at a time. To see them again later, say "show the setup guide again" or type `/guide`.

<!-- projinit:help setup -->
| Setting | Plain description | Default |
| --- | --- | --- |
| Reference material `reference/` | Where material you keep consulting during development (specs, papers, saved web pages) goes | Empty |
| Legacy project `legacy/` | Put in a project done without ProjInit and the agent starts from it | Empty |
| Local material `private/` | Where material that must not go into the repository (contracts, internal documents) goes. Never committed | Empty |
| Workflow (PR unit, question timing) | Choose whether to check each task or leave a whole milestone to the agent. | Per task, ask now |
| Team | Several agents split the work and an evaluator reviews it. It costs about twice as much. | Off |
| Feedback | Writes up problems of ProjInit itself and sends them to the ProjInit repository. Sent only when you approve. | Off |
| Supported agents | Choose whether to use only Claude Code or Codex too. | Claude Code only |
| Upgrade | When a new ProjInit version comes out, bring the project's rules and checks up to it. | - |
| Language | The language of the documents, records and command messages. Set at init and cannot be changed later (`language` in `projinit.toml`) | The value chosen at init |
<!-- /projinit:help -->

### Help and current state

All guidance is in one set of help. Ask Claude (`/guide`) or type it in a terminal, and the same text comes out.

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
| `agents` | Supported agents | Choose whether to use only Claude Code or Codex too. |
| `upgrade` | Upgrade | When a new ProjInit version comes out, bring the project's rules and checks up to it. |
| `feedback` | Feedback | Writes up problems of ProjInit itself and sends them to the ProjInit repository. Sent only when you approve. |
| `rules` | Changing rules | Pick rule candidates from repeated problems, and put into the rules only what the user decides. |
| `memory` | Memory | Past decisions, events and task records all stay in the repository's documents and are found by search. |
| `checks` | Checks | Checks whether the rules were kept, automatically, and tells how to fix a failure. |
| `terms` | Terms | Explains, one line each, the words in the ProjInit documents and help. |
<!-- /projinit:help -->

In a project folder, use that project's run command in place of `projinit`. It is `uvx --from git+https://github.com/qazcdesnu/ProjInit@v<version> projinit` with the version in `projinit.toml`, and the commands the help shows already have it.

## Requirements

- [uv](https://docs.astral.sh/uv/) — runs ProjInit and the checkers.
- git
- [Claude Code](https://code.claude.com/)
- GitHub CLI `gh` — for making PRs (optional)

It runs on macOS, Ubuntu and Windows. CI checks the way from install to the first commit on all three. On Windows, keep these in mind.

- You need [Git for Windows](https://gitforwindows.org/). The git hooks, the done-when commands (`Done when`) and the project's check commands run with the `sh` inside it.
- If the first commit tells you the hooks are not executable, run `git update-index --chmod=+x .githooks/pre-commit .githooks/commit-msg` once. This makes the hooks run on other operating systems and in CI too.
- Whether Claude Code and Codex on Windows call the hooks has not been checked yet.

## Details

### Using it in words, without a terminal (plugin)

The ProjInit repository is also a plugin marketplace for Claude Code and Codex. Install the `projinit` plugin to initialize, upgrade and ask about settings in words instead of terminal commands.

```text
/plugin install projinit --marketplace qazcdesnu/ProjInit
```

In Codex, install it with `codex plugin marketplace add qazcdesnu/ProjInit`, then `codex plugin add projinit@projinit`.

| skill | What it does |
| --- | --- |
| `projinit-init` | Initializes the current folder ("Initialize this folder with ProjInit") |
| `projinit-upgrade` | Shows what will change first, then upgrades to the new version ("Upgrade to the new ProjInit version") |
| `projinit-help` | Explains commands and settings from the help source (`projinit help <topic>`) |

The check hooks and procedure skills go into each project repository, not into the plugin. So people without the plugin get the same checks.

### Starting with reference material

If you gathered material before development (research notes, specs, papers, outside API docs, design drafts, sample data and so on), put it in the project folder's `reference/` and start. Just put the files in; Claude keeps the list.

```sh
mkdir -p ~/my-project/reference
cp ~/Downloads/payment-api.pdf ~/notes/research.md ~/my-project/reference/
uvx --from git+https://github.com/qazcdesnu/ProjInit@v0.16.0 projinit init --language en --root ~/my-project
cd ~/my-project
claude
```

Type `/start` and Claude reads the material first, tells you what it learned, and starts from there to write the product vision and the first roadmap with you. What each piece of material is and what it is for goes in the reference list (`knowledge/semantic/Reference.md`). What is decided from the material is written into the project documents, with the material linked as the basis.

Every time a Claude Code session starts, a hook tells Claude what material is in `reference/` (list entries and material not on the list yet). So Claude does not forget the material; when it starts a task it finds and reads related material, and writes what it consulted in the task record.

- Claude reads text, markdown, CSV, JSON, PDF and images directly. Convert Word, Excel, PowerPoint and HWP files to PDF, markdown or CSV before putting them in.
- Save web pages as PDF or markdown and put them in. For pages that change often, just give the address and it is written in the list as the source.
- If there is a lot of material, split it into subfolders by topic. Telling Claude in a line what each is for helps it pick better.
- Material is committed to the repository. Do not put secrets in it, and in a public repository put in only material that may be public.

When research Claude did with web search or outside APIs becomes the basis of an answer or decision, it saves a research note in `reference/research/` without being asked. It writes the date and sources of the research, keeping what it checked apart from what it guessed.

Add material at any time during development too. It need not be on the list, so you can put it in and commit right away. A commit message needs a task ID, so the easiest way is to ask Claude: "I put the payment API spec in reference. Use it for the payment feature design". If you say what it is for, it goes on the list; if not, Claude still knows the material is there from the next session on.

### Material only for this computer

Material that must not go into the repository but is needed while working, such as contracts, internal documents and customer data samples, goes in `private/`. Init and upgrade put `/private/` in `.gitignore` beforehand, so just make the folder and put the material in.

```sh
mkdir -p ~/my-project/private
cp ~/Documents/contract.pdf ~/my-project/private/
```

- `private/` is not committed. If you delete that line from `.gitignore` or force a file into git, a checker blocks the commit.
- Documents do not link into `private/` (not even optional links). Other computers and CI do not have those files, and a link leaves the file name behind. If you must write the basis, write only the path as plain text.
- There is no list document either. Instead, a hook tells Claude the paths of the local material when a session starts. Claude moves into the documents only the decisions from the material that may be public.
- It only stays out of the repository: when Claude reads it, its content is sent to the model. Do not put in secrets Claude must not see either, such as API keys, passwords and certificates.
- A clone on another computer has an empty `private/`. Move the material there yourself if needed.

### Starting from a legacy project

If you have a project done without ProjInit, copy it into `legacy/<name>/` of a new folder, then initialize. Leave out the legacy project's `.git`, dependencies and build output (`node_modules/`, `.venv/` and so on).

```sh
mkdir -p ~/my-project/legacy
rsync -a --exclude .git --exclude node_modules ~/old-project/ ~/my-project/legacy/old-project/
uvx --from git+https://github.com/qazcdesnu/ProjInit@v0.16.0 projinit init --language en --root ~/my-project
```

Type `/start` and Claude reads the legacy project first, and starts from what it understood to write the product vision and the first roadmap with you. From then on the legacy project is an archive and is not changed. You may put in reference material too; then Claude reads both first. The rules are in the [material folder rules](knowledge/procedural/MaterialRule.md).

### Handing over long work

Instead of checking tasks one at a time, you can hand over a whole milestone. The workflow is set by two settings.

| Setting | Value | Meaning |
| --- | --- | --- |
| PR unit `pr_unit` | `task` (default) | One branch and one PR per task. Claude comes back after finishing one task. |
| | `milestone` | One branch and one PR per milestone. Claude finishes the milestone's tasks in order and opens the PR when the milestone closes. |
| Question timing `questions` | `now` (default) | Stop and ask as soon as something needs deciding. |
| | `batch` | Decide what is easy to change later by the recommendation and go on, then ask them all together when the PR unit ends. |

The defaults are the old way of working. So if you `upgrade` from an earlier version and do not change the settings, the way of working stays the same. Without a `[workflow]` table in `projinit.toml`, the defaults are used.

1. Use `/workflow` (`$workflow` in Codex) to set the PR unit to `milestone` and the question timing to `batch`. It shows the current values and their meaning and asks what to change.
2. Hand it over like "Take M2 to the end". If you do not say the scope, it runs to the end of the PR unit (one task or one milestone). A scope longer than one task is written in `knowledge/episodic/AutonomousRunLog.md`, and while tasks are left in the scope, the Stop hook keeps Claude from stopping.
3. Decisions that come up and are easy to change later, such as names, wording and defaults, are decided by the recommendation and left in `knowledge/prospective/ReviewQueue.md` while work goes on. Decisions that must not be deferred, such as outside services, cost, deleting and security, stop only that task.
4. When the scope ends, Claude asks about the decisions it left, one at a time. To see them yourself later, type `/review` (`$review` in Codex). If you pick a different option, the fix is registered as an issue. The PR can be merged even with unreviewed decisions.

**Changing it in a terminal.** To change it without Claude, use the `workflow` command in the project folder. Run without values, it shows the current values. Use this command instead of editing `projinit.toml` by hand. The command checks that the values and the branch match.

```sh
uvx --from git+https://github.com/qazcdesnu/ProjInit@v0.16.0 projinit workflow
uvx --from git+https://github.com/qazcdesnu/ProjInit@v0.16.0 projinit workflow --pr-unit milestone --questions batch
```

The PR unit changes only on a task branch that fits the new unit. On a branch that does not fit, the command refuses and tells why. The changed settings need a commit, so ask Claude: "Commit the workflow change".

**When it stops.** If every task left is held by a decision that must not be deferred, if it cannot fix the same check failure, or if something needs asking while the timing is `now`, Claude stops and reports why, even inside the scope. Answer and say "go on", and it continues with the rest of the scope. To quit, say "stop here". The run state stays in `knowledge/episodic/AutonomousRunLog.md`.

**Changing it midway.**
- If you change to `milestone` in the middle of a milestone, Claude does all the remaining tasks of that milestone on the current task branch and opens the milestone PR.
- If you are working with `milestone` and want to merge what is done so far first, ask Claude to move the remaining tasks to the next milestone and close the current one. Then the milestone PR is opened.
- The question timing can be changed at any time and applies at once. Review items already gathered stay.

The rules are in deferring decisions, autonomous runs and reviewing together (sections 4.10, 4.11 and 4.13) of the [task management rules](knowledge/procedural/TaskRule.md), and in the PR unit (section 6) of the [PR rules](knowledge/procedural/PullRequestRule.md).

### Working as a team

> The team is an **experimental feature** and is not part of the 1.0 compatibility promise. How it works and its settings may change.

One Claude Code session (the lead) can split the work and hand it to subagents (workers), and an evaluation subagent (the evaluator) reviews the workers' work before the lead accepts it. Codex works alone as before.

Say "Let's work as a team" in Claude Code (`/team-setup`). The lead looks at the system structure and the work, sets roles and scopes, turns the team on, and tells you what it decided. It does not ask you. Only the first time you turn it on, **open the Claude Code session once more.** Worker slots and team hooks are read when a session starts. After that, say "Work on M2" as when working alone, and the lead splits and assigns the work.

- **For a small milestone, working alone is better.** On tasks one agent finishes alone in a few minutes, three comparisons showed the same quality, with the team costing 1.9 to 2.6 times as much (the measurement and reading are in section 11 of the [team design](knowledge/semantic/design/Team.md)). Bigger tasks have not been measured yet.
- **The lead changes the team.** The team spec lives in `[team]` of `projinit.toml`, and the lead edits it directly. The files in `.claude/` are remade to fit the spec on their own. If there is no role to hand work to or a scope does not fit, the lead adds a role or changes the scope and tells what it changed and why (kept in the event record as `Told user`). It does not wait for an answer.
- **No need to reopen the session.** Workers are started by giving a role to a worker slot made beforehand (`worker-1` to `worker-4` by default). The scope and report hooks read the spec every time they are called, so roles added or changed during a session can be used at once. Only more slots (`slots`) apply from the next session.
- **Independent tasks are handed over together.** Each time it assigns work, the lead picks tasks that do not depend on each other and whose write scopes do not overlap, and starts their workers at the same time. So turning the team on changes the PR unit to `milestone`, and tasks started together go into one milestone branch and one PR. Commits are still one per task. If tasks in the roadmap are written to depend on earlier ones, they are done in order.
- **To change it, just say so.** Say things like "Split the frontend into two: screens and styles" or "Let backend write docs too", and the lead changes it that way.

To change it yourself, use the commands or edit `[team]` in `projinit.toml`.

```sh
projinit team role add core --paths "src/core/**" "tests/core/**" --description "Calculation functions"
projinit team role add cli --paths "src/cli/**" "tests/cli/**" --read "src/core/**"
projinit team set --slots 6   # number of worker slots (default 4)
projinit team on              # projinit team off to turn it off; init --team to start with it on
projinit team                 # the current spec and the role given to each slot
```

```toml
[team.roles.cli]
description = "Command line"
paths = ["src/cli/**", "tests/cli/**"]
read = ["src/core/**"]
slot = "worker-2"   # if empty, it gets a free slot; after the lead edits it, a hook writes the slot to fix it
```

In a project that turned the team on with an earlier version, `projinit upgrade` changes the `.claude/agents/<role>.md` file of each role into worker slots. The role settings are used as they are.

When it is on, it works like this.

- **Assigning:** when a milestone starts, the lead sets the roles, writes the assigned work in `knowledge/episodic/Board.md` (the blackboard), and starts the workers. The scope of assigned work is written as what to do inside the role's write scope. Workers whose write scopes do not overlap work together. Work tied to a topic still being discussed with the user is assigned after the answer is settled.
- **Scope:** workers read and write only the blackboard, the rules and their own scope. Hooks block reads and writes outside the scope and git writes. When work needs research, the worker does it directly with web search and page reading and writes the sources in its report.
- **Report and evaluation:** a hook checks the format of a worker's report, and the evaluator reviews it against the reject reasons. A report that does not meet all of its done-when is rejected. Small changes, such as a few lines of a document, are evaluated briefly. The evaluator finds and raises decisions that went into the report without asking the user, such as public interfaces, and the lead asks the user before accepting. The lead takes the evaluation and accepts and commits, or rejects and has it fixed, and keeps the process in the event record.
- **Commits:** only the lead commits, right after accepting. Even while other workers are working, the commit check looks only at what is staged, so the lead does not wait for them.

The rules are in the [team rules](knowledge/procedural/TeamRule.md).

### Using it in the cloud

Running Claude Code in the cloud (the web, or cloud sessions of the mobile app) works as it is, because the rules and memory are all in the repository. Cloud sessions differ in these ways.

- **Branches are the ones the session picks.** Cloud sessions work on `claude/…` branches and cannot push under other names. Such branches skip the branch name check, and the task ID is checked in the PR title. If your environment picks other names, add a pattern to `[workflow] host_branches` in `projinit.toml`.
- **The git hook setting is made when the session starts.** A freshly cloned repository has no `core.hooksPath`, so commit checks do not run; the session start hook sets it.
- **PRs are made with the REST API.** The cloud's GitHub proxy blocks `gh pr create` (403). Claude makes the PR with `gh api`, or you use the Create PR button on the session screen.
- **Make tags and releases on your own computer.** The proxy blocks pushing tags.
- **Local material (`private/`) is not in the cloud.** It is a folder that is not committed.
- **The team works only in a session opened with one repository.** In a session opened inside a Claude project or with several repositories, the repository's hooks are not loaded, so the scope and report checks do not run.

### Finding past decisions

As task records pile up, the agent finds past decisions and events by search. When a task starts, the `recall` skill reads the facts list (`knowledge/semantic/Facts.md`) and finds related records, so you need not ask. To search yourself, do this.

```sh
projinit memory search "search index embedding" --kind semantic
```

It searches semantic (facts, decisions, designs) and episodic (events, task records) and shows the file, line and ID. For each word it finds words that start with it, so `index` also finds `indexes`. It does not find other words with the same meaning. There is no embedding model or stored index; every search reads the documents directly, so there is nothing to install.

### Writing dependencies, scope and done-when for a task

Write optional fields under a task or issue line in the roadmap, and the machine judges the order and completion of the work.

```markdown
- [ ] M2-T3 Payment API error handling
  - Depends on: M2-T1
  - Write scope: `src/api/**`, `tests/api/**`
  - Done when: `uv run pytest tests/api`
```

- `task start` does not start while a dependency is unfinished, and `task done` does not finish when the done-when command fails. When a team worker finishes, the done-when is run too, and a failure is sent back without going through the lead.
- `projinit tasks --ready [--json]` shows the tasks that can start now (dependencies finished, and write scopes not overlapping tasks in progress).
- During an autonomous run, if the agent tries to stop without progress, it is made to go on up to `workflow.stop_limit` times (3 by default). After a new session or context compaction, what `projinit handoff` shows (tasks in progress, the last progress line, the next task) goes into the start notice.

### Using it with Orca

[Orca](https://github.com/stablyai/orca) is a desktop app that makes one git worktree per task and runs Claude Code and Codex side by side. ProjInit checks the enforcement setup when Orca makes or removes a worktree, and keeps the records of several worktrees from clashing when they are merged. Without Orca the checks give the same result.

**1. Install Orca and turn off what you don't want first.** Install it with `brew install --cask stablyai/orca/orca` (the Homebrew package named just `orca` is a different tool). As soon as Orca first starts, it does the following without asking. Turn off what you don't want.

| What Orca does | How to turn it off |
| --- | --- |
| Writes its own hooks and status line to `~/.claude/settings.json` and `~/.codex`, and marks those hooks as trusted in the Codex config | These hooks report the state of agents started inside Orca and do nothing in sessions outside Orca. They run alongside ProjInit's hooks. If you don't want them, turn them off with `orca agent hooks off` or Settings → Agents → Agent status hooks; Orca then reads agent state from the screen |
| Launches agents with no permission checks (Claude Code in Bypass Permissions mode). ProjInit's hooks still run, but risky commands run without asking | In Settings, make agent permissions follow the agent's own settings (the setting `agentPermissionDefault` set to `own`). Agents then follow project permission files such as `.claude/settings.local.json`; list that file in `.worktreeinclude` to copy it into new worktrees |
| Sends usage statistics | Settings → Privacy → Share anonymous usage data, or the environment variable `ORCA_TELEMETRY_DISABLED=1` |
| Updates the installed Claude Code and agent CLIs automatically | Check for agent CLI updates in Settings |
| Allows publishing results as public links | Allow publishing public artifact links in Settings |

Its mobile and cloud features send code outside. ProjInit does not rely on those features.

**2. Turn on the Orca integration in the project.** Put this in `projinit.toml`, remake the files with `projinit init --refresh-common`, and commit.

```toml
[integrations.orca]
enabled = true
```

- `orca.yaml` appears. When Orca makes a worktree, `projinit worktree setup` checks the hooks and the run command; when Orca removes one, `projinit worktree archive` reports unfinished work. Orca asks once to approve these commands.
- `.worktreeinclude` appears. List, one per line, the git-ignored files to copy into new worktrees (for example `private/`).
- Keep the PR unit at `task`, since each worktree gets its own branch and PR.

**3. Make a worktree per task.** Add the repository and make a new worktree in the Orca app, or use the CLI. The CLI needs the Orca app (or `orca open`) to be running. The worktree name becomes the branch name, so name it `<lowercase task ID>-<description>`.

```bash
orca repo add --path "$PWD"
orca worktree create --repo path:"$PWD" --name m1-t1-login --setup run
```

- Run tasks side by side only when they don't change the same files. Finish and merge a task that sets up the structure documents and the test command first (like the project's first code task), then split the rest. Otherwise the two agents each decide the structure and clash when merged.

**4. Give each worktree's agent its task.** Say something like "Finish M1-T1 from the roadmap by the rules and commit."

- In a worktree, the record commands write only per-task record pieces (`knowledge/episodic/tasks/<task ID>.md`). The roadmap and done records change after merging.
- On commit, pre-commit and commit-msg check exactly as they do in the main checkout.
- If Codex runs in its sandbox (`workspace-write`), commits are blocked, because a linked worktree's git folder is outside the work folder. A person or Claude Code then commits what Codex left in that worktree. For the same reason, record commands called through `uv run` fail, so call the installed `projinit` executable directly.

**5. Merge the PRs and join the records.** Merge the PRs one at a time, then in the main checkout run `projinit task fold` to join the pieces into the roadmap and done records, and commit. If the merged result fails the checks (for example, the two agents chose different import styles), pre-commit blocks the merge commit, so fix it in the merge.

**6. Remove finished worktrees.** Remove them in the Orca app or with `orca worktree rm --worktree path:<folder> --run-hooks`. The archive check that reports unfinished work runs only with `--run-hooks`.

Known issues: with only record pieces, event records go to the previous milestone (I73), and after `task fold` the event records' links to the pieces break (I74). The next release fixes them.

### Keeping documents and code in step

Ask `projinit trace` about the document sections and symbols joined by document links and `@doc:` comments in code.

```sh
uvx --from git+https://github.com/qazcdesnu/ProjInit@v0.16.0 projinit trace src/app.py#login      # the document section behind this function
uvx --from git+https://github.com/qazcdesnu/ProjInit@v0.16.0 projinit trace knowledge/semantic/design/Auth.md#2-login   # the symbols that build this section
uvx --from git+https://github.com/qazcdesnu/ProjInit@v0.16.0 projinit trace --all --json   # every pointer
```

When a task is finished (`task done`), it tells you, as "document sections to look at again", the pointers where only the symbol changed in that task and the joined document section stayed the same (or the other way round). It does not block. The finishing steps have a merge-into-source step that writes whether changed behavior went into the design and rule documents, and a check catches design or rule documents that quote a replaced decision (`S<n>`).

### Letting the rules learn from the project

Work blocked by checks, autonomous runs hitting the stop limit, files changed again after an upgrade, and automatic rejections of workers pile up as signals inside the git folder (`.git/projinit/signals.jsonl`). They are not committed and stay on this computer.

```sh
projinit rules usage            # for each rule section: work it helped, work it blocked, bypasses
projinit rules candidates --add # pick rule candidates from repeated problems and add them to the review queue
```

The user decides rule candidates with `/review`. A commit that changes a rule chosen to change writes `Rule candidate: R<n>` in its message. The rule change gate looks at commits that change rule documents. It blocks growing a rule document further once it is past 1.5 times its base copy, one commit growing it by more than 4KB, and changing rule documents and check settings in the same commit. Deleting commands, paths, links or section numbers, or changing a `<!-- projinit: protected -->` section, passes only when it points at a decided rule candidate.

When a problem of ProjInit itself repeats, you can send feedback. It is off by default.

```sh
projinit feedback --mode batch  # off (default), batch (together when the PR unit ends), now
```

The agent polishes a draft with the `feedback` skill, passes it through the filter check (emails, key-like text, absolute paths, the project name), shows the whole text to send, and sends it only after approval. With `gh`, it makes an issue in the ProjInit repository; without it, it gives an issue link with the content filled in.

### Upgrading an initialized project to a new version

Run the upgrade command with the new version in that project folder.

```sh
uvx --from git+https://github.com/qazcdesnu/ProjInit@v<new version> projinit upgrade
```

It changes the version in the settings and remakes the common rule documents and automatic checks for the new version. If there are uncommitted changes, it refuses so they do not mix with work in progress. If checks keep you from committing those changes, put them aside with `git stash -u`, upgrade, commit the upgrade, and bring them back with `git stash pop`. This command does not commit, so when it ends, ask Claude Code: "Register the ProjInit upgrade as a task and commit it". Claude tells you the changed rules and commits. You may also leave the upgrade itself to Claude.

Upgrading from 0.4.0 or earlier first moves the document folder `docs/` into the four folders of the knowledge store `knowledge/` (`procedural/` rules, `semantic/` facts and designs, `episodic/` task records, `prospective/` roadmap and issues). It also fixes links inside documents, links in the entry document, README and `reference/` documents, `@doc:` pointers in code, the `paths.docs` settings key and old paths in its comments. Moved files are reported as changed files too. Old `docs/…` paths left in other files (comments, settings files and so on) are not fixed; the file and line are reported.

An upgrade does not change the project's document index (`knowledge/index.md`). If the index does not link a document new in the new version (for example, the team rules or the facts list), it tells you the line to add.

Upgrading from 0.8 or earlier changes the entry document to `AGENTS.md` (`CLAUDE.md` becomes the file that brings it in with `@AGENTS.md`), and the Claude Code command files `/start`, `/workflow` and `/review` become skills of the same names (0.9.0). If you edited `CLAUDE.md` by hand, a question is left; decide whether to move that edit to `AGENTS.md`.

Add `--dry-run` to change nothing and only show what would change (`init --refresh-common --dry-run` too).

You may change the common rule documents, the entry document, skills and commands, the PR template and `.claude/settings.json` to fit the project (from 0.8.0). An upgrade puts those changes back on top of the new template (3-way merge). The version ProjInit last wrote is kept in `.projinit/base/` and committed along with the rest. The git hooks, CI (`verify.yml`) and team role definitions enforce the checks, so they are fixed.

If an upgrade would have to change or delete your changes again (a conflict, an edited fixed file, a file whose author is unknown), it leaves that file as it is and writes a question in `.projinit/questions.md`. While a question is left, the checks block, so leave the tidying to Claude and it asks each question and fixes as you answer.

When a new version comes out, GitHub Actions opens an upgrade PR (`.github/workflows/projinit-upgrade.yml`, on by default). Turn on "Allow GitHub Actions to create and approve pull requests" in the repository's Settings → Actions → General, or the PR cannot be opened. On that PR's branch, ask Claude: "Tidy up this upgrade PR". To turn it off, `projinit workflow --upgrade-pr off`.

### What init makes

| Kind | Files |
| --- | --- |
| Entry document | `AGENTS.md`, and `CLAUDE.md` through which Claude Code reads it |
| Common rule documents | in `knowledge/procedural/`: the documentation, code, pointer, task management, commit, PR and material folder rules, and the verification tools |
| Task management documents | `knowledge/index.md`, `knowledge/prospective/Roadmap.md`, `knowledge/episodic/Ongoing.md`, `knowledge/episodic/Done.md`, `knowledge/prospective/Issue.md` |
| Settings | `projinit.toml` |
| Automatic checks | `.claude/settings.json` (Stop hook, session start notice hook), `.githooks/pre-commit`, `.githooks/commit-msg`, `.github/workflows/verify.yml`, `.github/pull_request_template.md` |
| Team (when on) | the evaluator and worker slots (`worker-1` to `worker-4`) in `.claude/agents/`, the team hooks in `.claude/settings.json`, the `team-assign` and `team-review` skills |
| First task skill | `.claude/skills/start/SKILL.md` (`/start`) |
| Workflow skill | `.claude/skills/workflow/SKILL.md` (`/workflow`) |
| Review skill | `.claude/skills/review/SKILL.md` (`/review`) |
| Procedure skills | in `.claude/skills/`: `facts` (keeping the facts list), `events` (event records), `recall` (finding past decisions), `feedback` (sending ProjInit feedback after approval), `guide` (help and the setup guide), `team-setup` (the lead sets the team and tells you, Claude Code only). With Codex on, the same text goes in `.agents/skills/` |

Init does not make documents of the project itself, such as the product vision, the system structure or detailed designs. The user writes them with the agent in the first task, started with `/start`. The full layout is in the [template layout design](knowledge/semantic/design/Templates.md).

### Commands

`projinit --help` shows the commands people use, the commands agents use, and the commands hooks and CI call, apart. The commands people use are these.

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

See the options of each command with `projinit <command> --help`. The record commands agents use (`task`, `issue`, `event`, `fact`, `run`) write task management records in the right format, and roll back if a check fails after writing.

The checks and the settings file format are in the [verification tools](knowledge/procedural/VerificationTools.md).

## Rule system

All rules are in the `procedural/` folder of the knowledge store `knowledge/`, reached from [`AGENTS.md`](AGENTS.md) through the [document index](knowledge/index.md). The main documents are these.

- [Documentation rules](knowledge/procedural/DocumentationRule.md), [code rules](knowledge/procedural/CodeRule.md), [pointer conventions](knowledge/procedural/Traceability.md)
- [Task management rules](knowledge/procedural/TaskRule.md), [commit rules](knowledge/procedural/CommitRule.md), [PR rules](knowledge/procedural/PullRequestRule.md)
- [Material folder rules](knowledge/procedural/MaterialRule.md)
- [Verification tools](knowledge/procedural/VerificationTools.md)

## Developing ProjInit

ProjInit is developed by following the very rule system it makes ([product vision](knowledge/semantic/ProductVision.md)).

```sh
git clone git@github.com:qazcdesnu/ProjInit.git
cd ProjInit
git config core.hooksPath .githooks
uv sync
uv run projinit check
```

There are two kinds of tests: unit tests (`tests/unit/`), and scenario tests (`tests/scenario/`) that make a real project and break the rules one at a time on purpose. `projinit check` runs both.

The source of the common rule documents is `src/projinit/templates/<language>/` (`ko` and `en`). To change a common rule, edit the template, then bring it into this repository's documents with `uv run projinit init --refresh-common`. The structure and the language rules are in the [system structure](knowledge/semantic/Architecture.md).
