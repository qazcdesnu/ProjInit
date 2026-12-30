# Task management rules

This document sets the rules for planning work and recording progress and finished work. The rules for writing documents and code are in the [documentation rules](DocumentationRule.md) and the [code rules](CodeRule.md). The full list of documents is in the [document index](../index.md).

## 1. Task management documents

| Document | Use | Level of detail |
| --- | --- | --- |
| [Roadmap](../prospective/Roadmap.md) | The planned to-do list and states | One line per task |
| [Ongoing](../episodic/Ongoing.md) | The details of the tasks being done now | Detailed |
| [Done](../episodic/Done.md) | The detailed records of finished tasks. Holds the records of milestones not yet closed. | Detailed |
| Done archive (`knowledge/episodic/Done-M<n>.md`) | The done records of closed milestone n. Linked from the header of [Done](../episodic/Done.md). | Detailed |
| [Issues](../prospective/Issue.md) | Problems found during work, requests the user gave apart from the plan | A short description per issue |
| [Review queue](../prospective/ReviewQueue.md "optional") | Decisions whose user review was deferred. Made when needed ([4.10 Deferring decisions](#410-deferring-decisions)). | A short description per item |
| [Autonomous run log](../episodic/AutonomousRunLog.md "optional") | The scope and state when given a range longer than one task. Made when needed ([4.11 Autonomous runs](#411-autonomous-runs)). | A few lines per run |
| [Facts list](../semantic/Facts.md "optional") | The facts, decisions and preferences true now that tasks have built up. Made when needed ([4.15 Facts list](#415-facts-list)). | A few lines per item |
| Event record (`knowledge/episodic/Events-M<n>.md`) | The interaction events between the user and the agents while milestone n is in progress. Made when needed and linked from the [document index](../index.md) ([4.14 Event records](#414-event-records)). | A few lines per event |

The roadmap and the issues say only what to do. How it was done goes only in Ongoing and Done.

## 2. Task IDs

| Format | Meaning | Example |
| --- | --- | --- |
| `M<n>-T<m>` | Task m of milestone n. Work on the roadmap. | `M1-T3` |
| `I<n>` | Issue. A problem found during work, a request the user gave apart from the plan. | `I2` |
| `H<n>` | Hotfix. A defect to fix right away. | `H1` |

- Numbers start at 1 and go up in order. An ID once used is never deleted or reused.
- If new work comes up between existing tasks, give it the next number of that milestone and add it at the end. Do not renumber.
- Use these IDs to point at work in commit messages, task branch names, PR titles, and ongoing and done records. The commit message format is in the [commit rules](CommitRule.md#3-message-format), and branch names are in the [PR rules](PullRequestRule.md#1-branches).
- Every task, documentation or code, starts and ends with one of these IDs. If there is no ID for it, first register it in the [roadmap](../prospective/Roadmap.md) or the [issues](../prospective/Issue.md).

## 3. State marks

Each line of the roadmap and the issues starts with a state mark.

| Mark | State | Ongoing document | Done document |
| --- | --- | --- | --- |
| `[ ]` | Not done yet | None | None |
| `[~]` | In progress | Has details | None |
| `[x]` | Done | None | Has a detailed record |

The states in these three documents must always match. The exception is a light issue on the [4.6 Light task path](#46-light-task-path): it has no ongoing or done record, and its result and finish date go on the issue line.

## 4. Task flow

### 4.1 Start

`{{projinit}} task start <task ID>` does steps 2 and 3 ([record commands](VerificationTools.md#19-record-commands)). If you cannot use the command, do them by hand.

1. Make a [task branch](PullRequestRule.md#1-branches) (from the latest unmerged task branch or from `main`). If the [PR unit](PullRequestRule.md#6-pr-unit) is the milestone and the branch of that milestone exists, keep going on that branch. If you can push only to a branch the environment gave you (for example `claude/…` in a cloud session), do not make a new branch; work on that one.
2. In the roadmap (or the issues), change the line from `[ ]` to `[~]`.
3. Add an entry in the [5. Record format](#5-record-format) to [Ongoing](../episodic/Ongoing.md) and write the plan.
   - Find and read the related material among the references named at session start and in the [reference list](../semantic/Reference.md "optional"), and write their paths as inline code on the `References` line ("None" if there are none, "local material" for local material with a sensitive name). Material can be deleted and records cannot be changed, so do not link it.
4. Read the valid items of the [facts list](../semantic/Facts.md "optional"), and find past decisions and events related to this task with the `recall` skill ([4.16 Procedure skills](#416-procedure-skills)). Do not plan against a decision you found; if it must change, ask the user.
5. If the detailed design document it rests on does not exist, write it first. For code work, make stubs of the symbols to build, and turn only the symbols that now have stubs into code pointer links. The steps are in the [code rules](CodeRule.md#1-documents-first-steps).
6. If the agent you are is not in `agents` in `projinit.toml`, its skills and hooks are missing. Tell the user and suggest adding it (`projinit help agents`).

### 4.2 Progress

- While you work, update Progress, Changed files and Decisions in the ongoing entry. The commands are `task log` (Progress), `task decide` (Decisions, with `--event E<n>` for a user decision) and `task files` (Changed files).
- In Progress and Decisions, only add lines. Do not change or delete lines already written; add a new line to correct something. Plan and Changed files may be changed.
- When you write something the user decided in Decisions, write the event ID of that decision with it (for example `(User decision, E12)`). Write the event in [4.14 Event records](#414-event-records) first.
- If a problem outside the plan comes up during work, or the user asks for something apart from the plan, register it in the [issues](../prospective/Issue.md). Register it even if you handle it right away inside the current task, and write what was done in the ongoing entry too.

### 4.3 Finishing

`{{projinit}} task done <task ID> --result <result> --facts <facts list step> --canon <merge into the source documents>` does steps 1 to 6. It moves the record only after all checks pass, and if that closes the milestone it also does [4.7 archiving](#47-archiving-done-records). Commit and PR (step 7) are done apart.

1. Pass all of the [verification tools](VerificationTools.md).
2. Move the ongoing entry to the top of [Done](../episodic/Done.md) and fill in the finish date, the result and the verification result. Do not change or drop lines; only add.
3. Delete the entry from the ongoing document. If no task is in progress, only "None" stays in the ongoing document.
4. Change the line in the roadmap (or the issues) to `[x]`.
5. Put the decisions that will be used again after the task into the [facts list](#415-facts-list). The steps are the `facts` skill ([4.16 Procedure skills](#416-procedure-skills)). Write one line in Progress with the IDs of the items added or replaced, or that there was nothing to add.
6. Merge the changed behavior and decisions into the source documents (design and rule documents). Read the document sections to read again that `task done` names, and fix them if they do not match. Write one line in Progress with the documents fixed or why nothing needed fixing.
7. On the task branch, commit with the task ID as the [commit rules](CommitRule.md) say, push, then open a PR as the [PR rules](PullRequestRule.md) say. If the PR unit is the milestone, open the PR when the milestone closes. When the user merges the PR, it lands in `main`.

### 4.4 Cancelling and handing over

- Do not delete an ongoing record or the line of a task you decided not to do. Cancelling (`{{projinit}} task cancel <task ID> --reason <reason>`) adds `(Cancelled)` at the end of the line, changes it to `[x]`, and moves the record to Done with the reason.
- If another task handles an issue (moved to a roadmap task, or inside another task in progress), write `- Linked task: <task ID>` under the issue. That issue has no record of its own and keeps the same state as the linked task. What was done goes in the record of the linked task, and the issue ID goes in its `Related issues` field.

### 4.5 Keeping records

Ongoing and done records are the only place that keeps the details of a task. If something is lost while moving or changing them, there is no way to bring it back, so keep to these.

- In an ongoing record, Progress and Decisions, and in a done record everything, only add lines ([4.2 Progress](#42-progress)).
- When you move an ongoing record to Done, move every line as it is ([4.3 Finishing](#43-finishing)).
- Do not delete an ongoing record ([4.4 Cancelling and handing over](#44-cancelling-and-handing-over)).
- As an exception, placeholder lines (`- Not yet`, `- None`) may be deleted in a section that now has content. They are not content of the record.
- As an exception, the **target** of a markdown link (inside the parentheses of `[shown name](target)`) may be changed. The content of a record is its sentences and the shown names of links; the link target is only where it points, so it must follow when documents are reorganized. Shown names, sentences and paths in inline code are "the facts of that time", so do not change them.

The [task management checker](VerificationTools.md#6-task-management-checker) checks this against the last commit ([6.5 Record keeping check](#65-record-keeping-check)). The comparison is against a commit, so commit the ongoing record during the task too to keep it protected.

### 4.6 Light task path

If fixing one typo means filling every section of an ongoing and done record, the steps weigh more than the work. Work that meets all the conditions below is handled with one line in the [issues](../prospective/Issue.md), without ongoing and done records. This is called a **light issue**.

**Conditions**

- It is an issue (`I`, `H`), not a roadmap task.
- It ends with one commit.
- It needs no judgment or decision. What to fix and how is clear from the start.
- It does not change the behavior of rules, formats or checkers, or of the product code. As an exception, a defect fix that brings code back to the behavior written in the design document is not a behavior change (the document stays; add a test with it).
- Examples: fixing a typo or an awkward sentence, fixing a broken link, fixing a simple violation a checker caught, fixing a small defect in code that disagrees with its document.

**Handling**

With the commands, register it with `{{projinit}} issue add <title> --light <result>` and close it with `issue done <issue ID>` when done.

1. Register the issue line as `[ ]`, with a `  - Light: <one-line result>` line under it. The result says in one sentence what was fixed and how.
2. Do the work and pass the [verification tools](VerificationTools.md).
3. Change the issue line to `[x]` and add a `  - Finished: <date>` line.

A light issue does not use the `[~]` state and has no ongoing or done record and no linked task. If the work leaves the conditions (it needs judgment or grows in scope), delete the `Light` line and handle it on the normal path from [4.1 Start](#41-start).

### 4.7 Archiving done records

So that the done document does not grow without end, when every task of a milestone is `[x]` (the milestone is closed), its records move to the archive `knowledge/episodic/Done-M<n>.md`. `task done` does it when it finishes the last task.

- Move all done records of that milestone's tasks and the done records of the issues in the done document at that time, and add the archive link to the header of [Done](../episodic/Done.md). Leave the records of tasks of other milestones.
- By hand: the first line of the archive is `# Done archive M<n> <milestone name>`, and the next paragraph is the purpose and a link back to Done. It is in the same folder as the done document, so the relative links in the records still work; move them as [4.5 Keeping records](#45-keeping-records) says, without changing a letter.

### 4.8 First task

The first task of an initialized project is `M0-T1` on the roadmap (write the product vision and the first roadmap). When the user types `/start` in Claude Code or `$start` in Codex, start with these steps.

1. Start `M0-T1` as [4.1 Start](#41-start) says. There is no `main` yet, so do not make a task branch ([the first commit in the PR rules](PullRequestRule.md#1-branches)).
   - If `legacy/`, `reference/` or `private/` has material, read it first, tell the user briefly what you learned, and start from that understanding. Make the list documents (`Legacy.md`, `Reference.md`), keep what you checked apart from what you guessed, and do not link local material ([material folder rules](MaterialRule.md#2-list-documents)).
2. Ask the user lightly **only one thing**: what they want to make. Tell them one or two sentences are enough and that they need not decide what they do not know. Do not hand over a list of questions at once.
   - Starting from that answer, ask what is needed (who uses it, features, language and tech stack, how to test, remote repository and so on) one at a time. All are optional; do not guess what was not decided, leave it undecided.
3. Write the product vision (`knowledge/semantic/ProductVision.md`) and the architecture (`knowledge/semantic/Architecture.md`) and link them from the product section of the [document index](../index.md). Write the project introduction and usage in `README.md` at the root ([format in the documentation rules](DocumentationRule.md#2-format)). In the architecture, write what the [code rules](CodeRule.md#2-folder-layout) leave to each project: the folder layout, languages and style, and how to test (which [test kinds](CodeRule.md#51-test-kinds) go in which folder, and the commands).
4. Write only what was decided into the settings. Write the test commands in `check.commands` of the [settings](VerificationTools.md#11-settings) and the remote repository address in `template.repository`, then remake the common documents with `<projinit> init --refresh-common`. If the language or the way of testing is undecided, write it as undecided in the architecture and leave `check.commands` empty. The first task can end with things still undecided.
5. From the product vision, write the first milestone and its tasks in the [roadmap](../prospective/Roadmap.md).
6. Before starting the first milestone, walk the user through the settings. Run `<projinit> help setup` and follow its table and steps. Show the table, ask **only one thing**: keep all defaults or go through them, and ask only the chosen settings one at a time. Apply each answer with the command in that text and write it in the event record as a `User decision`. Do not defer this question even if the question timing is `batch`. Tell the user they can see it again later with the `guide` skill ("show the setup guide again").
7. Pass verification, finish `M0-T1`, then make the first commit.

### 4.9 Upgrading ProjInit

The common rule documents and the automatic check tools (common files) are made from the ProjInit template of `projinit.version` in the [settings](VerificationTools.md#11-settings). One upgrade command moves to a new version.

```sh
uvx --from <source in the settings>@v<new version> projinit upgrade
```

- The command changes the version in the settings, runs the structure migrations and remakes the common files. With `--dry-run` it only shows what would change. It refuses if there are uncommitted changes, so commit first or put them away with `git stash -u`, commit the upgrade, then `git stash pop`. The user may run it, or ask Claude to.
- A PR the upgrade PR workflow ([verification tools section 12](VerificationTools.md#12-ci)) opened already has the upgrade and the issue. Finish the rest below on that branch.
- After the upgrade, handle it as one task. Register it in the [issues](../prospective/Issue.md) (it may be a [light issue](#46-light-task-path)), read the changed common files and sum up the changed rules for the user, pass verification, and commit it apart from other work.

Among the common files, the git hooks, the CI (`verify.yml`) and the team role definitions are **fixed**, so do not edit them by hand. The rest (entry document, rule documents, skills and commands, PR template, `.claude/settings.json`) may be changed to fit the project, and the upgrade puts those changes back on top of the new template.

- If the upgrade would have to change or delete a user change again, it leaves that file and writes a question in `.projinit/questions.md`. While a question is left, the checks block.
- Ask the user each question, write the answer in the event record as a `User decision`, change the file as answered, then delete the question. The new template is at `.projinit/base/<path>`. Do not change or delete a user change without asking.
- `.projinit/base/` is the base copy the upgrade uses, so do not edit it by hand.

### 4.10 Deferring decisions

When a decision the user must make comes up during work, `workflow.questions` in the [settings](VerificationTools.md#11-settings) sets when to ask. With `now` (the default), stop and ask right away. With `batch`, make a provisional decision on what can be deferred, keep going, leave it in the [review queue](../prospective/ReviewQueue.md "optional"), and ask together when the [PR unit](PullRequestRule.md#6-pr-unit) ends. Even with `now`, if the user says they will look at that decision later, defer it the same way.

| Defer (decide provisionally and go on) | Do not defer (stop only that task) |
| --- | --- |
| Things easy to change later, such as names, wording, internal structure, defaults | Tech stack, outside services and cost, storage layout where data builds up, public interfaces |
| Things where either choice does not change the rest of the work much | Deleting, outside actions that cannot be undone (deploy, send, pay) |
| Details of what rule and design documents already set a direction for | Growing or shrinking the scope, security and permissions |

- If unsure, do not defer.
- A public interface is a promise other modules or users rely on. Value ranges (for example whether a weight is 0 to 1), return shapes, type and unit boundaries (for example which side converts currency) and how modules call each other count, and are not deferred even if nothing uses them yet.
- Decide a deferred decision provisionally with the recommended option; it may be used and merged as it is before the review. Write the provisional decision with `R<n>` in Decisions of the record.
- Leave a decision that is not deferred as a `Stopped` item, stop only the tasks that hang on it, and go on with other tasks. If all remaining tasks hang on such decisions, ask then.
- In To confirm of the PR body, list every unreviewed item tied to the tasks in that PR.
- Review as [4.13](#413-reviewing-together) says. If another option is chosen, register the fix as an issue and fix it before or after the merge.

### 4.11 Autonomous runs

Write the autonomous run log with `{{projinit}} run start <first task> <end>`, `run stop --reason <reason>`, `run resume` and `run end`.

The range over which the agent carries on the work the user gave without coming back to the user is the autonomous run range.

- The default range is the end of the [PR unit](PullRequestRule.md#6-pr-unit): one task with `task`, the end of the milestone with `milestone`.
- If the user names an end point when handing over work ("up to M2-T4", "to the end of M3"), it overrides the default range for that run only.
- If the range is longer than one task, write the current run in the [autonomous run log](../episodic/AutonomousRunLog.md "optional") at the start ([6.9](#69-autonomous-run-log)).
- Inside the range, when one task ends, start the next without asking. The steps for each task stay the same.
- Stop when `questions` is `now` and something must be asked, when all remaining tasks hang on decisions not deferred, when the same check failure repeats, or when the user says stop. Change the state to `Stopped`, write the reason and report; when given the work again, change it to `Running`.
- When the range is done, move the current run to one line of past runs and report; with `batch`, ask the review queue items one by one. If the PR unit is `milestone` and the run ends in the middle of a milestone, leave a draft PR.
- The Stop hook enforces this. After the checks pass, it blocks if the current run is `Running` and unfinished tasks remain in the range, or if all are done but the record was not moved ([verification tools](VerificationTools.md#9-batch-and-automatic-runs)).

### 4.12 Changing the workflow

The [PR unit](PullRequestRule.md#6-pr-unit) (`workflow.pr_unit`) and the [question timing](#410-deferring-decisions) (`workflow.questions`) are the way of working the user decides.

- The agent changes them only when the user asks, with the [`workflow` command](VerificationTools.md#11-settings), not by editing the settings file. Call it with `/workflow` in Claude Code and `$workflow` in Codex.
- The question timing can change any time and applies at once. Review items already left stay as they are.
- Change the PR unit on a task branch of the new unit, and leave PRs already open as they are. If you change to `milestone` on a task branch in the middle of a milestone, do all remaining tasks of the milestone on that branch and open the milestone PR ([PR unit](PullRequestRule.md#6-pr-unit)).
- Put the changed setting in the first task commit of that branch; if only the setting changes, commit it as a [light issue](#46-light-task-path).

### 4.13 Reviewing together

Show the user the `[ ]` items of the [review queue](../prospective/ReviewQueue.md "optional") and get their decisions.

- Start when the user calls `/review` (`$review` in Codex) or asks to review. If `questions` is `batch`, the agent starts first when the PR unit ends or when all remaining tasks hang on `Stopped` items.
- Show items **one at a time**, `Stopped` items first. For each item, briefly explain the task, the provisional decision or the reason it stopped, and the alternatives, and let the user choose.
- Write the result in the [6.8](#68-review-queue) format. Keeping the provisional decision is `Approved`; changing to another option is `Changed` (register the fix as an issue, write its ID, and ask whether to do it right away); for a `Stopped` item, write the chosen option in the `Decision` field and the result is `Decision`. Tasks that hung on the decision can now start; write it with `R<n>` in Decisions of the record.
- If the user does not want to decide yet, leave it `[ ]`.
- When the PR unit ends (with `now`, when the hook tells of a repeated signal), add rule candidates with `<projinit> rules candidates --add` and review them too. If a rule candidate is decided as `Changed`, write `Rule candidate: R<n>` in the commit message of that issue's rule document commit ([rule change gate](VerificationTools.md#20-rule-change-gate)).
- Commit the review result as one [light issue](#46-light-task-path), or in a commit of the task in progress.

### 4.14 Event records

Ongoing and done records keep **what was done** in a task. Event records keep **who asked whom for what and who decided**. They are the memory for finding later "what was handed over then, and who decided".

- Events to write: User request (a request that changes direction or asks for new work), User decision, Assigned, Report, Accepted, Rejected, Raised to user (needs the user's answer), Told user (tells what the lead decided; does not wait for an answer). Do not write simple approvals such as "go ahead" or "OK".
- Sum up an event in one or two sentences, and do not copy the user's words.
- The party names are `User`, `Lead` (the main session talking with the user; it is called that even without a team) and worker names.
- Write an event in the event record (`Events-M<n>.md`) of the **milestone in progress** when it happened (the milestone with a `[~]` task; if none, the milestone of the most recently started task; if on the same day, all of them). Events about work of another milestone go there too, because when the work started matters more. But an event about a task of a later milestone not yet started goes in that milestone's record.
- Only add events. If one is wrong, do not change it; write a new event that corrects it. Only link targets may be changed ([4.5 Keeping records](#45-keeping-records)).
- The format is [6.10](#610-event-records), and the steps are the `events` skill ([4.16](#416-procedure-skills)). `{{projinit}} event add <kind> <summary> --task <task ID>` picks the milestone and the number, writes it, and tells the event ID it made.

### 4.15 Facts list

Decisions in done records keep what was decided in that task, but as tasks pile up it gets hard to find what is true now. The [facts list](../semantic/Facts.md "optional") collects the facts, decisions and preferences that will be used again after a task as `S<n>` items, so what is valid now can be seen in one place.

- What goes in: facts, decisions and preferences that are still valid, affect other tasks after that task, and are not written in rule or design documents (for example a cost principle, a decision on task order, the user's preference on how to work). What belongs in rule or design documents goes only in those documents.
- When finishing a task, pick from its decisions; add a preference the user states as soon as it comes up. Write an event ID or task ID as the basis; a preference must have an event ID.
- Read the valid items when you start a task and when you review a report.
- When something changes, do not change or delete the old item; add a new item and change only the old item's state to `Replaced, S<new number>`. What was true since when stays visible.
- The format is [6.11](#611-facts-list), and the steps are the `facts` skill ([4.16](#416-procedure-skills)). `{{projinit}} fact add` writes a new item, and `fact replace` writes a replacement.

### 4.16 Procedure skills

Rule documents set what to keep to; skills set the steps to do that work. Putting frequent procedures in skills lets the agent take the same steps each time without working the rules out again.

| skill | What it does | When | Rules it follows |
| --- | --- | --- | --- |
| `facts` | Adds or replaces items in the facts list | When finishing a task, when the user states a preference | [4.15](#415-facts-list), [6.11](#611-facts-list) |
| `events` | Writes events in the event record | When a user request or decision, Assigned, Report, Accepted, Rejected, Raised to user or Told user happens | [4.14](#414-event-records), [6.10](#610-event-records) |
| `team-setup` | The lead decides and changes the team's roles and scopes, tells the user, and turns the team on and off (Claude Code only) | When starting to work as a team, when no role fits or a scope does not match, when the user asks for a change | [team rules](TeamRule.md#21-changing-the-team-setup) |
| `feedback` | Polishes a feedback report on a ProjInit problem, gets approval and sends it | When the hook tells of a draft, when a PR unit ends with `batch` | [4.17](#417-feedback) |
| `guide` | Explains ProjInit settings and commands from the help, shows the current settings, and runs the setup guide again | When the user asks about usage or settings, when the user asks to change a setting | [settings in the verification tools](VerificationTools.md#11-settings) |
| `recall` | Finds past decisions and events and reads the original text | When starting a task, when a past decision is needed, when checking whether a report conflicts with an earlier decision | [4.1](#41-start), [memory search in the verification tools](VerificationTools.md#17-memory-search) |

- When one of the times above comes, the agent uses the skill on its own; the user calls it with `/<name>` in Claude Code and `$<name>` in Codex.
- A skill is `.claude/skills/<name>/SKILL.md` (`.agents/skills/` in Codex). Its frontmatter holds `name` (the folder name, lowercase letters, digits and `-`, up to 64 characters) and `description` (what and when, up to 1024 characters), and its body holds the steps and the rule sections (the Agent Skills standard). If both agents are used, each skill exists under the same name with the same body.
- The skills in the table are common files, so change them only in the ProjInit template. Project-specific procedures can be made in the same format.

### 4.17 Feedback

If problems of ProjInit itself (common checkers, rules, upgrades) repeat, you can send a feedback report to the ProjInit repository. If the setting `feedback.mode` is `off` (the default), do not; with `batch`, do it together when a PR unit ends; with `now`, do it with the `feedback` skill when the hook tells you.

- Drafts live in the git folder and are written only with the `<projinit> feedback` command. Do not put in project code, `private/` content, people's names and emails, or secrets, and make domain details general.
- Send only after `<projinit> feedback check` passes and the user has seen and approved the whole text to send. Keep what was sent and what was not as `User decision` events.

## 5. Record format

Entries in the ongoing and done documents follow this format. In the done document, `Finished`, `Result` and `Verification` must be filled.

```markdown
## M1-T2 Build the login screen

- Started: 2026-11-01
- Finished: 2026-11-02
- Basis documents: [Feature design](../semantic/design/Feature.md)
- References: `reference/payment-api.pdf` chapter 4
- Related issues: I3

### Plan
- Write the work step by step.

### Progress
- 2026-11-01: What was done, what blocked, why a choice was made.

### Decisions
- Decisions made during the work and why. If written into a document, link it.

### Changed files
- `src/feature.py`

### Result
- What has become possible in the finished state.

### Verification
- The verification commands run and their results.
```

## 6. Document formats

The [task management checker](VerificationTools.md#6-task-management-checker) reads the formats below. It does not read the content of code blocks.

### 6.1 Roadmap

- A milestone heading is `## M<n> <name>`. Milestone numbers go up in order from 0 with no gaps.
- A task line is `- [<state>] M<n>-T<m> <one-line description>` and goes under the milestone heading of the same number. Task numbers go up in order from 1 in each milestone with no gaps.
- A line starting with `- [` that does not fit this format is an error.
- Under a task or issue line there may be optional fields `  - Depends on: <task ID>, …`, `  - Write scope: `<glob>`, …` and `  - Done when: `<command>`, …` (inline code). Unknown IDs and circular dependencies are errors. `task start` refuses if a dependency is not done, and `task done` refuses if a done-when command fails.

### 6.2 Issues

- An issue line is an unindented `- [<state>] <I or H><n> <title>`. Numbers go up in order from 1 for each prefix (`I`, `H`) with no gaps.
- Indented `  - <field>: <value>` lines under an issue line are the issue's details. The checker reads these fields.
  - `Linked task: <task ID>`: the link of [4.4 Cancelling and handing over](#44-cancelling-and-handing-over).
  - `Light: <one-line result>`: marks a light issue of the [4.6 Light task path](#46-light-task-path). The value must not be empty.
  - `Finished: <YYYY-MM-DD>`: the day a light issue ended. A `[x]` light issue must have it.
- A light issue must not be `[~]` and must have no ongoing or done record and no linked task.

### 6.3 Ongoing and done records

- A record starts with `## <task ID> <title>`. In the two documents, headings of this level (`##`) are used only as record titles.
- The `- <field>: <value>` lines right under the record title are fields. Date fields use the `YYYY-MM-DD` format.
- `### <name>` headings are sections.
- An ongoing record must have the `Started` field and the `Plan` section.
- A done record must have the `Started` and `Finished` fields and the `Plan`, `Progress`, `Decisions`, `Changed files`, `Result` and `Verification` sections. Write `- None` in a section with nothing to write. Done records are ordered from the latest `Finished`.
- If there is no ongoing record at all, the body of the ongoing document has only the one line `None`.

### 6.4 ID references

Every task ID in the bodies of the four task management documents (except code blocks and inline code) must be an ID in the roadmap or the issues. The same holds for the bodies of the review queue and the autonomous run log if they exist, and review item IDs (`R<n>`) in these documents and the archives must be in the review queue. Lines of [fixed records](#65-record-keeping-check) are not checked for review item IDs (an `R<n>` with another meaning, for example the version name of a standard).

### 6.5 Record keeping check

[4.5 Keeping records](#45-keeping-records) is checked against the last git commit (`HEAD`).

- The unit of comparison is a line in a record. Blank lines, lines in code blocks and placeholder lines (`- Not yet`, `- None`) are not compared, and trailing spaces are ignored. The order of lines and which section they are in are not compared.
- Before comparing, link targets are removed from the lines on both sides (`[name](target)` → `[name]`). So a line where only the link target changed counts as the same line.
- If an ongoing record of `HEAD` is still in Ongoing, every line of its `Progress` and `Decisions` sections must be in the current record.
- If an ongoing record of `HEAD` is gone from Ongoing, there must be a done record with the same ID, and every line of the `HEAD` record must be in it.
- A done record of `HEAD` (in the done document or an archive) must still be in the done document or one of the archives, with every line as it was.
- If it is not a git repository, or `HEAD` does not have the document, this check is skipped.
- Records in the done documents, archives and event records that were in the comparison base (`HEAD`, or for a PR in CI the merge base with the target branch) are **fixed**. Fixed records are checked only for keeping, not for format (fields, sections, event fields). This keeps a new rule from blocking old records that cannot be changed.

### 6.6 Done archive

- Done records are seen as the done document and the archives (`knowledge/episodic/Done-M*.md`) together. A record with the same ID must not be in two or more places.
- An archive is named `Done-M<n>.md` (`<n>` is a number), and milestone n must be in the roadmap and closed.
- The done records of a closed milestone's tasks must be in that milestone's archive.
- The task records in an archive must be tasks of that document's milestone. Issue records may be in any archive.
- The done record rules of [6.3](#63-ongoing-and-done-records) (required fields and sections, order) apply to each archive.

### 6.7 Commit messages

The commit message format and the commit unit and timing are in the [commit rules](CommitRule.md). Task branches and PRs are in the [PR rules](PullRequestRule.md).

### 6.8 Review queue

The review queue (`knowledge/prospective/ReviewQueue.md`) may be absent. If it exists, it follows this format.

```markdown
- [ ] R3 Auth token expiry time
  - Task: M2-T3
  - Registered: 2026-11-01
  - Provisional decision: 1 hour
  - Alternatives: 15 minutes, 24 hours
  - Why deferred: It is a setting, so easy to change later
- [ ] R4 Choice of payment provider
  - Task: M3-T2
  - Registered: 2026-11-01
  - Stopped: Outside service and cost, so not deferred
- [x] R1 Error message wording
  - Task: M2-T2
  - Registered: 2026-10-30
  - Provisional decision: Keep as is
  - Review: 2026-11-02 Approved
- [x] R2 Notification service
  - Task: M2-T5
  - Registered: 2026-10-30
  - Stopped: Outside service and cost, so not deferred
  - Decision: Send only email and put text messages off
  - Review: 2026-11-02 Decision
```

- An item line is an unindented `- [<state>] R<n> <title>`. The state is `[ ]` (waiting for review) or `[x]` (reviewed); `[~]` is not used. Numbers go up in order from 1 with no gaps.
- It must have `Task` (a task ID in the roadmap or the issues) and `Registered`. It must have exactly one of `Provisional decision` and `Stopped`.
- `Basis` may be added. A rule candidate added by `projinit rules candidates --add` (a title starting with `Rule candidate:`) gives the signals and events that picked it. If it is to change, write the review result as `Changed, I<n>`, fix the rule document in that issue, and write `Rule candidate: R<n>` in the commit message.
- If `[x]`, it must have `Review: <date> <result>`. The result of a provisional decision item is `Approved` or `Changed`; if changed, write the issue ID of the fix with it (for example `Review: 2026-11-02 Changed, I7`). The result of a `Stopped` item is `Decision`, and the chosen option goes in the `Decision` field. If `[ ]`, it must have no `Review` and no `Decision`.
- It is a problem if a `Stopped` item is `[ ]` while its task is `[~]` or `[x]`, because the task does not start before the review.
- Items are not deleted. Every item ID that was in `HEAD` must still be there.

### 6.9 Autonomous run log

The autonomous run log (`knowledge/episodic/AutonomousRunLog.md`) may be absent. If it exists, it follows this format.

```markdown
# Autonomous run log

## Current run

- Scope: M2-T4 ~ M2
- Started: 2026-11-01
- State: Running

## Past runs

- 2026-10-30 ~ 2026-10-31, M1-T2 ~ M1-T5: Finished
```

- It must have the `## Current run` section. If there is no run, the body of that section has only the one line `None`.
- The current run must have the `Scope`, `Started` and `State` fields.
- `Scope` is `<first task ID> ~ <last task ID or milestone ID>`. Both must be in the roadmap, and the first must come before the end or be the same in the roadmap. If the end is a milestone, the range goes to the last task of that milestone.
- `State` is `Running` or `Stopped`. If `Stopped`, it must have the `Stop reason` field.
- Past runs are free-form, one line each. Task IDs in them follow [6.4 ID references](#64-id-references) too.

### 6.10 Event records

An event record (`knowledge/episodic/Events-M<n>.md`) may be absent. If it exists, it follows this format.

```markdown
- E12 User decision: Split event records by the milestone in progress
  - Date: 2026-12-15
  - Task: M11-T3
  - Parties: User → Lead
- E13 Rejected: The report has no check results
  - Date: 2026-12-16
  - Task: M9-T2
  - Parties: Lead → alpha
  - Reject reason: No basis
  - To fix: Attach the check output and report again
```

- An event line is an unindented `- E<n> <kind>: <summary>`. The kind is one of `User request`, `User decision`, `Assigned`, `Report`, `Accepted`, `Rejected`, `Raised to user` and `Told user`.
- Event numbers go up in order from 1 across all event records with no gaps, and within one document they are in rising order.
- It must have `Date` (`YYYY-MM-DD`), `Task` (a task ID in the roadmap or the issues) and `Parties` (`<who> → <to whom>`). `Basis` (links) may be added. For an event where the user decided against a rule or a rule was bypassed, write `Rule` (the rule item ID `<rule document name>#<section number>`, for example `TaskRule#4.10`). It is a basis for picking rule candidates.
- `Rejected` must have `Reject reason` and `To fix`. The reject reason is one of `Report conflict` (conflicts with another report), `Too specific` (more than the request), `Too broad` (wider than the request), `Decision conflict` (conflicts with an earlier decision), `No basis` (no check results or changed files) and `Done-when unmet`.
- The document is named `Events-M<n>.md`, and milestone n must be in the roadmap.
- A new event that was not in the last commit (`HEAD`) must be in the event record chosen as in [4.14](#414-event-records).
- An event that was in `HEAD` must have every line as it was in the same document (compared as in [6.5](#65-record-keeping-check)).
- If a line newly added to Decisions of an ongoing or done record has `User decision`, it must carry an event ID (`E<n>`) that exists.

### 6.11 Facts list

The facts list (`knowledge/semantic/Facts.md`) may be absent. If it exists, it follows this format.

```markdown
- S1 Preference: Do not use paid LLM or embedding APIs
  - Registered: 2026-12-15
  - Basis: E2
  - State: Valid
- S2 Decision: The search index uses mem0
  - Registered: 2026-12-15
  - Basis: M11-T1
  - State: Replaced, S3
- S3 Decision: The search index uses a thin index of our own
  - Registered: 2026-12-16
  - Basis: E4, I38
  - State: Valid
```

- An item line is an unindented `- S<n> <kind>: <content>`. The kind is one of `Decision`, `Fact` and `Preference`. Numbers go up in order from 1 with no gaps.
- It must have `Registered` (`YYYY-MM-DD`), `Basis` and `State`.
- `Basis` must hold at least one of: a task ID in the roadmap or the issues, an event ID (`E<n>`) in an event record, a review item ID (`R<n>`) in the review queue. The basis of a `Preference` must have an event ID.
- `State` is `Valid` or `Replaced, S<m>`. `S<m>` must be in this list with a number larger than this item's.
- It is a problem if a design or rule document (`knowledge/semantic/`, `knowledge/procedural/`) quotes the ID of a `Replaced` item. Quote the item that replaced it, and when you mean the old decision on purpose, wrap it in inline code.
- Items that were in `HEAD` must still be there, and lines other than `State` must be as they were (compared as in [6.5](#65-record-keeping-check)). `State` can change only from `Valid` to `Replaced`, and `Replaced` does not change.

## 7. Verification

Run the batch check `<projinit> check` of the [verification tools](VerificationTools.md#1-how-to-run) when you start or finish a task and whenever you change a task management document. The [task management checker](VerificationTools.md#6-task-management-checker) checks this rule.
