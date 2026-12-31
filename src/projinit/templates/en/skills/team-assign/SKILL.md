---
name: team-assign
description: In a lead and worker team, the lead assigns tasks to roles. Independent tasks are assigned together and their workers started in parallel. Writes the assignments in the blackboard, writes the events, then starts the workers. Use when the lead splits up work in a project with the team on, or when the user calls {{call}}team-assign.
---

The lead assigns tasks to roles. Independent tasks are assigned together. The rules are "3. blackboard" and "1. Setup" of knowledge/procedural/TeamRule.md. It costs about twice as much as working alone. Small or sequential tasks are better done alone.

For the tools that handle subagents, follow the line of the agent you are.

| Agent | Start | Continue a finished worker | Wait |
| --- | --- | --- | --- |
| Claude Code | Agent (`subagent_type` is the slot) | `SendMessage` | A notice comes when it ends |
| Codex | `spawn_agent` (`agent_type` is the slot) | `followup_task` | `wait_agent` |
| Antigravity | `invoke_subagent` (`TypeName` is the slot) | `send_message` | The report comes as a message |

1. Pick the tasks to assign. From the roadmap and issues, pick together all tasks that can start now, do not depend on earlier tasks, and do not overlap in role or write scope with tasks at work or picked together (assigning together in TeamRule "1. Setup"). For each picked task, first finish the steps for starting a task ("4.1 Start" of knowledge/procedural/TaskRule.md). Tasks picked together go forward together on the milestone branch. See the roles to assign with `{{projinit}} team`, and check that the files to change are inside that role's `paths`. If no role fits or a scope does not match, the lead changes the setup with the `team-setup` skill, tells the user, then assigns. If a role with an overlapping scope is at work, wait. Do not pick a task that hangs on a question still being discussed with the user until the answer is settled (when to assign in TeamRule "1. Setup").
2. If knowledge/episodic/Board.md does not exist, make it in the format of TeamRule section 3 and check that the blackboard link in the document index is right.
3. For each picked task, write a `### <task ID> → <role>` section under `## Assignments`. Write the goal, the scope, the done criteria (including the checks to run) and notes (design sections, decisions to keep `S<n>`). Write the scope as work inside where the role writes, and name files to change only as examples. Split the done criteria so the evaluator can hold them up one by one. For a small change that does not change behavior, such as a few lines of a document, add `- Evaluation: light`. Workers cannot read the ongoing document or other scopes, so write everything they need in this section and in `## Shared summary`.
4. For each picked task, write an `Assigned` event (`Lead → <role>`) in the event record (`events` skill).
5. If the `isolation` of `{{projinit}} team` is `worktree`, commit the task start records, the blackboard and accepted results before starting. The evaluator is not isolated.
   - Claude Code: check that `.claude/settings.json` or `.claude/settings.local.json` has `"worktree": {"baseRef": "head"}` (without it, workers work on the code of the default branch), and pass `isolation: "worktree"` to the Agent tool.
   - Antigravity: pass `Workspace: "branch"` to `invoke_subagent`. With `none`, pass `"inherit"`.
   - Codex: there is no isolation. Let workers work in the same working tree.
6. Start the role's slot (`slot`, shown by `{{projinit}} team`). If the same role has already finished, continue it. Do not send the next work to a worker still at work; wait for the notice that it ended, because only one report is delivered per run. If the role has a `model`, pass it only in Claude Code. Keep the order short: only "do the `<task ID> → <role>` section of the blackboard". Start the workers of tasks picked together all in one answer (in the background in Claude Code).
7. When a worker tries to end with `Result: Done`, a hook runs the done criteria of the task, and if they fail it sends the worker back without going through the lead (auto reject, up to 3 times). The lead waits.
8. When a report comes, move on to the `team-review` skill.

## Taking over

If the session start notes show `Assignments` that this session did not give, another session may have given them and stopped.

1. If you do not know whether that session is still working, ask the user. If it is, leave the work alone, because two sessions would change the same files.
2. Look at the uncommitted changes with `git status` and in the workers' worktrees named in the notes. Do not undo or delete them.
3. Continue from the last event of that work (the event log of the milestone in progress). A worker of another session cannot be continued, so start a new one.
   - `Assigned` or `Rejected`: write the files already changed in the `Notes` of the assignment and start a new worker. Have it check those changes against the done criteria first.
   - A worker's `Report`: the full report is only in that session. Have a new worker check the changed files against the done criteria and report, then hand it to the evaluator.
   - The evaluator's `Report`: follow the recommendation written there. For Accept, see that the changed files are still there and accept. For Reject, reject and start a new worker.
   - `Accepted`: commit any uncommitted files and remove the assignment from the blackboard.
4. Tell the user what you took over and what is left.
