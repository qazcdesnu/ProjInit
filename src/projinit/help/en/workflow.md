# Workflow

Choose whether to check each task or leave a whole milestone to the agent.

## When to use

- If you want to check tasks one at a time, keep the defaults.
- If you want to leave a whole milestone (a stage that groups several tasks) to the agent, change the PR unit to `milestone` and the question timing to `batch`.

| Setting | Value | Meaning |
| --- | --- | --- |
| PR unit `pr_unit` | `task` | One branch and one PR per task. The agent comes back after finishing one task. |
| | `milestone` | One branch and one PR per milestone. The agent finishes the milestone's tasks in order and then opens the PR. |
| Question timing `questions` | `now` | Stop and ask as soon as something needs deciding. |
| | `batch` | Decide what is easy to change later by the recommendation and go on, then ask them all together when the PR unit ends. |
| Upgrade PR `upgrade_pr` | `on`, `off` | Whether CI opens an upgrade PR when a new ProjInit version comes out (`<projinit> help upgrade`). |

## Default

- The PR unit is `task`, the question timing is `now`, and the upgrade PR is on.
- Turning the team on changes the PR unit to `milestone`.

## How to change

- Command: `<projinit> workflow` shows the current values. With the upgrade PR on, it also asks GitHub whether the PR can run and tells you.
- Command: `<projinit> workflow --pr-unit milestone --questions batch`
- Command: `<projinit> workflow --upgrade-pr off`
- Say: "I'll leave the whole milestone to you. Ask your questions together"
- Say: `/workflow` (`$workflow` in Codex)

Use these commands instead of editing the settings file by hand. The command checks that the value and the branch match. The PR unit changes only on a task branch that fits the new unit. The question timing can be changed at any time.

## More

### Autonomous runs

An autonomous run is the agent going on working without coming back to the user.

- Hand it over like "Take M2 to the end". If you do not say the scope, it runs to the end of the PR unit (one task or one milestone).
- A scope longer than one task is written in the autonomous run log (`knowledge/episodic/AutonomousRunLog.md`). While tasks are left in the scope, the Stop hook keeps the agent from stopping. If it tries to stop without progress, it is made to go on up to `workflow.stop_limit` times (3 by default).
- The agent stops and reports why when it has something to ask and the question timing is `now`, when every task left is held by a decision that must not be deferred, or when it repeats the same check failure. Answer and say "go on" to continue. To quit, say "stop here".

### Reviewing deferred decisions

- Decisions deferred with `batch` stay in the review queue (`knowledge/prospective/ReviewQueue.md`). Decisions that must not be deferred, such as outside services, cost, deleting, security and public interfaces, stop only that task.
- When the scope ends, the agent asks about them one at a time. To see them yourself, type `/review` (`$review` in Codex). If you pick a different option, the fix is registered as an issue.

### Seeing tasks

- `<projinit> tasks` shows the state, dependencies, write scope and done-when of each task. `<projinit> tasks --ready` shows only the tasks that can start now.
- The agent records autonomous runs with `<projinit> run`, and a new session takes over the work from what `<projinit> handoff` shows.

### Cloud sessions

Sessions of Claude Code on the web work on `claude/…` branches. Such branches skip the branch name check and the task ID is checked in the PR title. If your environment picks other names, add a pattern to `[workflow] host_branches` in `projinit.toml`.

The rules are in sections 4.10 to 4.13 of the task management rules (`knowledge/procedural/TaskRule.md`) and in the PR rules (`knowledge/procedural/PullRequestRule.md`).
