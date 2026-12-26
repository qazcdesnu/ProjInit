---
name: projinit-help
description: Explains ProjInit's commands and settings (start, setup, workflow, materials, team, agents, upgrade, feedback, changing rules, memory, checks, terms) from its help source. Use when the user asks how to use or set up ProjInit, or calls /projinit-help (in Codex, $projinit-help).
---

# ProjInit help

Answer in the language the user writes in.

The only source for these answers is the text that `projinit help` shows. Answer from that text without summarizing it by hand. If something is not in it, say so instead of making it up.

1. Pick the run command. If the project has `projinit.toml`, use the run command (`<projinit>`) written in section 11 of `VerificationTools.md`. Otherwise use `uvx --from git+https://github.com/qazcdesnu/ProjInit projinit`.
2. If it is unclear what the user asks, show the topic list with `<projinit> help`.
3. If the question fits a topic or a command, run `<projinit> help <topic>` and answer from that text. The topics are start, setup, workflow, materials, team, agents, upgrade, feedback, rules, memory, checks and terms. Inside a project the help comes in the project's language. Outside a project it follows the computer's language; set `PROJINIT_LANGUAGE=ko` or `en` to pick one.
4. Inside an initialized project, also show the current settings with `<projinit> status`. If the project has a `guide` skill, use it.
5. Initialize with the `projinit-init` skill and upgrade with the `projinit-upgrade` skill.
