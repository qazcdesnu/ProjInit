# PR rules

This document sets the rules for task branches, push, PRs (pull requests), merging and CI verification. Every change is made on a branch for its task ID and joins `main` through a PR. The commit message format is in the [commit rules](CommitRule.md), and task IDs and states are in the [task management rules](TaskRule.md). The parts of these rules that can be checked by machine are checked by the [commit message checker](VerificationTools.md#10-commit-message-checker), the [PR order checker](VerificationTools.md#13-pr-order-checker) and the [CI](VerificationTools.md#12-ci). The full list of documents is in the [document index](../index.md).

The remote repository is `{{repository}}` (`origin`).

## 1. Branches

- `main` holds only merged results. Do not commit to `main` directly.
- When a task (roadmap task or issue) starts, make a task branch. It starts from **the latest task branch not merged yet**, or from the latest `main` if there is none. Stacking branches like this means each PR holds all commits of the earlier PRs, so merging in the order of [4. Merge](#4-merge) causes no conflicts.
  - Why stack branches: every task changes the task management documents (roadmap, issues, Ongoing, Done), and [Done](../episodic/Done.md) always gets its record at the top. If each branch were made from `main` on its own, the later PR would conflict at the same spot the moment the earlier PR is merged.
- A branch is named `<task ID in lowercase>-<description>`. The description is a few lowercase English letters and digits joined by `-`.
  - Examples: `m1-t2-login-page`, `i3-slow-startup`, `h1-crash-on-save`
  - When several tasks are handled together, use one main task ID.
- The task ID in the branch name must be in the roadmap or the issues.
- If the [PR unit](#6-pr-unit) is the milestone, there is one task branch per milestone. It is named `<milestone ID in lowercase>-<description>` (for example `m3-checkout`), and the milestone must be in the roadmap. All tasks of the milestone and the issues (hotfixes included) that come up during it are done on this branch. Issues that come up outside a milestone get an issue branch. Task branches (`m3-t2-…`) are not made.
- [Light issues](TaskRule.md#46-light-task-path) are also handled on a task branch.
- The [team](TeamRule.md#1-setup) uses the milestone as the PR unit, because to assign several tasks and start their workers together, the tasks must be on one branch. `team on` changes the unit.
- If the environment sets the task branch and does not let you push to other branches (for example the `claude/…` branch of a Claude Code session run in the cloud), do not make a new branch; work on that branch. Such branches are allowed by the `workflow.host_branches` patterns in the settings (default `claude/*`), and the task ID or milestone ID is checked from the PR title instead of the branch name. By the PR unit, the PR title is `<task ID>[, <task ID>…]: <summary>` or `<milestone ID>: <summary>`.
- Exception: the first commit of the repository (the commit of the [first task](TaskRule.md#48-first-task) `M0-T1`, with the initialized files) goes to `main`. There is no `main` yet, so there is nothing to start a task branch from. If there is no remote repository yet, make it, then push. From the next task on, work on task branches by this rule.

## 2. Commit and push

- Commits on a task branch also follow the [commit rules](CommitRule.md).
- Push to the remote right after each commit (`git push`, the first time `git push -u origin <branch>`). This keeps work from living only on this computer.

## 3. PR

**Unit and timing**

- One PR is one task branch, that is one task (or a few tasks handled together). If the [PR unit](#6-pr-unit) is the milestone, it is one milestone.
- The target (base) of a PR is always `main`. Until the earlier PR is merged, the change list of the later PR also shows the earlier PR's commits.
- Open the PR after [finishing](TaskRule.md#43-finishing) the task and passing a freshly run full check (`check`). If the PR unit is the milestone, open it after the last task of the milestone is finished and the milestone is closed. If there is something to show while in progress, open a draft PR.

**Title**: the same format as a commit subject, `<task ID>[, <task ID>…]: <summary>` ([message format in the commit rules](CommitRule.md#3-message-format)). If the PR unit is the milestone, the PR title of a milestone branch is `<milestone ID>: <summary>` (for example `M3: Checkout flow`), and the ID must be the branch's milestone. Do not add `(in progress)` to a PR title; a draft PR shows that it is in progress. Keep the summary short so it fits in 72 characters even with the ` (#number)` GitHub adds to the end of the merge commit subject.

**Body**: fill in the [PR template](../../.github/pull_request_template.md).

| Item | Content |
| --- | --- |
| Task | The task ID and its one-line description in the [roadmap](../prospective/Roadmap.md) or [issues](../prospective/Issue.md) |
| Summary | A few lines on what changed and why. The details are in the [Done](../episodic/Done.md) record, so do not repeat them. |
| Basis documents | The documents that define this change |
| Verification | The verification commands run and their results |
| To confirm | What the user must decide or check in person. List every [review queue item](TaskRule.md#410-deferring-decisions) tied to the tasks in this PR. |

**Making it**: make it with the GitHub CLI (`gh pr create --base main --title "<title>" --body-file <body file>`). The user logs in to the GitHub CLI with `gh auth login`. If not logged in, the user opens it through the PR link GitHub prints when the task branch is pushed. If the GitHub proxy blocks GraphQL and `gh pr create` fails with 403, as in a Claude Code session run in the cloud, make it with the REST API (`gh api repos/<owner>/<repository>/pulls -f title="<title>" -f head=<branch> -f base=main -F body=@<body file>`, with `-F draft=true` for a draft). That environment also blocks pushing tags, so the user makes tags and releases on their own computer.

## 4. Merge

- Merge with a **merge commit** ("Create a merge commit"). Squash merge and rebase merge make new commits, which can overlap and conflict with later PRs that already hold those commits, so do not use them. The merge commits on `main` (`Merge pull request #…`) are left out of the commit history check, and the task commits follow the commit rules.
- Merge **in PR number order**. Do not skip an earlier PR to merge a later one.
- The user merges. The agent merges only when the user asks.
- Do not merge a PR whose CI did not pass.
- After merging, delete the task branch and bring the local `main` up to date with the remote (`git switch main && git pull`).

**When an earlier PR must be fixed**: if you fix an earlier PR while later branches are stacked on it, push the fix commit to the earlier branch, then merge the earlier branch into each later branch in turn (`git merge`) and push. Do not rewrite history with rebase. Changing commits already pushed makes the stacked branches go out of line with each other.

## 5. CI

For every PR and every push to `main`, the [CI](VerificationTools.md#12-ci) in GitHub Actions runs the batch check of the [verification tools](VerificationTools.md#1-how-to-run). For a PR it also checks the PR title and branch name, and whether the PR holds every open PR with a lower number ([PR order checker](VerificationTools.md#13-pr-order-checker)).

If the GitHub repository settings turn on a protection rule for `main` (PR required, CI pass required), this rule is enforced by the repository itself. The user sets this on GitHub.

## 6. PR unit

Whether to make a PR per task or per milestone is set by `workflow.pr_unit` in the [settings](VerificationTools.md#11-settings). The default is `task`.

| | `task` | `milestone` |
| --- | --- | --- |
| Task branch | One per task (`m3-t2-login`) | One per milestone (`m3-checkout`) |
| Commits | With task IDs | With task IDs. The commits of the milestone's tasks pile up in order on one branch. |
| PR title | `M3-T2: <summary>` | `M3: <summary>` |
| When to open the PR | After finishing the task | After the milestone is closed |
| Issues during a milestone | A branch per issue | Handled on that milestone branch. They reach `main` when the milestone PR is merged. |

- The commit rules are the same whatever the unit. Do not write a milestone ID alone in a commit subject.
- The rules for stacking branches, merging in PR number order and CI are the same whatever the unit.
- Change the unit as [changing the workflow](TaskRule.md#412-changing-the-workflow) says. PRs opened before the change stay as they are.
- If you change to `milestone` in the middle of a milestone, keep using the current task branch as that milestone's branch. Do all remaining tasks of the milestone on that branch, and when the milestone closes, open a PR titled `M3: <summary>`. If the PR of that branch is already open, change its title to the milestone format. The middle of a milestone means the same milestone has a done task before that task. A new milestone starts with a milestone branch.
- With `milestone`, if you want to merge what has been done so far in the middle of a milestone, do not change the unit; move the remaining tasks to the next milestone ([cancelling and handing over](TaskRule.md#44-cancelling-and-handing-over)), close the current milestone, then open the milestone PR.
