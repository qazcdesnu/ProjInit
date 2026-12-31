# Team

Several agents split the work and an evaluator reviews it. It costs about twice as much.

## When to use

- Use it when the milestone is big and can be split into tasks that do not depend on each other.
- It costs about twice as much as working alone. Small or sequential tasks are better done alone. On tasks one agent finishes alone in a few minutes, the quality was the same and the team cost 1.9 to 2.6 times as much.
- It works in every agent you turned on: Claude Code, Codex and Antigravity. They share one set of roles and scopes.

The team works like this.

- Lead: the session that talks with the user. It splits and assigns the work, and commits.
- Worker: an agent the lead starts. It writes only inside the scope of its role. A hook blocks edits outside the scope. Only Claude Code also blocks reads.
- Evaluator: reviews a worker's report. The lead takes the evaluation and accepts or rejects.
- The lead writes the assigned work in the blackboard (`knowledge/episodic/Board.md`).

## Default

- Off.
- There are four worker slots (`worker-1` to `worker-4`). The lead sets the roles and gives them to slots.
- Workers work in the same working tree (`isolation` is `none`).

## How to change

- Command: `<projinit> team on`, and `<projinit> team off` to turn it off
- Command: `<projinit> team` shows the current roles and slots.
- Command: `<projinit> team role add <name> --paths "<glob>" --description "<description>"`, and `<projinit> team role remove <name>` to remove one
- Command: `<projinit> team set --slots <number>`, `<projinit> team set --isolation worktree`
- Command: to init with the team on from the start, `<projinit> init --team`
- Say: "Let's work as a team" (`/team-setup`)
- Say: "Split the frontend into two: screens and styles"

## More

- Only the first time you turn it on, open the session once more. Worker slots and team hooks are read when a session starts. More slots also apply from the next session.
- Turning the team on changes the PR unit to `milestone`. Tasks started together go into one branch and one PR.
- The lead sets and changes roles and scopes. It does not ask the user; it tells what it changed and why.
- The lead assigns work with the `team-assign` skill and hands reports to the evaluator with the `team-review` skill.
- Codex runs the team hooks only after you approve them once in `/hooks`.
- The model written in a role is used only in Claude Code. In the other agents, workers use the same model as the lead.
- Worktree isolation works only in Claude Code and Antigravity. Workers in Codex work in the same working tree.
- The team spec is in `[team]` of `projinit.toml`. The role definitions and team hooks are remade to fit the spec.
- On Claude Code on the web, it works only in a session opened with one repository.

The rules are in the team rules (`knowledge/procedural/TeamRule.md`).
