---
name: projinit-init
description: Initializes the current folder as a ProjInit project (rule documents, work records, check hooks, procedure skills). Use when the user says things like "initialize this folder with ProjInit" or "start a project with ProjInit", or calls /projinit-init (in Codex, $projinit-init). If projinit.toml already exists, use projinit-upgrade instead.
---

# ProjInit init

Answer in the language the user writes in.

1. Check that this is the right folder. If `projinit.toml` already exists, do not initialize; point to `projinit-upgrade`.
2. Find the latest release tag.
   ```sh
   git ls-remote --tags --refs https://github.com/qazcdesnu/ProjInit 'v*' | sed 's|.*refs/tags/||' | sort -V | tail -1
   ```
3. Ask the user one question at a time.
   - The project's language: Korean (`ko`) or English (`en`). It is the language of the rule documents, records and messages, and it cannot be changed later. Suggest the language the user writes in.
   - The agents in use: Claude Code, Codex, Antigravity, or any mix of them (default Claude Code).
   - Whether there is a remote repository address (it can be decided later).
4. Show the command to run, get a yes, then run it. `<tag>` is the value found in step 2.
   ```sh
   uvx --from git+https://github.com/qazcdesnu/ProjInit@<tag> projinit init --language <ko|en> [--agent claude] [--agent codex] [--agent antigravity] [--repository <address>]
   ```
5. Briefly say what was made: `AGENTS.md` (the entry document), `knowledge/` (rules and records), check hooks, procedure skills.
6. If Codex is one of the agents, tell the user that Codex runs only hooks they have trusted: After you trust the folder, the 'Hooks need review' screen appears: choose 'Trust all and continue' (ProjInit has 3 hooks; if someone else made the repository or the number differs, look at the commands under 'Review hooks' first). If you skipped the screen, type `/hooks` and press `t`. Do not trust the hooks for them.
7. Say that the first task starts with `/start` in Claude Code and Antigravity, and `$start` in Codex. If Antigravity is one of the agents, tell the user that its hooks run only in a folder they have trusted. Add that the settings that can change later (PR unit, question timing, upgrade PR, team) can be seen with `projinit-help`.
