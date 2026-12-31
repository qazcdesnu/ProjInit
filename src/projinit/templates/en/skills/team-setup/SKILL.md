---
name: team-setup
description: The lead decides and changes the roles and scopes of the lead and worker team, tells the user, and turns the team on or off. Use when starting to work as a team, when no role fits or a scope does not match, when the user asks to change the team setup, or when the user calls {{call}}team-setup.
---

The lead decides and changes the setup of the lead and worker team. Decide without asking the user, then tell them. The rules are "1. Setup", "2. Settings and scope" and "2.1 Changing the team setup" of knowledge/procedural/TeamRule.md. It costs about twice as much as working alone. Small or sequential tasks are better done alone.

1. See the current settings, the roles, and the number of files that belong to no role with `{{projinit}} team`. The team works in every agent listed in the setting `projinit.agents`.
2. Decide the setup. If the user ordered a setup, follow it. If not, read the architecture document (knowledge/semantic/Architecture.md), the roadmap and the work to do, and the lead decides. When a milestone starts, decide the roles for that milestone at once from the module list of the architecture, and check that there are enough slots. Change things during work only when no role fits or a scope does not match.
   - A role is the unit that splits code and design, and each role sets where it writes (`paths`, glob). Put the design documents of the code a role owns (`knowledge/semantic/design/<name>.md`) in that role's `paths` too.
   - Roles that work at the same time must not overlap in where they write. The evaluator (`evaluator`) always exists, so do not make it a role.
   - Files that belong to no role go into the lead's scope (`{{projinit}} team set --lead-paths <glob>…`; if the default was in use, write the default globs too) or are given to one role.
3. Change the team spec. Edit the `[team]` table of `projinit.toml` directly or use the commands. A role is `{{projinit}} team role add <name> --paths <glob>… --description <description> [--read <glob>…] [--slot worker-<k>]`; a role to remove is `team role remove <name>`; the number of slots is `team set --slots <number>`; to isolate workers in git worktrees, `team set --isolation worktree` (default `none`); turning the team on and off is `team on`, `team off`. The role definitions and team hooks are remade from the spec automatically, so do not touch them. Roles are started as worker slots, so a changed setup can be used at once.
4. Tell the user in one or two sentences what changed and why, and write it in the event record as a `Told user` event (`Lead → User`) (`events` skill). If you changed it on the user's order, write it as a `User request`. Go on with the work without waiting for an answer.
   - When turning the team on for the first time, also say that it costs about twice as much as working alone.
   - Also say that turning the team on for the first time and adding slots apply only after the session is opened again. With Codex, also say that the team hooks run only after they are approved in `/hooks`.
5. Commit the changed settings and files with the task ID. If there is no task, register a light issue and commit with it.
